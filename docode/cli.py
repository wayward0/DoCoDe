"""Command line entry point: ``python -m docode.cli --help``."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .conformance import ELIMINATED_AT_LEVEL, check_problem_text, lowest_sufficient_level
from .grammar import (
    body_grammar,
    domain_problem_grammar,
    generic_problem_grammar,
    header_grammar,
    objects_from_header,
)
from .pddl import parse_domain


def _cmd_grammar(args: argparse.Namespace) -> int:
    if args.level == 1:
        grammar = generic_problem_grammar()
    else:
        if not args.domain:
            print("--domain is required for levels 2 and 3", file=sys.stderr)
            return 2
        domain = parse_domain(Path(args.domain).read_text())
        if args.level == 2:
            grammar = domain_problem_grammar(domain)
        elif args.header:
            objects = objects_from_header(Path(args.header).read_text())
            grammar = body_grammar(domain, objects)
        else:
            grammar = header_grammar(domain)
    print(grammar.to_gbnf(), end="")
    return 0


def _cmd_check(args: argparse.Namespace) -> int:
    domain = parse_domain(Path(args.domain).read_text())
    issues = check_problem_text(domain, Path(args.problem).read_text())
    if not issues:
        print("OK: the problem conforms to the domain.")
        return 0
    for issue in issues:
        level = ELIMINATED_AT_LEVEL[issue.kind]
        prevented = f"L{level} prevents this" if level else "no level prevents this"
        print(f"[{issue.kind.value}] {issue.where}: {issue.message}  ({prevented})")
    needed = lowest_sufficient_level(issues)
    print(f"\nLowest constraint level that would have prevented all of these: "
          f"{'none' if needed is None else f'L{needed}'}")
    return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="docode", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    grammar = commands.add_parser("grammar", help="print a GBNF grammar for problem files")
    grammar.add_argument("--level", type=int, choices=(1, 2, 3), required=True)
    grammar.add_argument("--domain", help="domain file (levels 2 and 3)")
    grammar.add_argument("--header", help="level 3 only: a stage-1 output; prints the stage-2 grammar "
                                          "for its objects instead of the stage-1 grammar")
    grammar.set_defaults(run=_cmd_grammar)

    check = commands.add_parser("check", help="check a problem file against a domain")
    check.add_argument("--domain", required=True)
    check.add_argument("--problem", required=True)
    check.set_defaults(run=_cmd_check)

    args = parser.parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
