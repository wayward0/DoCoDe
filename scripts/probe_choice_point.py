"""Look at the token probabilities where the L3 header grammar may end.

    .venv/bin/python scripts/probe_choice_point.py --model models/Qwen2.5-1.5B-Instruct

For every smoke task the model is given the correct answer up to the last
declared object -- ``... (:objects a b`` -- and asked (unconstrained) for its
next-token distribution. Each candidate token is then checked against the two
stage-1 grammars:

  naive    the grammar ends at the ')' closing (:objects
  aligned  the grammar runs on through the fixed text up to '(:init'

Hypothesis (PLAN.md section 11, finding A): the model's preferred token is ')'
fused with the following newline. The naive grammar masks it, because it spans
past the end of the grammar; greedy constrained decoding then falls through to
the next legal token, and for a small model that is "one more object".
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from docode.choice_point import mask_report  # noqa: E402
from docode.grammar import header_grammar  # noqa: E402
from docode.pddl import parse_domain, parse_problem  # noqa: E402
from docode.prompt import build_messages  # noqa: E402
from docode.serialize import header_text  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", default="models/Qwen2.5-1.5B-Instruct")
    parser.add_argument("--top", type=int, default=20)
    parser.add_argument("--show", type=int, default=8, help="rows to print per task")
    parser.add_argument("--gpu-memory-utilization", type=float, default=0.5)
    args = parser.parse_args()

    spec = json.loads((ROOT / "data/smoke/blocksworld_tasks.json").read_text())
    folder = ROOT / "data/domains" / spec["domain"]
    domain_text = (folder / "domain.pddl").read_text()
    domain = parse_domain(domain_text)
    example = parse_problem((folder / spec["example"]["problem_file"]).read_text())
    golds = [parse_problem(task["gold"]) for task in spec["tasks"]]

    from docode.backends.vllm_backend import VllmBackend
    backend = VllmBackend(args.model, gpu_memory_utilization=args.gpu_memory_utilization)

    # The gold header without the ')' that closes (:objects: the choice point.
    prefixes = [header_text(gold, domain, aligned=False)[:-1] for gold in golds]
    prompts = [backend.chat_prompt(build_messages(domain_text, domain, spec["example"]["description"],
                                                  example, task["description"])) + prefix
               for task, prefix in zip(spec["tasks"], prefixes)]
    distributions = backend.next_token_distribution(prompts, top=args.top)

    grammars = {"naive": header_grammar(domain, aligned=False), "aligned": header_grammar(domain, aligned=True)}
    totals = {name: {"masked": 0.0, "preferred_masked": 0, "adds_object": 0} for name in grammars}

    print("\n" + "=" * 78)
    print(f"CHOICE POINT PROBE  model={Path(args.model).name}")
    for task, prefix, distribution in zip(spec["tasks"], prefixes, distributions):
        reports = {name: mask_report(grammar, prefix, distribution) for name, grammar in grammars.items()}
        print(f"\n--- {task['id']}: after {prefix.splitlines()[-1].strip()!r}")
        print(f"    {'token':<14}{'p':>8}   naive    aligned")
        for (token, p, naive_ok), (_, _, aligned_ok) in list(zip(reports["naive"].rows,
                                                                 reports["aligned"].rows))[:args.show]:
            print(f"    {token!r:<14}{p:>8.4f}   {'ok' if naive_ok else 'MASKED':<8} {'ok' if aligned_ok else 'MASKED'}")
        for name, report in reports.items():
            token, renormalised = report.choice or ("<none of the top tokens is legal>", 0.0)
            adds_object = token.strip() not in ("", ")") and ")" not in token
            totals[name]["masked"] += report.masked_mass
            totals[name]["preferred_masked"] += report.preferred_token_is_masked
            totals[name]["adds_object"] += adds_object
            print(f"    {name:<8} masks {report.masked_mass:.3f} of the probability; greedy then writes "
                  f"{token!r} (renormalised p={renormalised:.2f})" + ("   <-- one more object" if adds_object else ""))

    n = len(golds)
    print("\n" + "=" * 78)
    print(f"SUMMARY  model={Path(args.model).name}  tasks={n}  (top-{args.top} tokens per position)")
    for name, total in totals.items():
        print(f"{name:<8} mean masked probability {total['masked'] / n:.3f}   "
              f"preferred token masked {total['preferred_masked']}/{n}   "
              f"greedy adds an object {total['adds_object']}/{n}")
    print("=" * 78)
    return 0


if __name__ == "__main__":
    sys.exit(main())
