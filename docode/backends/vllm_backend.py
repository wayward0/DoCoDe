"""Batched generation with vLLM, optionally constrained by a grammar.

Prompts are plain strings (the chat template is applied here, once), so that a
second generation stage can continue an answer by appending to the prompt.
That is how the two-stage L3 protocol works: prompt + stage-1 header is the
prompt of stage 2.

Not unit-tested: it needs a GPU. ``scripts/gpu_smoke_test.py`` exercises it.
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass, field


@dataclass
class Generation:
    text: str
    tokens: int
    finish_reason: str | None
    token_ids: list[int] = field(default_factory=list)
    # Filled by VllmBackend.annotate_interventions. Steps where the emitted token was not the model's own first choice. Decoding is
    # greedy, so every token the model ranked higher must have been masked by the grammar:
    # "mass_above" is the unconstrained probability that the mask took away at that step
    # (a lower bound when the emitted token lies outside the recorded top-k).
    interventions: list[dict] = field(default_factory=list)


class VllmBackend:
    def __init__(self, model_path: str, max_model_len: int = 4096,
                 gpu_memory_utilization: float = 0.85, seed: int = 0, enforce_eager: bool = False):
        """``enforce_eager`` skips torch.compile and CUDA graphs: slower, but it
        starts on machines where run-time compilation is not possible."""
        # Models are loaded from local folders; never wait on huggingface.co.
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        # FlashInfer's top-k/top-p sampler is compiled with nvcc on first use, and
        # vLLM's warm-up calls it even for greedy decoding. Machines that only have
        # the CUDA runtime (no toolkit) cannot start without this. We decode greedily,
        # so the PyTorch-native sampler costs nothing.
        os.environ.setdefault("VLLM_USE_FLASHINFER_SAMPLER", "0")
        _require_free_memory(gpu_memory_utilization)
        from vllm import LLM

        started = time.time()
        self.llm = LLM(model=model_path, dtype="bfloat16", max_model_len=max_model_len,
                       gpu_memory_utilization=gpu_memory_utilization, seed=seed,
                       enforce_eager=enforce_eager)
        self.load_seconds = time.time() - started
        self.tokenizer = self.llm.get_tokenizer()

    def chat_prompt(self, messages: list[dict[str, str]]) -> str:
        """The prompt text up to the point where the assistant starts answering."""
        return self.tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)

    def generate(self, prompts: list[str], grammars: list[str | None],
                 max_tokens: int = 1024) -> tuple[list[Generation], float]:
        """Greedy decoding; ``grammars[i]`` (GBNF text or None) constrains ``prompts[i]``.

        Returns the generations and the wall-clock seconds the batch took.
        """
        params = [_sampling_params(grammar, max_tokens) for grammar in grammars]
        started = time.time()
        outputs = self.llm.generate(prompts, params, use_tqdm=False)
        seconds = time.time() - started
        generations = []
        for output in outputs:
            best = output.outputs[0]
            generations.append(Generation(best.text, len(best.token_ids), best.finish_reason,
                                          list(best.token_ids)))
        return generations, seconds

    def strip_trailing_special(self, token_ids: list[int]) -> list[int]:
        """Drop end-of-text / end-of-turn tokens from the tail of a completion.

        When a grammar is satisfied the decoder must emit EOS, so every constrained
        output ends in a "forced" token the model did not rank first. That is an
        artefact of the protocol, not of the grammar's content, and it would swamp
        any count of real interventions.
        """
        special = set(self.tokenizer.all_special_ids or ())
        end = len(token_ids)
        while end and token_ids[end - 1] in special:
            end -= 1
        return token_ids[:end]

    def annotate_interventions(self, prompts: list[str], generations: list[Generation], top: int = 5,
                               batch: int = 10) -> None:
        """Find where a grammar overrode the model, by re-scoring the finished outputs.

        vLLM applies the grammar mask *before* it computes the log-probabilities it
        reports, so they cannot show what the model wanted. Instead the emitted tokens
        are fed back as a prompt, unconstrained, and ``prompt_logprobs`` gives the
        model's own ranking at every position. Decoding was greedy, so wherever the
        emitted token is not rank 1, everything ranked above it had been masked.
        """
        from vllm import SamplingParams

        params = SamplingParams(temperature=0.0, max_tokens=1, prompt_logprobs=top)
        # Small batches with progress: prompt_logprobs materialises vocabulary-sized
        # log-probabilities for every prompt position, which is slow and memory-hungry.
        started = time.time()
        for start in range(0, len(prompts), batch):
            chunk = list(zip(prompts, generations))[start:start + batch]
            inputs = [{"prompt_token_ids": self.tokenizer(p, add_special_tokens=False).input_ids
                       + self.strip_trailing_special(g.token_ids)} for p, g in chunk]
            for (_, generation), output in zip(chunk, self.llm.generate(inputs, params, use_tqdm=False)):
                n = len(self.strip_trailing_special(generation.token_ids))
                scored = output.prompt_logprobs[-n:] if n else []
                generation.interventions = _interventions(generation.token_ids[:n], scored)
            print(f"      re-scored {min(start + batch, len(prompts))}/{len(prompts)} "
                  f"({time.time() - started:.0f}s)", flush=True)

    def next_token_distribution(self, prompts: list[str], top: int = 20) -> list[list[tuple[str, float]]]:
        """The unconstrained model's ``top`` most likely next tokens, as (text, probability)."""
        import math

        from vllm import SamplingParams

        params = SamplingParams(temperature=0.0, max_tokens=1, logprobs=top)
        distributions = []
        for output in self.llm.generate(prompts, params, use_tqdm=False):
            candidates = output.outputs[0].logprobs[0].values()
            ranked = sorted(candidates, key=lambda c: c.logprob, reverse=True)
            distributions.append([(c.decoded_token or "", math.exp(c.logprob)) for c in ranked])
        return distributions


def _require_free_memory(utilization: float) -> None:
    """Fail early and clearly when a leftover process still holds the GPU.

    Interrupting vLLM often orphans its EngineCore child, which keeps its share
    of VRAM. The error vLLM itself raises is buried under two tracebacks.
    """
    import torch

    if not torch.cuda.is_available():
        raise RuntimeError("no CUDA device visible; start a GPU workspace")
    free, total = torch.cuda.mem_get_info()
    gib = 1024 ** 3
    if free < utilization * total:
        raise RuntimeError(
            f"only {free / gib:.1f} GiB of {total / gib:.1f} GiB free, but "
            f"--gpu-memory-utilization {utilization} asks for {utilization * total / gib:.1f} GiB.\n"
            "A leftover process is probably still holding the GPU. vLLM renames its child\n"
            "to VLLM::EngineCore, so look for that name rather than the python path:\n"
            "    ps -eo pid,etime,rss,args --sort=-rss | head\n"
            '    pkill -9 -f "VLLM"; pkill -9 -f "EngineCore"\n'
            "Or pass a smaller --gpu-memory-utilization.")


def _interventions(token_ids, per_position) -> list[dict]:
    import math

    found = []
    for position, (token_id, candidates) in enumerate(zip(token_ids, per_position)):
        chosen = (candidates or {}).get(token_id)
        if chosen is None or chosen.rank is None or chosen.rank <= 1:
            continue
        above = [c for c in candidates.values() if c.rank is not None and c.rank < chosen.rank]
        preferred = min(above, key=lambda c: c.rank, default=None)
        found.append({"position": position, "token": chosen.decoded_token, "rank": chosen.rank,
                      "p": math.exp(chosen.logprob),
                      "mass_above": sum(math.exp(c.logprob) for c in above),
                      "preferred": preferred.decoded_token if preferred else None})
    return found


def _sampling_params(grammar: str | None, max_tokens: int):
    from vllm import SamplingParams

    common = dict(temperature=0.0, max_tokens=max_tokens)
    if grammar is None:
        return SamplingParams(**common)
    try:  # current vLLM
        from vllm.sampling_params import StructuredOutputsParams
        return SamplingParams(**common, structured_outputs=StructuredOutputsParams(grammar=grammar))
    except ImportError:  # vLLM before the structured-outputs rename
        from vllm.sampling_params import GuidedDecodingParams
        return SamplingParams(**common, guided_decoding=GuidedDecodingParams(grammar=grammar))
