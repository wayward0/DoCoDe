"""Plan - execute - replan: the loop of course-topic innovation 2 (gateway + CPU).

    python3 scripts/run_loop.py --base-url-var IAH_BASE_URL --key-var IAH_API_KEY \
        --subset floor-tile --limit 30

Per task:
  1. the model writes the problem file from the description (L0);
  2. a planner (Planetarium's oracle for blocksworld and gripper) plans on it;
  3. the plan is executed against a TRUE state that differs from what the model
     was told: scripts/run_loop.hide_a_fact secretly relocates one block (or one
     ball's gripper, for gripper), keeping the true state physical and the goal
     reachable from it. The description still says the old thing - that mismatch
     is the surprise the loop exists to survive;
  4. execution stops at the step whose precondition the true state violates.
     The model is told which action failed and why - and nothing else - and
     revises the problem file under the domain grammar (L2);
  5. replan on the revision, execute again; up to --rounds revisions.

A task counts as recovered when a plan that was built on revised knowledge
runs to the goal on the true state. Everything is written to loop.jsonl as an
audit trail: the description, each round's problem and plan, where execution
broke, what the model was told and what it answered. The verifiers of
docode.verify are not part of the loop here - the point of this stage is the
execution-feedback path, the one channel that carries new information.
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

from docode.gateway import GatewayError, complete, credentials  # noqa: E402
from docode.data import all_tasks, load_subset  # noqa: E402
from docode.extract import extract_pddl  # noqa: E402
from docode.grammar import domain_problem_grammar  # noqa: E402
from docode.pddl import Problem, parse_domain, parse_problem  # noqa: E402
from docode.prompt import build_messages  # noqa: E402
from docode.simulate import parse_actions, run_plan  # noqa: E402
from docode.replan import DIAGNOSE, execution_report, hide_a_fact, sense  # noqa: E402

_print_lock = threading.Lock()

def oracle_plan(domain_name: str, problem_text: str) -> list[tuple[str, ...]] | None:
    """A plan, or None when the planner cannot solve it (or cannot read it)."""
    # the planetarium source is vendored under vendor/ (see PLAN 2026-11-23): the
    # workspace cannot pip-install it from GitHub, whose DNS comes and goes
    vendor = ROOT / "vendor"
    if vendor.exists() and str(vendor) not in sys.path:
        sys.path.insert(0, str(vendor))
    from planetarium import builder, oracle

    try:
        steps = oracle.plan(builder.build(problem_text))
    except Exception:  # noqa: BLE001 - unsolvable, unreadable, or no oracle for it
        return None
    return [(str(step.name), *(str(p) for p in step.parameters)) for step in steps]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base-url-var", default="OPENAI_BASE_URL")
    parser.add_argument("--key-var", default="OPENAI_API_KEY")
    parser.add_argument("--model", default="Qwen3.8-27B-FP8")
    parser.add_argument("--subset", help="data/planetarium/subset-<name>.jsonl")
    parser.add_argument("--domain", default="blocksworld", choices=("blocksworld", "gripper"),
                        help="domains the oracle can plan; the hidden fact is written for these")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--shots", type=int, default=4)
    parser.add_argument("--rounds", type=int, default=2, help="revision rounds after the failure")
    parser.add_argument("--feedback", choices=("atoms", "action"), default="atoms",
                        help="what a failed step reports: the false precondition atoms, or "
                             "merely that the precondition failed (the ablation tier)")
    parser.add_argument("--no-grammar", action="store_true",
                        help="revise without the domain grammar (the ablation: does the "
                             "constraint help when the feedback channel already does the work?)")
    parser.add_argument("--concurrency", type=int, default=4)
    args = parser.parse_args()

    try:
        base_url, key = credentials(args.base_url_var, args.key_var)
    except GatewayError as error:
        print(error)
        return 2

    data = ROOT / "data/planetarium"
    tasks = [t for t in load_subset(args.subset, data) if t["domain"] == args.domain][:args.limit]
    catalog = all_tasks()
    examples = json.loads((data / "examples.json").read_text())
    domain_texts = {path.stem: path.read_text() for path in (data / "domains").glob("*.pddl")}
    domains = {name: parse_domain(text) for name, text in domain_texts.items()}
    grammar = None if args.no_grammar else domain_problem_grammar(domains[args.domain]).to_gbnf(comments=False)
    actions = parse_actions(domain_texts[args.domain])

    def ask(messages, grammar: str | None = None):
        body = {"model": args.model, "messages": messages, "temperature": 0, "max_tokens": 1024,
                "chat_template_kwargs": {"enable_thinking": False}}
        if grammar is not None:
            body["structured_outputs"] = {"grammar": grammar}
        return complete(base_url, key, body)

    def run_task(task) -> dict:
        audit = {"task_id": task["id"], "domain": args.domain, "description": task["natural_language"],
                 "rounds": [], "success": False}
        tokens = 0
        try:
            messages = build_messages(domain_texts[args.domain], domains[args.domain], None, None,
                                      task["natural_language"],
                                      [(e["natural_language"], parse_problem(e["problem_pddl"]))
                                       for e in examples[args.domain][:args.shots]])
            text, used, finish, _ = ask(messages)
            tokens += used
            for round_no in range(1 + args.rounds):
                problem = parse_problem(extract_pddl(text))
                problem_text = extract_pddl(text)
                plan = oracle_plan(args.domain, problem_text)
                if plan is None:
                    audit["rounds"].append({"round": round_no, "problem": problem_text,
                                            "outcome": "the planner cannot solve it"})
                    audit["outcome"] = "unplannable"
                    break
                if round_no == 0:
                    hidden = hide_a_fact(problem, actions, plan, args.domain)
                    if hidden is None:
                        audit["rounds"].append({"round": 0, "problem": problem_text, "plan": plan,
                                                "outcome": "no hidden fact could trip this plan"})
                        audit["outcome"] = ("no plan to disturb" if not plan else "no surprise found")
                        break
                    true_atoms, note = hidden
                    audit["hidden"] = note
                    true_problem = Problem(problem.name, problem.domain_name, problem.objects,
                                           true_atoms, problem.goal)
                ok, why = run_plan(actions, true_problem, plan)
                if ok:
                    audit["rounds"].append({"round": round_no, "problem": problem_text, "plan": plan,
                                            "outcome": "executes to the goal"})
                    audit["success"], audit["rounds_used"] = True, round_no
                    break
                # a precondition failure names its step; a goal miss means the revised
                # :init is still wrong - report it whole, there is no step to point at
                step = int(why.split()[1].rstrip(":")) if why.startswith("step ") else None
                audit["rounds"].append({"round": round_no, "problem": problem_text, "plan": plan,
                                        "outcome": "failed", "failure_step": step,
                                        "failure": why.replace(f"step {step}: ", "") if step else why})
                if round_no == args.rounds:
                    audit["outcome"] = f"not recovered after {args.rounds} revision(s)"
                    break
                # the ablation tier: an unnamed failure, and no look at the scene
                if args.feedback == "action":
                    why = why.split(" does not hold")[0] + " does not hold" if " does not hold" in why else why
                revealed = sense(set(true_atoms), set(problem.init), plan, step) \
                    if step and args.feedback == "atoms" else []
                report = (execution_report(step, why, plan, revealed) if step else
                          f"Your plan of {len(plan)} step(s) ran to its end but the goal still does not hold: {why}")
                messages = messages + [{"role": "user", "content": DIAGNOSE.format(
                    report=report, description=task["natural_language"], problem=problem_text)}]
                text, used, finish, _ = ask(messages, grammar)
                tokens += used
                audit["rounds"][-1]["told"] = report
                audit["rounds"][-1]["revealed"] = revealed
                audit["rounds"][-1]["revised"] = extract_pddl(text)
            audit.setdefault("rounds_used", 1 + args.rounds)
        except Exception as error:  # noqa: BLE001 - one broken task must not stop the rest
            audit["error"] = f"{type(error).__name__}: {error}"
        audit["tokens"] = tokens
        return audit

    audits = []
    done = [0]
    def tracked(task):
        result = run_task(task)
        with _print_lock:
            done[0] += 1
            print(f"      {done[0]}/{len(tasks)}  task {task['id']}: "
                  f"{'recovered' if result.get('success') else result.get('outcome', result.get('error', '?'))}",
                  flush=True)
        return result

    print(f"model: {args.model}, domain: {args.domain}, {len(tasks)} tasks, "
          f"{args.rounds} revision round(s), grammar: {not args.no_grammar}", flush=True)
    with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
        audits = list(pool.map(tracked, tasks))

    # the domain belongs in the name: the gripper run once overwrote the
    # blocksworld results because both mapped to the same directory
    prefix = "" if args.domain == "blocksworld" else f"-{args.domain}"
    suffix = f"{prefix}-loop" if not args.no_grammar else f"{prefix}-loop-nogrammar"
    if args.feedback == "action":
        suffix += "-actiononly"
    out = ROOT / "experiments/runs" / f"{args.model}-k{args.shots}{('-' + args.subset) if args.subset else ''}{suffix}"
    out.mkdir(parents=True, exist_ok=True)
    with (out / "loop.jsonl").open("w") as handle:
        for audit in audits:
            handle.write(json.dumps(audit, ensure_ascii=False) + "\n")
    recovered = sum(a["success"] for a in audits)
    from collections import Counter
    outcomes = Counter(a.get("outcome") or ("recovered" if a["success"] else "?") for a in audits)
    effective = sum(n for o, n in outcomes.items() if o not in ("unplannable", "no plan to disturb", "no surprise found"))
    meta = {"model": args.model, "gateway": True, "shots": args.shots, "subset": args.subset or "",
            "domain": args.domain, "rounds": args.rounds, "grammar": not args.no_grammar,
            "tasks": len(tasks), "recovered": recovered, "outcomes": dict(outcomes),
            "feedback": args.feedback,
            "recovered_of_effective": f"{recovered}/{effective}"}
    (out / "meta.json").write_text(json.dumps(meta, indent=1))
    print(f"recovered {recovered}/{len(tasks)} ({meta['recovered_of_effective']} excluding tasks where "
          f"no surprise could be staged); wrote {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
