"""Run the experiment against an OpenAI-compatible gateway instead of a local GPU.

    python3 scripts/run_gateway.py --base-url-var IAH_BASE_URL --key-var IAH_API_KEY

Same inputs and same output format as scripts/run_experiment.py, so
scripts/evaluate_run.py scores both the same way. Standard library only, no
GPU: this is how a large hosted model is added as a size point.

The gateway must honour ``structured_outputs: {"grammar": ...}`` for the
constrained levels; check with scripts/gateway_check.py first. Interventions
are not recorded (that needs the raw log-probabilities of an unconstrained
pass, which a chat API does not expose).

L3 needs the model to continue its own half-written answer. That is attempted
with ``continue_final_message``; if the gateway rejects it, L3 is skipped with
a message rather than silently producing something else.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from docode.grammar import (  # noqa: E402
    body_grammar, domain_problem_grammar, generic_problem_grammar, header_grammar, objects_from_header,
)
from docode.pddl import parse_domain, parse_problem  # noqa: E402
from docode.prompt import build_messages  # noqa: E402

LEVELS = ("L0", "L1", "L2", "L3", "L3n")
_print_lock = threading.Lock()


class GatewayError(RuntimeError):
    pass


def complete(base_url: str, key: str, body: dict, timeout: int = 600,
             attempts: int = 4) -> tuple[str, int, str, int]:
    """One chat completion; returns (text, completion tokens, finish reason, reasoning chars).

    A reasoning model spends completion tokens on thought that the gateway strips
    from the reply, so the visible answer can be empty while the budget is spent.
    """
    request = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    for attempt in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                reply = json.loads(response.read())
            message = reply["choices"][0]["message"]
            return (message.get("content") or "",
                    reply.get("usage", {}).get("completion_tokens", 0),
                    reply["choices"][0].get("finish_reason") or "stop",
                    len(message.get("reasoning_content") or ""))
        except urllib.error.HTTPError as error:
            detail = error.read().decode(errors="replace")[:300]
            if error.code < 500 or attempt == attempts:
                raise GatewayError(f"HTTP {error.code}: {detail}") from None
        except OSError as error:
            if attempt == attempts:
                raise GatewayError(str(error)) from None
        time.sleep(5 * attempt)
    raise AssertionError("unreachable")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base-url-var", default="OPENAI_BASE_URL")
    parser.add_argument("--key-var", default="OPENAI_API_KEY")
    parser.add_argument("--model", help="default: the first chat-looking model the gateway lists")
    parser.add_argument("--levels", nargs="+", default=list(LEVELS), choices=LEVELS)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--shots", type=int, default=4)
    parser.add_argument("--max-tokens", type=int,
                        help="default 1024, or 4096 with --thinking (reasoning is charged to the "
                             "same budget, and an exhausted budget leaves the answer empty)")
    parser.add_argument("--concurrency", type=int, default=8)
    parser.add_argument("--thinking", action="store_true",
                        help="let a reasoning model think first (it spends the token budget on "
                             "hidden reasoning; the grammar only constrains the visible answer)")
    args = parser.parse_args()
    if args.max_tokens is None:
        args.max_tokens = 4096 if args.thinking else 1024

    base_url, key = os.environ.get(args.base_url_var), os.environ.get(args.key_var)
    if not base_url or not key:
        print(f"Set {args.base_url_var} and {args.key_var} first.")
        return 2

    model = args.model
    if model is None:
        listing = urllib.request.Request(base_url.rstrip("/") + "/models",
                                         headers={"Authorization": f"Bearer {key}"})
        with urllib.request.urlopen(listing, timeout=60) as response:
            names = [m["id"] for m in json.loads(response.read()).get("data", [])]
        skip = ("embed", "rerank", "ocr", "asr", "funasr")
        model = next((n for n in names if not any(s in n.lower() for s in skip)), None)
        if model is None:
            print("no chat model found; pass --model")
            return 1
    print(f"model: {model}")

    data = ROOT / "data/planetarium"
    tasks = [json.loads(line) for line in (data / "subset.jsonl").open()][:args.limit]
    examples = json.loads((data / "examples.json").read_text())
    domain_texts = {path.stem: path.read_text() for path in (data / "domains").glob("*.pddl")}
    domains = {name: parse_domain(text) for name, text in domain_texts.items()}

    conversations = []
    for task in tasks:
        name = task["domain"]
        shots = [(e["natural_language"], parse_problem(e["problem_pddl"])) for e in examples[name][:args.shots]]
        conversations.append(build_messages(domain_texts[name], domains[name], None, None,
                                            task["natural_language"], shots))

    def ask(messages, grammar: str | None, partial: str | None = None):
        body = {"model": model, "messages": messages, "temperature": 0, "max_tokens": args.max_tokens}
        if not args.thinking:
            body["chat_template_kwargs"] = {"enable_thinking": False}
        if grammar is not None:
            body["structured_outputs"] = {"grammar": grammar}
        if partial is not None:
            body["messages"] = messages + [{"role": "assistant", "content": partial}]
            body["continue_final_message"] = True
            body["add_generation_prompt"] = False
        return complete(base_url, key, body)

    def in_parallel(jobs):
        results = [None] * len(jobs)
        done = [0]

        def run(index_and_job):
            index, job = index_and_job
            results[index] = job()
            with _print_lock:
                done[0] += 1
                if done[0] % 20 == 0 or done[0] == len(jobs):
                    print(f"      {done[0]}/{len(jobs)}", flush=True)

        with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
            list(pool.map(run, enumerate(jobs)))
        return results

    def single_stage(make_grammar):
        cache: dict[str, str | None] = {}
        for name, domain in domains.items():
            grammar = make_grammar(domain)
            cache[name] = None if grammar is None else grammar.to_gbnf(comments=False)
        return in_parallel([(lambda m=messages, g=cache[t["domain"]]: ask(m, g))
                            for messages, t in zip(conversations, tasks)])

    def two_stage(aligned: bool):
        heads = {name: header_grammar(domain, aligned=aligned).to_gbnf(comments=False)
                 for name, domain in domains.items()}
        headers = in_parallel([(lambda m=messages, g=heads[t["domain"]]: ask(m, g))
                               for messages, t in zip(conversations, tasks)])

        def body(index):
            header_text = headers[index][0]
            try:
                grammar = body_grammar(domains[tasks[index]["domain"]],
                                       objects_from_header(header_text), aligned=aligned)
            except Exception:  # noqa: BLE001 - header never closed (:objects
                return "", 0, "header_failed", 0
            return ask(conversations[index], grammar.to_gbnf(comments=False), partial=header_text)

        bodies = in_parallel([(lambda i=i: body(i)) for i in range(len(tasks))])
        return [(headers[i][0] + bodies[i][0], headers[i][1] + bodies[i][1], bodies[i][2],
                 headers[i][3] + bodies[i][3]) for i in range(len(tasks))]

    runners = {
        "L0": lambda: single_stage(lambda domain: None),
        "L1": lambda: single_stage(lambda domain: generic_problem_grammar()),
        "L2": lambda: single_stage(domain_problem_grammar),
        "L3": lambda: two_stage(True),
        "L3n": lambda: two_stage(False),
    }

    suffix = "-gw-think" if args.thinking else "-gw"
    out = ROOT / "experiments/runs" / f"{model.replace('/', '_')}-k{args.shots}{suffix}"
    out.mkdir(parents=True, exist_ok=True)
    meta = {"model": model, "gateway": True, "shots": args.shots, "thinking": args.thinking,
            "max_tokens": args.max_tokens, "tasks": len(tasks), "levels": {}}
    with (out / "generations.jsonl").open("w") as handle:
        for level in args.levels:
            print(f"[{time.strftime('%H:%M:%S')}] {level}: {len(tasks)} tasks ...", flush=True)
            started = time.time()
            try:
                results = runners[level]()
            except GatewayError as error:
                print(f"!!! {level} skipped: {error}", flush=True)
                continue
            seconds = time.time() - started
            tokens = sum(r[1] for r in results)
            meta["levels"][level] = {"seconds": round(seconds, 1), "tokens": tokens}
            for task, (text, count, reason, _) in zip(tasks, results):
                handle.write(json.dumps({"level": level, "task_id": task["id"], "text": text,
                                         "tokens": count, "finish_reason": reason,
                                         "interventions": []}, ensure_ascii=False) + "\n")
            handle.flush()
            thought = sum(r[3] for r in results)
            print(f"{level:<4} {tokens:>7} tok  {seconds:>6.1f}s  "
                  f"truncated {sum(r[2] == 'length' for r in results)}  "
                  f"header failed {sum(r[2] == 'header_failed' for r in results)}"
                  + (f"  hidden reasoning {thought // max(len(results), 1)} chars/task" if thought else ""),
                  flush=True)
    (out / "meta.json").write_text(json.dumps(meta, indent=2))
    print(f"\nwritten to {out.relative_to(ROOT)}/ ; next: "
          f".venv-eval/bin/python scripts/evaluate_run.py {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
