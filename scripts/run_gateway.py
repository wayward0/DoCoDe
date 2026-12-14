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

A reasoning model needs care in the two-stage levels. A continued assistant
message carries no ``<think>`` boundary, so the gateway's reasoning parser
files the whole continuation under ``reasoning_content`` and hands back an
empty answer. The second stage therefore always asks for thinking to be off:
the thinking belongs to the first stage, which decides the objects.

L4 is the combination the other levels keep apart: think freely, then write
the answer under the domain grammar, with the model's own analysis handed back
to it as context. L4p is the same with thinking off and the analysis asked for
in a turn of its own (docode.prompt.ANALYSE) - which is how L4 has to be done
on a model with no thinking mode, so comparing L4 with L4p on one model
separates "the model reasons" from "the model is asked to write its reasoning
down". The analysis is kept in the output for both.

GP is the grammar-prompting baseline: the grammar of L2 is shown in the prompt and
nothing enforces it.
"""

from __future__ import annotations

import argparse
import json
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from docode.gateway import FINGERPRINTS, GatewayError, complete, credentials, pick_model  # noqa: E402
from docode.grammar import (  # noqa: E402
    body_grammar, domain_problem_grammar, generic_problem_grammar, header_grammar, objects_from_header,
)
from docode.pddl import parse_domain, parse_problem  # noqa: E402
from docode.data import load_subset, run_suffix  # noqa: E402
from docode.prompt import ANALYSE, RECALL, build_messages  # noqa: E402

LEVELS = ("L0", "GP", "L1", "L2", "L3", "L3n", "L4", "L4p")
THINK_BUDGET = 8192  # first stage of L4: enough that the analysis is rarely cut off

_print_lock = threading.Lock()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base-url-var", default="OPENAI_BASE_URL")
    parser.add_argument("--key-var", default="OPENAI_API_KEY")
    parser.add_argument("--model", help="default: the first chat-looking model the gateway lists")
    parser.add_argument("--levels", nargs="+", default=["L0", "L1", "L2", "L3", "L3n"], choices=LEVELS,
                        help="default: the constraint ladder; L4 (needs a thinking model) and L4p on request")
    parser.add_argument("--subset", help="run on data/planetarium/subset-<name>.jsonl (e.g. floor-tile) "
                                         "instead of subset.jsonl; the run directory is named after it")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--shots", type=int, default=4)
    parser.add_argument("--max-tokens", type=int,
                        help="default 1024, or 8192 with --thinking (reasoning is charged to the "
                             "same budget, and an exhausted budget leaves the answer empty)")
    parser.add_argument("--concurrency", type=int, default=8)
    parser.add_argument("--tag", help="appended to the run directory's name, so a repeat run "
                                      "(e.g. on a later deployment) never overwrites an earlier one")
    parser.add_argument("--thinking", action="store_true",
                        help="let a reasoning model think first (it spends the token budget on "
                             "hidden reasoning; the grammar only constrains the visible answer). "
                             "L4 thinks whether or not this is given.")
    args = parser.parse_args()
    if args.max_tokens is None:
        args.max_tokens = THINK_BUDGET if args.thinking else 1024

    try:
        base_url, key = credentials(args.base_url_var, args.key_var)
        model = args.model or pick_model(base_url, key)
    except GatewayError as error:
        print(error)
        return 2
    print(f"model: {model}")

    data = ROOT / "data/planetarium"
    tasks = load_subset(args.subset, data)[:args.limit]
    examples = json.loads((data / "examples.json").read_text())
    domain_texts = {path.stem: path.read_text() for path in (data / "domains").glob("*.pddl")}
    domains = {name: parse_domain(text) for name, text in domain_texts.items()}

    conversations, shown = [], []
    for task in tasks:
        name = task["domain"]
        shots = [(e["natural_language"], parse_problem(e["problem_pddl"])) for e in examples[name][:args.shots]]
        conversations.append(build_messages(domain_texts[name], domains[name], None, None,
                                            task["natural_language"], shots))
        shown.append(build_messages(domain_texts[name], domains[name], None, None, task["natural_language"], shots,
                                    domain_problem_grammar(domains[name]).to_gbnf(comments=False)))

    def ask(messages, grammar: str | None, partial: str | None = None,
            thinking: bool | None = None, max_tokens: int | None = None):
        think = args.thinking if thinking is None else thinking
        body = {"model": model, "messages": messages, "temperature": 0,
                "max_tokens": max_tokens or args.max_tokens}
        if not think:
            body["chat_template_kwargs"] = {"enable_thinking": False}
        if grammar is not None:
            body["structured_outputs"] = {"grammar": grammar}
        if partial is not None:
            body["messages"] = messages + [{"role": "assistant", "content": partial}]
            body["continue_final_message"] = True
            body["add_generation_prompt"] = False
        return complete(base_url, key, body)

    failures = [0]

    def in_parallel(jobs):
        results = [None] * len(jobs)
        done = [0]

        def run(index_and_job):
            index, job = index_and_job
            try:
                results[index] = job()
            except GatewayError as error:
                # One failed request must not cost the other tasks their answers. It is
                # recorded as "error" - not as a wrong answer - and reported below.
                results[index] = ("", 0, "error", "")
                with _print_lock:
                    failures[0] += 1
                    if failures[0] <= 3:
                        print(f"      ! request failed: {error}", flush=True)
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
            if headers[index][2] == "error":
                return "", headers[index][1], "error", ""
            header_text = headers[index][0]
            try:
                grammar = body_grammar(domains[tasks[index]["domain"]],
                                       objects_from_header(header_text), aligned=aligned)
            except Exception:  # noqa: BLE001 - header never closed (:objects
                return "", 0, "header_failed", ""
            # Thinking off: a continued message has no <think> boundary, so a reasoning
            # gateway would file the whole continuation as thought and return nothing.
            return ask(conversations[index], grammar.to_gbnf(comments=False),
                       partial=header_text, thinking=False)

        bodies = in_parallel([(lambda i=i: body(i)) for i in range(len(tasks))])
        return [(headers[i][0] + bodies[i][0], headers[i][1] + bodies[i][1], bodies[i][2],
                 headers[i][3] + bodies[i][3]) for i in range(len(tasks))]

    def reason_then_constrain(prompted: bool = False):
        """L4: think freely first, then write the answer under the domain grammar.

        The analysis is handed back as a user turn rather than kept in a hidden
        thinking block, because the second call has thinking off - that is what
        makes the grammar apply to the answer itself. ``prompted`` (L4p) gets the
        analysis by asking for it, with thinking off, instead.
        """
        if prompted:
            thoughts = in_parallel([(lambda m=messages: ask(m + [{"role": "user", "content": ANALYSE}],
                                                            None, thinking=False))
                                    for messages in conversations])
            # the analysis is the visible reply here; move it to where L4 keeps its thinking
            thoughts = [(text, count, reason, text) for text, count, reason, _ in thoughts]
        else:
            thoughts = in_parallel([(lambda m=messages: ask(m, None, thinking=True,
                                                            max_tokens=max(args.max_tokens, THINK_BUDGET)))
                                    for messages in conversations])
        grammars = {name: domain_problem_grammar(domain).to_gbnf(comments=False)
                    for name, domain in domains.items()}

        def answer(index):
            if thoughts[index][2] == "error":
                return "", 0, "error", ""
            # Native thinking: the analysis is the reasoning and nothing else. The
            # visible reply of a thinking call is an answer, and handing it back as
            # "your analysis" turns L4 into copying that answer out again.
            analysis = thoughts[index][3].strip()
            # Thinking that runs past the budget never closes its block, and the gateway
            # then returns neither answer nor reasoning. Falling back to a plain
            # constrained answer keeps such a task at L2 instead of losing it entirely.
            messages = conversations[index]
            if analysis:
                messages = messages + [{"role": "user", "content": RECALL.format(analysis=analysis)}]
            text, count, reason, _ = ask(messages, grammars[tasks[index]["domain"]], thinking=False)
            return (text, thoughts[index][1] + count,
                    reason if analysis else "no_analysis", thoughts[index][3])

        if not prompted and not any(t[3].strip() for t in thoughts):
            print("!!! no reasoning came back for any task: this model or server does not think "
                  "(or sends its reasoning under a field docode.gateway does not read). "
                  "Every L4 answer below is a plain L2 answer.", flush=True)
        return in_parallel([(lambda i=i: answer(i)) for i in range(len(tasks))])

    runners = {
        "L0": lambda: single_stage(lambda domain: None),
        "GP": lambda: in_parallel([(lambda m=messages: ask(m, None)) for messages in shown]),
        "L1": lambda: single_stage(lambda domain: generic_problem_grammar()),
        "L2": lambda: single_stage(domain_problem_grammar),
        "L3": lambda: two_stage(True),
        "L3n": lambda: two_stage(False),
        "L4": reason_then_constrain,
        "L4p": lambda: reason_then_constrain(prompted=True),
    }

    suffix = ("-gw-think" if args.thinking else "-gw") + (f"-{args.tag}" if args.tag else "")
    out = ROOT / "experiments/runs" / f"{model.replace('/', '_')}-k{args.shots}{run_suffix(args.subset)}{suffix}"
    out.mkdir(parents=True, exist_ok=True)
    meta = {"model": model, "gateway": True, "shots": args.shots, "subset": args.subset or "",
            "thinking": args.thinking,
            "max_tokens": args.max_tokens, "tasks": len(tasks), "levels": {}}
    # Re-running one level must not discard the others: keep what is already there
    # for every level this call is not about, and replace only the ones it redoes.
    kept, previous = [], out / "generations.jsonl"
    if previous.exists() and (out / "meta.json").exists():
        meta["levels"] = json.loads((out / "meta.json").read_text()).get("levels", {})
    if previous.exists():
        kept = [line for line in previous.read_text().splitlines()
                if line.strip() and json.loads(line)["level"] not in args.levels]
    with previous.open("w") as handle:
        for line in kept:
            handle.write(line + "\n")
        for level in args.levels:
            print(f"[{time.strftime('%H:%M:%S')}] {level}: {len(tasks)} tasks ...", flush=True)
            started = time.time()
            failures[0] = 0
            results = runners[level]()
            errors = sum(r[2] == "error" for r in results)
            if errors == len(results):  # the gateway refuses this level outright (e.g. no continuation)
                print(f"!!! {level} skipped: every request failed", flush=True)
                continue
            if errors:
                print(f"!!! {level}: {errors} request(s) failed and are recorded as finish_reason "
                      f"'error'; re-run this level before scoring it", flush=True)
            seconds = time.time() - started
            tokens = sum(r[1] for r in results)
            meta["levels"][level] = {"seconds": round(seconds, 1), "tokens": tokens,
                                     "max_tokens": args.max_tokens}
            for task, (text, count, reason, thought) in zip(tasks, results):
                record = {"level": level, "task_id": task["id"], "text": text,
                          "tokens": count, "finish_reason": reason, "interventions": []}
                if level in ("L4", "L4p"):  # what the answer was written from
                    record["analysis"] = thought
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            handle.flush()
            thought = sum(len(r[3]) for r in results)
            print(f"{level:<4} {tokens:>7} tok  {seconds:>6.1f}s  "
                  f"truncated {sum(r[2] == 'length' for r in results)}  "
                  f"header failed {sum(r[2] == 'header_failed' for r in results)}"
                  + (f"  hidden reasoning {thought // max(len(results), 1)} chars/task" if thought else ""),
                  flush=True)
    meta["server_fingerprints"], meta["date"] = sorted(FINGERPRINTS), time.strftime("%Y-%m-%d %H:%M")
    (out / "meta.json").write_text(json.dumps(meta, indent=2))
    print(f"\nwritten to {out.relative_to(ROOT)}/ ; next: "
          f".venv-eval/bin/python scripts/evaluate_run.py {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
