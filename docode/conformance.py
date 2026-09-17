"""Check a problem file against its domain and classify what is wrong.

Every issue kind is tagged with the lowest constraint level (L1-L3, see
PLAN.md section 4) whose grammar makes that mistake impossible. This gives the
"addressable share" statistic: of all failures of an unconstrained model, how
many could constrained decoding have prevented at all?

Semantic mistakes (wrong or missing facts that are still well-typed) are not
detectable here; they need a gold problem to compare against.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from .pddl import Domain, Problem, UnsupportedPddl, iter_atoms, parse_problem
from .sexpr import PddlSyntaxError


class IssueKind(str, Enum):
    SYNTAX = "syntax"
    UNSUPPORTED = "unsupported_construct"
    DOMAIN_NAME = "domain_name_mismatch"
    UNKNOWN_TYPE = "unknown_type"
    UNKNOWN_PREDICATE = "unknown_predicate"
    ARITY = "arity_mismatch"
    UNDECLARED_OBJECT = "undeclared_object"
    TYPE_MISMATCH = "type_mismatch"
    DUPLICATE_OBJECT = "duplicate_object"


# Lowest level that rules the mistake out by construction; None = no level does.
ELIMINATED_AT_LEVEL: dict[IssueKind, int | None] = {
    IssueKind.SYNTAX: 1,
    IssueKind.UNSUPPORTED: 1,
    IssueKind.DOMAIN_NAME: 2,
    IssueKind.UNKNOWN_TYPE: 2,
    IssueKind.UNKNOWN_PREDICATE: 2,
    IssueKind.ARITY: 2,
    IssueKind.UNDECLARED_OBJECT: 3,
    IssueKind.TYPE_MISMATCH: 3,
    IssueKind.DUPLICATE_OBJECT: None,
}


@dataclass(frozen=True)
class Issue:
    kind: IssueKind
    where: str  # "problem", ":domain", ":objects", ":init" or ":goal"
    message: str


def check_problem(domain: Domain, problem: Problem) -> list[Issue]:
    issues: list[Issue] = []

    if problem.domain_name != domain.name:
        issues.append(Issue(
            IssueKind.DOMAIN_NAME, ":domain",
            f"problem refers to domain '{problem.domain_name}', expected '{domain.name}'",
        ))

    known_types = set(domain.all_types())
    objects: dict[str, tuple[str, ...]] = dict(domain.constants)
    declared: set[str] = set()
    for name, types in problem.objects:
        if name in declared:
            issues.append(Issue(IssueKind.DUPLICATE_OBJECT, ":objects", f"object '{name}' is declared twice"))
        declared.add(name)
        unknown = [t for t in types if t not in known_types]
        if unknown:
            issues.append(Issue(
                IssueKind.UNKNOWN_TYPE, ":objects",
                f"object '{name}' has type '{unknown[0]}', which the domain does not define",
            ))
        objects.setdefault(name, types)

    sections = [(":init", problem.init), (":goal", list(iter_atoms(problem.goal)))]
    for where, atoms in sections:
        for atom in atoms:
            issues.extend(_check_atom(domain, objects, known_types, atom, where))
    return issues


def _check_atom(domain, objects, known_types, atom, where) -> list[Issue]:
    name, args = atom[0], atom[1:]
    shown = "(" + " ".join(atom) + ")"
    predicate = domain.predicates.get(name)
    if predicate is None:
        return [Issue(IssueKind.UNKNOWN_PREDICATE, where, f"{shown}: the domain has no predicate '{name}'")]
    if len(args) != predicate.arity:
        return [Issue(
            IssueKind.ARITY, where,
            f"{shown}: '{name}' takes {predicate.arity} argument(s), got {len(args)}",
        )]

    issues = []
    for arg, (_, param_types) in zip(args, predicate.params):
        if arg not in objects:
            issues.append(Issue(IssueKind.UNDECLARED_OBJECT, where, f"{shown}: '{arg}' is not a declared object"))
            continue
        object_types = objects[arg]
        if any(t not in known_types for t in object_types):
            continue  # already reported as UNKNOWN_TYPE
        if not domain.fits(object_types, param_types):
            issues.append(Issue(
                IssueKind.TYPE_MISMATCH, where,
                f"{shown}: '{arg}' is a {'/'.join(object_types)}, "
                f"but '{name}' expects a {'/'.join(param_types)} there",
            ))
    return issues


def check_problem_text(domain: Domain, text: str) -> list[Issue]:
    """Like :func:`check_problem`, but also reports text that does not parse."""
    try:
        problem = parse_problem(text)
    except UnsupportedPddl as err:
        return [Issue(IssueKind.UNSUPPORTED, "problem", str(err))]
    except PddlSyntaxError as err:
        return [Issue(IssueKind.SYNTAX, "problem", str(err))]
    return check_problem(domain, problem)


def lowest_sufficient_level(issues: list[Issue]) -> int | None:
    """Lowest constraint level that would have prevented *all* given issues.

    Returns 0 for an empty list and ``None`` if some issue is beyond every level.
    """
    level = 0
    for issue in issues:
        needed = ELIMINATED_AT_LEVEL[issue.kind]
        if needed is None:
            return None
        level = max(level, needed)
    return level
