"""Write a problem in the one fixed layout that the grammars accept.

Used to normalise gold problems (so "the grammar accepts every gold problem"
is a meaningful test) and to keep few-shot examples in the prompt consistent
with what the constrained decoder is allowed to produce.

    (define (problem NAME)
      (:domain DOMAIN)
      (:objects
        a b - block)
      (:init
        (on a b)
        (clear a))
      (:goal (and
        (on b a)))
    )
"""

from __future__ import annotations

from .grammar.problem_grammar import CLOSING, ITEM_BREAKS, SECTION_BREAK
from .pddl import Domain, Formula, Problem

_LINE = ITEM_BREAKS[1]


def header_text(problem: Problem, domain: Domain) -> str:
    """Stage-1 text: up to and including ``(:objects ...)``."""
    if domain.typed:
        groups: list[tuple[str, list[str]]] = []
        for name, types in problem.objects:
            if len(types) != 1:
                raise ValueError(f"object '{name}' has an (either ...) type; the fixed layout cannot express it")
            if groups and groups[-1][0] == types[0]:
                groups[-1][1].append(name)
            else:
                groups.append((types[0], [name]))
        objects = "".join(f"{_LINE}{' '.join(names)} - {type_}" for type_, names in groups)
    else:
        objects = "".join(f" {name}" for name, _ in problem.objects)
    return (f"(define (problem {problem.name}){SECTION_BREAK}"
            f"(:domain {problem.domain_name}){SECTION_BREAK}(:objects{objects})")


def body_text(problem: Problem) -> str:
    """Stage-2 text: ``:init``, ``:goal`` and the closing parenthesis."""
    init = "".join(f"{_LINE}({' '.join(atom)})" for atom in problem.init)
    return (f"{SECTION_BREAK}(:init{init}){SECTION_BREAK}"
            f"(:goal {_formula(problem.goal)}){CLOSING}")


def problem_text(problem: Problem, domain: Domain) -> str:
    return header_text(problem, domain) + body_text(problem)


def _formula(formula: Formula) -> str:
    head = formula[0]
    if head == "atom":
        return "(" + " ".join(formula[1]) + ")"
    if head == "not":
        if formula[1][0] != "atom":
            raise ValueError("the fixed layout only allows 'not' directly around an atom")
        return f"(not {_formula(formula[1])})"
    return f"({head}" + "".join(_LINE + _formula(child) for child in formula[1:]) + ")"
