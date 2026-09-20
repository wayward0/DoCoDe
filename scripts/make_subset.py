"""Draw a stratified, reproducible subset of Planetarium's test split.

    .venv-eval/bin/python scripts/make_subset.py --per-cell 25

Strata: domain x init abstract/explicit x goal abstract/explicit (8 cells).
Writes data/planetarium/ (git-ignored; regenerate with the same seed instead):
    subset.jsonl        one task per line
    examples.json       per domain, a list of small training problems with distinct init/goal
                        templates, alternating explicit and abstract descriptions (few-shot pool)
    domains/<name>.pddl the domain files Planetarium evaluates against

Every gold problem is checked against DoCoDe's own reader, checker and all
three grammar levels. A gold answer the grammars reject would make constrained
decoding unable to be right, so such tasks are reported and left out.

If huggingface.co is slow or blocked:  HF_ENDPOINT=https://hf-mirror.com
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from docode.conformance import check_problem  # noqa: E402
from docode.grammar import (  # noqa: E402
    body_grammar, domain_problem_grammar, generic_problem_grammar, header_grammar, objects_from_header,
)
from docode.pddl import parse_domain, parse_problem  # noqa: E402
from docode.serialize import body_text, header_text, problem_text  # noqa: E402

KEEP = ("id", "name", "domain", "init", "goal", "num_objects", "problem_pddl", "natural_language",
        "init_is_abstract", "goal_is_abstract", "init_num_propositions", "goal_num_propositions",
        "is_placeholder")


def coverage_problem(domain, pddl: str) -> str | None:
    """None if DoCoDe can represent this gold answer at every level, else the reason."""
    try:
        problem = parse_problem(pddl)
        issues = check_problem(domain, problem)
        if issues:
            return f"checker: {issues[0].kind.value}"
        text = problem_text(problem, domain)
        if not generic_problem_grammar().accepts(text):
            return "L1 grammar rejects it"
        if not domain_problem_grammar(domain).accepts(text):
            return "L2 grammar rejects it"
        header = header_text(problem, domain)
        if not (header_grammar(domain).accepts(header)
                and body_grammar(domain, objects_from_header(header)).accepts(body_text(problem))):
            return "L3 grammar rejects it"
    except Exception as error:  # noqa: BLE001 - any failure means "not covered"
        return f"{type(error).__name__}: {error}"[:120]
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--per-cell", type=int, default=25)
    parser.add_argument("--max-objects", type=int, default=10)
    parser.add_argument("--max-propositions", type=int, default=40, help="init + goal")
    parser.add_argument("--domains", nargs="+", default=["blocksworld", "gripper"])
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--pool", type=int, default=8, help="few-shot examples kept per domain")
    args = parser.parse_args()

    import planetarium
    from datasets import load_dataset

    out = ROOT / "data/planetarium"
    (out / "domains").mkdir(parents=True, exist_ok=True)
    domains = {}
    for name in args.domains:
        (out / "domains" / f"{name}.pddl").write_text(planetarium.DOMAINS[name])
        domains[name] = parse_domain(planetarium.DOMAINS[name])

    dataset = load_dataset("BatsResearch/planetarium")
    rng = random.Random(args.seed)

    def small(row):
        return (row["domain"] in domains and row["num_objects"] <= args.max_objects
                and row["init_num_propositions"] + row["goal_num_propositions"] <= args.max_propositions)

    cells: dict[tuple, list[int]] = {}
    for i, row in enumerate(dataset["test"].select_columns(
            ["domain", "num_objects", "init_is_abstract", "goal_is_abstract",
             "init_num_propositions", "goal_num_propositions"])):
        if small(row):
            cells.setdefault((row["domain"], row["init_is_abstract"], row["goal_is_abstract"]), []).append(i)

    chosen, rejected = [], Counter()
    for cell in sorted(cells):
        indices = cells[cell][:]
        rng.shuffle(indices)
        taken = 0
        for i in indices:
            if taken == args.per_cell:
                break
            row = dataset["test"][i]
            reason = coverage_problem(domains[row["domain"]], row["problem_pddl"])
            if reason:
                rejected[reason] += 1
                continue
            chosen.append({key: row[key] for key in KEEP})
            taken += 1
        print(f"{cell[0]:<12} init_abstract={cell[1]} goal_abstract={cell[2]}: "
              f"{taken} taken of {len(indices)} candidates")

    # Few-shot pool: explicit, abstract, explicit, ... each with a new (init, goal) template pair.
    examples = {name: [] for name in domains}
    seen = {name: set() for name in domains}
    for row in dataset["train"]:
        name = row["domain"]
        if name not in domains or len(examples[name]) >= args.pool or not 3 <= row["num_objects"] <= 6:
            continue
        want_abstract = len(examples[name]) % 2 == 1
        abstract = bool(row["init_is_abstract"] and row["goal_is_abstract"])
        explicit = not row["init_is_abstract"] and not row["goal_is_abstract"]
        # A new init template AND a new goal template each time (within the description style):
        # examples that all start from the same kind of state invite small models to copy it.
        keys = {(want_abstract, "init", row["init"]), (want_abstract, "goal", row["goal"])}
        if not (abstract if want_abstract else explicit) or keys & seen[name]:
            continue
        if coverage_problem(domains[name], row["problem_pddl"]) is None:
            seen[name] |= keys
            examples[name].append({key: row[key] for key in KEEP})

    with (out / "subset.jsonl").open("w") as handle:
        for task in chosen:
            handle.write(json.dumps(task, ensure_ascii=False) + "\n")
    (out / "examples.json").write_text(json.dumps(examples, indent=2, ensure_ascii=False))
    print(f"\n{len(chosen)} tasks -> {out / 'subset.jsonl'};  examples per domain: { {k: len(v) for k, v in examples.items()} }")
    if rejected:
        print("gold answers DoCoDe cannot represent (left out):")
        for reason, count in rejected.most_common():
            print(f"  {count:>4}  {reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
