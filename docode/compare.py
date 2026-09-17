"""A strict stand-in for semantic equivalence, for tasks that name their objects.

Two problems match if they declare the same objects and state the same init
facts and the same goal, ignoring order. This is stricter than true
equivalence (it does not allow renaming objects), which is fine when the task
description fixes the names. Planetarium's checker replaces it for the real
experiments.
"""

from __future__ import annotations

from .pddl import Formula, Problem


def same_problem(predicted: Problem, gold: Problem) -> bool:
    return (set(predicted.objects) == set(gold.objects)
            and set(predicted.init) == set(gold.init)
            and _normalise(predicted.goal) == _normalise(gold.goal))


def _normalise(formula: Formula):
    """Flatten nested and/or, drop one-element and/or, and sort children."""
    head = formula[0]
    if head == "atom":
        return formula
    if head == "not":
        return ("not", _normalise(formula[1]))
    children = []
    for child in map(_normalise, formula[1:]):
        if child[0] == head:
            children.extend(child[1])
        else:
            children.append(child)
    if len(children) == 1:
        return children[0]
    return (head, tuple(sorted(children, key=repr)))
