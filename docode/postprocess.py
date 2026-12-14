"""Repair an unconstrained answer after the fact: the cheap alternative to constrained decoding.

Three steps, each including the one before:

PPp  close the parentheses the answer left open
PPn  rename every predicate the domain does not have to the most similarly spelled one that
     takes the same number of arguments of those types
PPa  the same, but a hand-written alias table is consulted first

PPa is an upper bound, not a fair baseline: its table was written after looking at the
mistakes in the stored outputs.
"""

from __future__ import annotations

from difflib import SequenceMatcher

from .extract import extract_pddl
from .pddl import Atom, Domain, Formula, Problem, parse_problem
from .serialize import problem_text

STEPS = ("PPp", "PPn", "PPa")
ALIASES = {"floor-tile": {"above": "up", "below": "down"}}


def close_parentheses(text: str) -> str:
    """Append what is missing at the end; comments are not expected in an answer."""
    return text.rstrip() + ")" * max(0, text.count("(") - text.count(")"))


def nearest_predicate(domain: Domain, atom: Atom, types: dict[str, tuple[str, ...]],
                      aliases: dict[str, str] | None = None) -> str:
    """The name to use instead of ``atom[0]``; unchanged if the domain has it or nothing fits."""
    name, args = atom[0], atom[1:]
    if name in domain.predicates:
        return name
    if aliases and name in aliases:
        return aliases[name]
    fitting = [p.name for p in domain.predicates.values()
               if p.arity == len(args) and all(a not in types or domain.fits(types[a], allowed)
                                               for a, (_, allowed) in zip(args, p.params))]
    return max(fitting, key=lambda p: SequenceMatcher(None, name, p).ratio(), default=name)


def postprocess(text: str, domain: Domain, step: str) -> str:
    """``text`` (a raw reply) repaired up to ``step``; what cannot be read is returned as it is."""
    pddl = extract_pddl(text)
    if pddl is None:
        return text
    pddl = close_parentheses(pddl)
    if step == "PPp":
        return pddl
    try:
        problem = parse_problem(pddl)
    except ValueError:
        return pddl
    types = dict(domain.constants) | dict(problem.objects)
    aliases = ALIASES.get(domain.name) if step == "PPa" else None

    def fix(atom: Atom) -> Atom:
        return (nearest_predicate(domain, atom, types, aliases), *atom[1:])

    def walk(formula: Formula) -> Formula:
        if formula[0] == "atom":
            return ("atom", fix(formula[1]))
        return (formula[0], *(walk(child) for child in formula[1:]))

    repaired = Problem(problem.name, problem.domain_name, problem.objects,
                       [fix(atom) for atom in problem.init], walk(problem.goal))
    if (repaired.init, repaired.goal) == (problem.init, problem.goal):
        return pddl  # nothing to rename: leave the answer's own text alone
    try:
        return problem_text(repaired, domain)
    except ValueError:  # an (either ...) type or a negated conjunction
        return pddl
