from __future__ import annotations

import copy
from pathlib import Path

from docode.grammar import body_grammar, header_grammar, objects_from_header
from docode.pddl import Domain, Problem, parse_domain, parse_problem
from docode.serialize import body_text, header_text

DOMAINS = Path(__file__).resolve().parent.parent / "data" / "domains"


def load(domain_name: str) -> tuple[Domain, Problem]:
    folder = DOMAINS / domain_name
    domain = parse_domain((folder / "domain.pddl").read_text())
    problem = parse_problem((folder / "example_problem.pddl").read_text())
    return domain, problem


def mutated(problem: Problem, **changes) -> Problem:
    clone = copy.deepcopy(problem)
    for attribute, value in changes.items():
        setattr(clone, attribute, value)
    return clone


def l3_accepts(domain: Domain, problem: Problem) -> bool:
    """Run the two-stage L3 protocol on a problem's canonical text."""
    header = header_text(problem, domain)
    if not header_grammar(domain).accepts(header):
        return False
    objects = objects_from_header(header)
    return body_grammar(domain, objects).accepts(body_text(problem))
