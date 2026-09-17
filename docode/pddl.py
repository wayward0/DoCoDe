"""The parts of a PDDL domain and problem that DoCoDe needs.

From a domain we only read what constrains a problem file: its name, type
hierarchy, constants and predicate signatures. Actions are kept by name only.

Supported problem fragment: typed or untyped ``:objects``, positive atoms in
``:init``, and goals built from ``and`` / ``or`` / ``not`` over atoms. Numeric
fluents, quantifiers, ``imply`` and metrics raise :class:`UnsupportedPddl`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterator

from .sexpr import PddlSyntaxError, SExpr, parse

OBJECT = "object"

Types = tuple[str, ...]  # more than one entry only for (either ...)
Atom = tuple[str, ...]  # (predicate, arg1, arg2, ...)
Formula = tuple  # ("atom", Atom) | ("not", Formula) | ("and"|"or", Formula, ...)

# "at" is deliberately absent: it is a keyword only in timed initial literals,
# and a very common ordinary predicate name (logistics, gripper, ...).
_UNSUPPORTED_HEADS = {"forall", "exists", "imply", "when", "=", "<", ">", "<=", ">="}


class UnsupportedPddl(ValueError):
    """Well-formed PDDL that is outside the fragment DoCoDe handles."""


@dataclass(frozen=True)
class Predicate:
    name: str
    params: tuple[tuple[str, Types], ...]  # (variable, allowed types)

    @property
    def arity(self) -> int:
        return len(self.params)

    def signature(self) -> str:
        args = " ".join(f"{v} - {_show_types(t)}" for v, t in self.params)
        return f"({self.name}{' ' + args if args else ''})"


@dataclass
class Domain:
    name: str
    requirements: tuple[str, ...] = ()
    types: dict[str, str] = field(default_factory=dict)  # type -> parent type
    constants: list[tuple[str, Types]] = field(default_factory=list)
    predicates: dict[str, Predicate] = field(default_factory=dict)
    actions: tuple[str, ...] = ()

    @property
    def typed(self) -> bool:
        return bool(self.types) or ":typing" in self.requirements

    def all_types(self) -> list[str]:
        """Every type name a problem may use, ``object`` last."""
        names = [t for t in self.types if t != OBJECT]
        for parent in self.types.values():
            if parent != OBJECT and parent not in names:
                names.append(parent)
        return names + [OBJECT]

    def is_subtype(self, child: str, ancestor: str) -> bool:
        if ancestor == OBJECT:
            return True
        seen = set()
        while child not in seen:
            if child == ancestor:
                return True
            seen.add(child)
            if child not in self.types:
                return False
            child = self.types[child]
        return False

    def fits(self, object_types: Types, param_types: Types) -> bool:
        """Can an object declared with ``object_types`` fill a ``param_types`` slot?"""
        return any(self.is_subtype(o, p) for o in object_types for p in param_types)


@dataclass
class Problem:
    name: str
    domain_name: str
    objects: list[tuple[str, Types]]  # declaration order, duplicates preserved
    init: list[Atom]
    goal: Formula


def iter_atoms(formula: Formula) -> Iterator[Atom]:
    if formula[0] == "atom":
        yield formula[1]
    else:
        for child in formula[1:]:
            yield from iter_atoms(child)


def _show_types(types: Types) -> str:
    return types[0] if len(types) == 1 else "(either " + " ".join(types) + ")"


def _parse_type(item: SExpr, what: str) -> Types:
    if isinstance(item, str):
        return (item,)
    if item and item[0] == "either" and all(isinstance(t, str) for t in item[1:]) and len(item) > 1:
        return tuple(item[1:])
    raise PddlSyntaxError(f"malformed type in {what}: {item!r}")


def _parse_typed_list(items: list[SExpr], what: str) -> list[tuple[str, Types]]:
    """``a b - t1 c - t2 d`` -> [(a,(t1,)), (b,(t1,)), (c,(t2,)), (d,(object,))]."""
    result: list[tuple[str, Types]] = []
    pending: list[str] = []
    i = 0
    while i < len(items):
        token = items[i]
        if token == "-":
            if not pending or i + 1 >= len(items):
                raise PddlSyntaxError(f"dangling '-' in {what}")
            types = _parse_type(items[i + 1], what)
            result.extend((name, types) for name in pending)
            pending = []
            i += 2
        elif isinstance(token, str):
            pending.append(token)
            i += 1
        else:
            raise PddlSyntaxError(f"unexpected nested expression in {what}: {token!r}")
    result.extend((name, (OBJECT,)) for name in pending)
    return result


def _parse_formula(expr: SExpr, what: str) -> Formula:
    if not isinstance(expr, list) or not expr or not isinstance(expr[0], str):
        raise PddlSyntaxError(f"malformed formula in {what}: {expr!r}")
    head = expr[0]
    if head in ("and", "or"):
        return (head, *(_parse_formula(child, what) for child in expr[1:]))
    if head == "not":
        if len(expr) != 2:
            raise PddlSyntaxError(f"'not' takes exactly one argument in {what}")
        return ("not", _parse_formula(expr[1], what))
    if head in _UNSUPPORTED_HEADS:
        raise UnsupportedPddl(f"'{head}' in {what} is outside the supported fragment")
    if not all(isinstance(arg, str) for arg in expr):
        raise PddlSyntaxError(f"atom arguments must be names in {what}: {expr!r}")
    return ("atom", tuple(expr))


def _sections(expr: list[SExpr], kind: str) -> tuple[str, list[list[SExpr]]]:
    """Check the ``(define (kind name) ...)`` wrapper; return name and sections."""
    if len(expr) < 2 or expr[0] != "define":
        raise PddlSyntaxError("expected '(define ...'")
    header = expr[1]
    if not isinstance(header, list) or len(header) != 2 or header[0] != kind or not isinstance(header[1], str):
        raise PddlSyntaxError(f"expected '({kind} <name>)' after 'define'")
    sections = expr[2:]
    for section in sections:
        if not isinstance(section, list) or not section or not isinstance(section[0], str):
            raise PddlSyntaxError(f"malformed section in {kind}: {section!r}")
    return header[1], sections  # type: ignore[return-value]


def parse_domain(text: str) -> Domain:
    name, sections = _sections(parse(text), "domain")
    domain = Domain(name=name)
    actions: list[str] = []
    for section in sections:
        key, body = section[0], section[1:]
        if key == ":requirements":
            domain.requirements = tuple(str(r) for r in body)
        elif key == ":types":
            for child, parents in _parse_typed_list(body, ":types"):
                if len(parents) != 1:
                    raise UnsupportedPddl("(either ...) as a parent type is not supported")
                domain.types[child] = parents[0]
        elif key == ":constants":
            domain.constants = _parse_typed_list(body, ":constants")
        elif key == ":predicates":
            for pred in body:
                if not isinstance(pred, list) or not pred or not isinstance(pred[0], str):
                    raise PddlSyntaxError(f"malformed predicate declaration: {pred!r}")
                params = _parse_typed_list(pred[1:], f"predicate {pred[0]}")
                domain.predicates[pred[0]] = Predicate(pred[0], tuple(params))
        elif key in (":action", ":durative-action"):
            if body and isinstance(body[0], str):
                actions.append(body[0])
    domain.actions = tuple(actions)
    return domain


def parse_problem(text: str) -> Problem:
    name, sections = _sections(parse(text), "problem")
    found: dict[str, list[SExpr]] = {}
    for section in sections:
        key = section[0]
        if key in found:
            raise PddlSyntaxError(f"section {key} appears twice")
        found[key] = section[1:]  # type: ignore[index]
    for required in (":domain", ":init", ":goal"):
        if required not in found:
            raise PddlSyntaxError(f"missing {required} section")
    for key in found:
        if key not in (":domain", ":objects", ":init", ":goal", ":requirements"):
            raise UnsupportedPddl(f"problem section {key} is outside the supported fragment")

    domain_body = found[":domain"]
    if len(domain_body) != 1 or not isinstance(domain_body[0], str):
        raise PddlSyntaxError("expected '(:domain <name>)'")
    if len(found[":goal"]) != 1:
        raise PddlSyntaxError("(:goal ...) must contain exactly one formula")

    init: list[Atom] = []
    for fact in found[":init"]:
        formula = _parse_formula(fact, ":init")
        if formula[0] != "atom":
            raise UnsupportedPddl("only positive atoms are supported in :init")
        init.append(formula[1])

    return Problem(
        name=name,
        domain_name=domain_body[0],
        objects=_parse_typed_list(found.get(":objects", []), ":objects"),
        init=init,
        goal=_parse_formula(found[":goal"][0], ":goal"),
    )
