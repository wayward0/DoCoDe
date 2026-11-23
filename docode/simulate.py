"""Run a plan on a problem: the STRIPS part of what VAL does.

Only what the Planetarium domains need: typed parameters, preconditions built
from and / or / not over atoms, effects that add or delete atoms. Anything else
(conditional effects, quantifiers, numbers) raises UnsupportedPddl, rather than
being simulated wrongly.

Kept apart from docode.pddl on purpose: the grammars and the checker need only
the predicate signatures, and should not start failing on a domain whose
actions this module cannot read.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product

from .pddl import (Atom, Domain, Formula, Problem, Types, UnsupportedPddl, _parse_formula, _parse_typed_list,
                   _sections, parse)
from .sexpr import PddlSyntaxError


@dataclass(frozen=True)
class ActionSchema:
    name: str
    params: tuple[str, ...]  # variables, "?x" style
    param_types: tuple[Types, ...]
    precondition: Formula | None
    add: tuple[Atom, ...]
    delete: tuple[Atom, ...]


def parse_actions(domain_text: str) -> dict[str, ActionSchema]:
    _, sections = _sections(parse(domain_text), "domain")
    actions = {}
    for section in sections:
        if section[0] != ":action":
            continue
        name, fields = section[1], section[2:]
        values = dict(zip(fields[::2], fields[1::2]))
        typed = _parse_typed_list(values.get(":parameters", []), f"action {name}")
        params, param_types = tuple(v for v, _ in typed), tuple(t for _, t in typed)
        pre = values.get(":precondition")
        precondition = _parse_formula(pre, f"precondition of {name}") if pre not in (None, []) else None
        add, delete = [], []
        _effects(values.get(":effect", []), add, delete, name)
        actions[name] = ActionSchema(name, params, param_types, precondition, tuple(add), tuple(delete))
    return actions


def _effects(expr, add: list, delete: list, action: str) -> None:
    if expr == []:
        return
    if not isinstance(expr, list) or not expr:
        raise PddlSyntaxError(f"malformed effect of {action}: {expr!r}")
    if expr[0] == "and":
        for child in expr[1:]:
            _effects(child, add, delete, action)
    elif expr[0] == "not":
        inner = _parse_formula(expr[1], f"effect of {action}")
        if inner[0] != "atom":
            raise UnsupportedPddl(f"effect of {action}: 'not' around a non-atom")
        delete.append(inner[1])
    elif expr[0] in ("when", "forall", "increase", "decrease", "assign"):
        raise UnsupportedPddl(f"effect of {action}: '{expr[0]}' is outside the supported fragment")
    else:
        add.append(_parse_formula(expr, f"effect of {action}")[1])


def holds(formula: Formula | None, state: set[Atom]) -> bool:
    if formula is None:
        return True
    head = formula[0]
    if head == "atom":
        return formula[1] in state
    if head == "not":
        return not holds(formula[1], state)
    if head == "and":
        return all(holds(child, state) for child in formula[1:])
    return any(holds(child, state) for child in formula[1:])  # "or"


def _bind(formula: Formula | None, binding: dict[str, str]) -> Formula | None:
    if formula is None:
        return None
    if formula[0] == "atom":
        return ("atom", _bind_atom(formula[1], binding))
    return (formula[0], *(_bind(child, binding) for child in formula[1:]))


def _bind_atom(atom: Atom, binding: dict[str, str]) -> Atom:
    return tuple(binding.get(term, term) for term in atom)


def false_atoms(formula: Formula, state: set[Atom]) -> list[tuple[Atom, bool]]:
    """The atoms the formula reads that the state gets wrong, with what should hold.

    ("clear", "x"), True  - the state should have (clear x) but does not;
    ("clear", "x"), False - the state has (clear x) but should not.
    """
    if formula[0] == "atom":
        return [] if formula[1] in state else [(formula[1], True)]
    if formula[0] == "not":
        inner = formula[1]
        return [(inner[1], False)] if inner[0] == "atom" and inner[1] in state else []
    found: list[tuple[Atom, bool]] = []
    for child in formula[1:]:
        found += false_atoms(child, state)
    return found


def run_plan(actions: dict[str, ActionSchema], problem: Problem,
             plan: list[tuple[str, ...]]) -> tuple[bool, str]:
    """(does the plan reach the goal, and if not, where it went wrong)."""
    state = set(problem.init)
    for step, (name, *args) in enumerate(plan, 1):
        schema = actions.get(name)
        if schema is None:
            return False, f"step {step}: the domain has no action '{name}'"
        if len(args) != len(schema.params):
            return False, f"step {step}: '{name}' takes {len(schema.params)} argument(s), got {len(args)}"
        binding = dict(zip(schema.params, args))
        precondition = _bind(schema.precondition, binding)
        if not holds(precondition, state):
            detail = ", ".join(f"({' '.join(a)}) should be {'true' if want else 'false'}"
                               for a, want in false_atoms(precondition, state)) or "the condition is unreadable"
            return False, (f"step {step}: precondition of ({name} {' '.join(args)}) does not hold "
                           f"({detail})")
        state -= {_bind_atom(atom, binding) for atom in schema.delete}
        state |= {_bind_atom(atom, binding) for atom in schema.add}
    if not holds(problem.goal, state):
        return False, "the plan ends without reaching the goal"
    return True, ""


def _relaxed_holds(formula: Formula | None, reached: set[Atom]) -> bool:
    """Delete relaxation: a negative condition is taken to be achievable."""
    if formula is None:
        return True
    head = formula[0]
    if head == "atom":
        return formula[1] in reached
    if head == "not":
        return True
    if head == "and":
        return all(_relaxed_holds(child, reached) for child in formula[1:])
    return any(_relaxed_holds(child, reached) for child in formula[1:])


def relaxed_reachable(domain: Domain, actions: dict[str, ActionSchema], problem: Problem) -> bool:
    """Can the goal be reached if actions only ever add facts?

    False is a proof that no plan exists, in any domain. True proves a plan exists
    only where deleting never matters - floor-tile is such a domain (see
    docode.verify) - and is otherwise just "not ruled out".
    """
    objects = list(dict(problem.objects).items())
    grounded = []
    for schema in actions.values():
        options = [[name for name, types in objects if domain.fits(types, wanted)] for wanted in schema.param_types]
        for args in product(*options):
            binding = dict(zip(schema.params, args))
            grounded.append((_bind(schema.precondition, binding),
                             {_bind_atom(atom, binding) for atom in schema.add}))
    reached = set(problem.init)
    changed = True
    while changed:
        changed = False
        for precondition, adds in grounded:
            if not adds <= reached and _relaxed_holds(precondition, reached):
                reached |= adds
                changed = True
    return _relaxed_holds(problem.goal, reached)
