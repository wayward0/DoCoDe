"""Feedback repair: the control that constrained decoding has to be compared against.

    # a hosted model through the gateway
    python3 scripts/run_repair.py --from experiments/runs/Qwen3.8-27B-FP8-k4-gw \
        --base-url-var IAH_BASE_URL --key-var IAH_API_KEY

    # a local model on the GPU, where the checker still has something to say
    .venv/bin/python scripts/run_repair.py --from experiments/runs/Qwen2.5-3B-Instruct-k4 \
        --backend local --model models/Qwen2.5-3B-Instruct

Constrained decoding prevents a mistake before it is written. The obvious
alternative is to let the model write whatever it likes and then tell it what
is wrong: the checker's complaints, and - when Fast Downward is installed -
that no plan exists. Same model, same prompt, same starting answers (they are
read from an existing run, so nothing changes but the repair), so the two
strategies can be put side by side on cost as well as accuracy.

The loop never sees the gold answer. That is the whole point: a repair loop
that peeked would measure nothing an agent could do at run time.

Repair happens in rounds over the whole set rather than task by task, so a
local backend can decode a whole round as one batch.

Writes experiments/runs/<source>-repair/, holding the original answers under
level "L0" and the repaired ones under "repair", so scripts/evaluate_run.py
scores both and prints how many tasks the repair fixed and how many it broke.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from docode.conformance import check_problem_text  # noqa: E402
from docode.data import all_tasks  # noqa: E402
from docode.extract import extract_pddl  # noqa: E402
from docode.gateway import GatewayError, complete, credentials, pick_model  # noqa: E402
from docode.grammar import domain_problem_grammar  # noqa: E402
from docode.pddl import parse_domain, parse_problem  # noqa: E402
from docode.prompt import build_messages  # noqa: E402
from docode.solver import find_planner, solvable  # noqa: E402
from docode.verify import invariant_violations  # noqa: E402
from docode.verify import solvable as semantically_solvable  # noqa: E402

FIXABLE = ("The problem file you wrote has these problems:\n\n{complaints}\n\n"
           "Write the corrected problem file only, in the same layout.")
CRITIQUE = ("Read the task description again and check your problem file against it: every fact "
            "the description states must appear, and nothing may appear that it does not state. "
            "If the file is already right, write it again unchanged. Write the problem file only.")


def semantic_checks_available() -> dict[str, bool]:
    """Invariants and floor-tile solvability are docode's own; blocksworld and gripper
    solvability needs Planetarium's oracle, which the GPU environment lacks."""
    try:
        import planetarium  # noqa: F401
        oracle = True
    except ImportError:
        oracle = False
    return {"invariants": True, "solvable (floor-tile)": True, "solvable (blocksworld, gripper)": oracle}


def complaints(domain, domain_text: str, text: str, use_planner: bool,
               semantic: bool = False) -> tuple[list[str], str]:
    """What a verifier with no access to the gold answer can say, and which check spoke.

    ``semantic`` adds the planner-side checks of docode.verify: is the described
    world possible, and can its goal be reached?
    """
    pddl = extract_pddl(text)
    if pddl is None:
        return ["the reply does not contain a problem file"], "no_pddl"
    issues = check_problem_text(domain, pddl)
    if issues:
        return [f"in {issue.where}: {issue.message}" for issue in issues[:12]], "checker"
    if semantic:
        violations = invariant_violations(domain, parse_problem(pddl))
        if violations:
            return [_as_feedback(v) for v in violations[:12]], "invariants"
        if domain.name == "floor-tile" or semantic_checks_available()["solvable (blocksworld, gripper)"]:
            ok, _ = semantically_solvable(domain.name, domain_text, pddl)
            if ok is False:
                return ["no sequence of actions reaches the goal from the initial state you wrote"], "unsolvable"
    if use_planner and solvable(domain_text, pddl) is False:
        return ["no plan exists: from the initial state the goal cannot be reached"], "planner"
    return [], "clean"


def _as_feedback(violation: str) -> str:
    """'init: [+] b4 is in two places ...' -> 'in :init: b4 is in two places ...'"""
    section, _, message = violation.partition(": ")
    return f"in :{section}: {message.removeprefix('[+] ')}"


def repair_rounds(state: list[dict], conversations: dict, domains: dict, domain_texts: dict, ask,
                  rounds: int, critique: bool = False, use_planner: bool = False,
                  grammars: dict | None = None, semantic: bool = False) -> None:
    """Up to ``rounds`` rounds of verify-then-repair over the whole set, in place.

    Each item of ``state`` holds task_id, domain, text, tokens, finish_reason,
    trace (list) and critiqued (bool). ``ask`` takes a list of (messages, grammar)
    and returns one (text, tokens, finish reason) per request.
    """
    for round_number in range(rounds):
        pending, requests = [], []
        for item in state:
            said, kind = complaints(domains[item["domain"]], domain_texts[item["domain"]],
                                    item["text"], use_planner, semantic)
            if said:
                feedback = FIXABLE.format(complaints="\n".join(f"- {line}" for line in said))
            elif critique and not item["critiqued"]:
                item["critiqued"], kind, feedback = True, "critique", CRITIQUE
            else:
                continue
            item["trace"].append({"kind": kind, "said": said})
            pending.append(item)
            requests.append((conversations[item["task_id"]]
                             + [{"role": "assistant", "content": item["text"]},
                                {"role": "user", "content": feedback}],
                             grammars.get(item["domain"]) if grammars else None))
        print(f"  round {round_number + 1}: {len(requests)} of {len(state)} tasks need a repair",
              flush=True)
        if not requests:
            break
        for item, (text, tokens, reason) in zip(pending, ask(requests)):
            item["tokens"] += tokens
            if text.strip():
                # The new answer brings its own finish reason: a repaired output that
                # closed its file is no longer "length", whatever the original was.
                item["text"], item["finish_reason"] = text, reason
            else:  # nothing came back (or the request failed); keep what we had
                item["trace"][-1]["empty_reply" if reason != "error" else "request_failed"] = True


class Gateway:
    """Asks the model over HTTP, a task per thread."""

    def __init__(self, base_url, key, model, max_tokens, concurrency):
        self.base_url, self.key, self.model = base_url, key, model
        self.max_tokens, self.concurrency = max_tokens, concurrency

    def __call__(self, requests: list[tuple[list[dict], str | None]]) -> list[tuple[str, int, str]]:
        def one(request):
            messages, grammar = request
            body = {"model": self.model, "messages": messages, "temperature": 0,
                    "max_tokens": self.max_tokens, "chat_template_kwargs": {"enable_thinking": False}}
            if grammar is not None:
                body["structured_outputs"] = {"grammar": grammar}
            try:
                text, tokens, reason, _ = complete(self.base_url, self.key, body)
            except GatewayError as error:
                print(f"      ! request failed: {error}", flush=True)
                return "", 0, "error"
            return text, tokens, reason

        with ThreadPoolExecutor(max_workers=self.concurrency) as pool:
            return list(pool.map(one, requests))


class Local:
    """Asks a local model, a whole round as one batch."""

    def __init__(self, model_path, max_tokens, gpu_memory_utilization):
        from docode.backends.vllm_backend import VllmBackend

        self.backend = VllmBackend(model_path, max_model_len=8192,
                                   gpu_memory_utilization=gpu_memory_utilization)
        self.max_tokens = max_tokens

    def __call__(self, requests: list[tuple[list[dict], str | None]]) -> list[tuple[str, int, str]]:
        prompts = [self.backend.chat_prompt(messages) for messages, _ in requests]
        generations, _ = self.backend.generate(prompts, [g for _, g in requests], self.max_tokens)
        return [(g.text, g.tokens, g.finish_reason or "stop") for g in generations]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--from", dest="source", required=True, type=Path,
                        help="a run directory whose answers are the starting point")
    parser.add_argument("--level", default="L0", help="which level of that run to repair")
    parser.add_argument("--backend", choices=("gateway", "local"), default="gateway")
    parser.add_argument("--model", help="gateway: default is whatever the source run used; "
                                        "local: the path to the model folder")
    parser.add_argument("--base-url-var", default="OPENAI_BASE_URL")
    parser.add_argument("--key-var", default="OPENAI_API_KEY")
    parser.add_argument("--rounds", type=int, default=2, help="at most this many repair calls per task")
    parser.add_argument("--shots", type=int, help="default: whatever the source run used")
    parser.add_argument("--max-tokens", type=int, default=1024)
    parser.add_argument("--concurrency", type=int, default=8, help="gateway only")
    parser.add_argument("--gpu-memory-utilization", type=float, default=0.85, help="local only")
    parser.add_argument("--constrained", action="store_true",
                        help="write the repaired answer under the L2 grammar (constraints and "
                             "repair together, rather than as alternatives)")
    parser.add_argument("--critique", action="store_true",
                        help="when no checker or planner complaint is left, spend one round asking "
                             "the model to re-read the description. This is the only feedback that "
                             "can reach a semantic mistake without the gold answer.")
    parser.add_argument("--no-planner", action="store_true", help="skip the Fast Downward check")
    parser.add_argument("--verifier", choices=("checker", "semantic"), default="checker",
                        help="checker: conformance only (what constrained decoding also rules out). "
                             "semantic: also impossible worlds and unreachable goals (docode.verify), "
                             "which no grammar can see")
    args = parser.parse_args()

    source = args.source if args.source.is_absolute() else ROOT / args.source
    source_meta = json.loads((source / "meta.json").read_text())
    shots = args.shots if args.shots is not None else source_meta.get("shots", 4)

    if args.backend == "local":
        model = args.model or source_meta.get("model")
        if not model:
            print("--backend local needs --model (the path to the model folder)")
            return 2
        ask = Local(model, args.max_tokens, args.gpu_memory_utilization)
    else:
        try:
            base_url, key = credentials(args.base_url_var, args.key_var)
            model = args.model or source_meta.get("model") or pick_model(base_url, key)
        except GatewayError as error:
            print(error)
            return 2
        ask = Gateway(base_url, key, model, args.max_tokens, args.concurrency)

    data = ROOT / "data/planetarium"
    tasks = all_tasks(data)
    examples = json.loads((data / "examples.json").read_text())
    domain_texts = {path.stem: path.read_text() for path in (data / "domains").glob("*.pddl")}
    domains = {name: parse_domain(text) for name, text in domain_texts.items()}
    grammars = {name: domain_problem_grammar(domain).to_gbnf(comments=False)
                for name, domain in domains.items()} if args.constrained else {}

    records = [json.loads(line) for line in (source / "generations.jsonl").open()
               if json.loads(line)["level"] == args.level]
    if not records:
        print(f"{source.name} has no level {args.level}")
        return 1
    use_planner = not args.no_planner and find_planner() is not None
    if not args.no_planner and not use_planner:
        print("Fast Downward not found: repairing on the checker's complaints only "
              "(see scripts/setup_planner.sh)")
    print(f"model: {model}   source: {source.name}/{args.level}   {len(records)} tasks   "
          f"rounds: {args.rounds}   verifier: {args.verifier}   planner: {'yes' if use_planner else 'no'}   "
          f"critique: {'yes' if args.critique else 'no'}", flush=True)
    if args.verifier == "semantic":
        print("semantic checks: " + ", ".join(f"{name} {'on' if on else 'OFF (planetarium not installed)'}"
                                              for name, on in semantic_checks_available().items()), flush=True)

    conversations, state = {}, []
    for record in records:
        task = tasks[record["task_id"]]
        name = task["domain"]
        shot_pairs = [(e["natural_language"], parse_problem(e["problem_pddl"]))
                      for e in examples[name][:shots]]
        conversations[record["task_id"]] = build_messages(
            domain_texts[name], domains[name], None, None, task["natural_language"], shot_pairs)
        state.append({"task_id": record["task_id"], "domain": name, "text": record["text"],
                      "tokens": record["tokens"], "finish_reason": record["finish_reason"],
                      "trace": [], "critiqued": False})

    started = time.time()
    semantic = args.verifier == "semantic"
    repair_rounds(state, conversations, domains, domain_texts, ask, args.rounds,
                  critique=args.critique, use_planner=use_planner,
                  grammars=grammars if args.constrained else None, semantic=semantic)
    seconds = time.time() - started

    for item in state:
        item["still_complains"] = complaints(domains[item["domain"]], domain_texts[item["domain"]],
                                             item["text"], use_planner, semantic)[0]

    tag = ("-repair" + ("-semantic" if args.verifier == "semantic" else "")
           + ("-constrained" if args.constrained else "") + ("-critique" if args.critique else ""))
    out = ROOT / "experiments/runs" / (source.name + tag)
    out.mkdir(parents=True, exist_ok=True)
    with (out / "generations.jsonl").open("w") as handle:
        for record in records:  # the untouched starting point, so the report has a baseline
            handle.write(json.dumps({**record, "level": "L0"}, ensure_ascii=False) + "\n")
        for item in state:
            handle.write(json.dumps(
                {"level": "repair", "task_id": item["task_id"], "text": item["text"],
                 "tokens": item["tokens"], "finish_reason": item["finish_reason"],
                 "interventions": [], "rounds": len(item["trace"])}, ensure_ascii=False) + "\n")
    (out / "repair.json").write_text(json.dumps(
        [{"task_id": i["task_id"], "rounds": len(i["trace"]), "trace": i["trace"],
          "still_complains": i["still_complains"]} for i in state], indent=1, ensure_ascii=False))

    asked = sum(len(item["trace"]) for item in state)
    extra = sum(item["tokens"] for item in state) - sum(r["tokens"] for r in records)
    unresolved = sum(1 for item in state if item["still_complains"])
    kinds: dict[str, int] = {}
    for item in state:
        for step in item["trace"]:
            kinds[step["kind"]] = kinds.get(step["kind"], 0) + 1
    (out / "meta.json").write_text(json.dumps(
        {"model": model, "backend": args.backend, "shots": shots,
         "repair_of": f"{source.name}/{args.level}", "rounds": args.rounds,
         "constrained": args.constrained, "critique": args.critique, "planner": use_planner,
         "verifier": args.verifier,
         "semantic_checks": semantic_checks_available() if args.verifier == "semantic" else {},
         "tasks": len(records), "repair_calls": asked, "extra_tokens": extra,
         "seconds": round(seconds, 1)}, indent=2))

    print(f"\n{asked} repair calls over {len(records)} tasks ({asked / len(records):.2f} per task), "
          f"{extra} extra tokens ({extra / len(records):.0f} per task), {seconds:.0f}s")
    print("what the verifier complained about: "
          + (", ".join(f"{kind} {count}" for kind, count in sorted(kinds.items())) or "nothing"))
    print(f"still complaining after repair: {unresolved}/{len(records)}")
    print(f"\nwritten to {out.relative_to(ROOT)}/ ; next: "
          f".venv-eval/bin/python scripts/evaluate_run.py {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
