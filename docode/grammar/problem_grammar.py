"""Grammars for PDDL problem files at constraint levels L1-L3 (PLAN.md section 4).

L1  ``generic_problem_grammar``   any well-formed problem file
L2  ``domain_problem_grammar``    + predicate names, arities, type names and the
                                  domain name are taken from the domain file
L3  ``header_grammar`` then       + atom arguments must be declared objects of a
    ``body_grammar``                fitting type

L3 is context-sensitive (the objects are chosen by the model while it writes),
so it is generated in two stages: the header grammar covers the text up to the
objects; the declared objects are read back with :func:`objects_from_header`;
the body grammar for ``:init`` and ``:goal`` is then compiled for exactly those
objects.

Where stage 1 stops matters (``aligned``). If the grammar ends right at the
``)`` that closes ``(:objects``, that ``)`` is also a *choice point*: the model
decides between one more object and closing. A model that would naturally emit
the single token ``)\n`` finds it masked (it overshoots the end of the grammar),
is left with a bare ``)`` it considers unlikely, and prefers to keep listing
objects: Qwen2.5-1.5B declared ``a b c ... z`` for a two-block task. With
``aligned=True`` (default) stage 1 runs on through the fixed text
``\n  (:init``, so every token the model likes at the choice point stays legal
and the grammar ends where there is nothing left to choose. ``aligned=False``
keeps the naive split, to reproduce and measure the effect.

All levels share one fixed layout (see :mod:`docode.serialize`). Whitespace is
deliberately bounded: a grammar with free whitespace lets a model loop on
newlines forever.
"""

from __future__ import annotations

from ..pddl import Domain, Types, parse_problem
from .cfg import Chars, Grammar, Node, Ref, alt, plus, seq, star

SECTION_BREAK = "\n  "
ITEM_BREAKS = (" ", "\n    ")
CLOSING = "\n)"
INIT_OPEN = "(:init"
_EMPTY_GOAL = f"{SECTION_BREAK}(:goal (and)){CLOSING}"


def _add_shared_rules(g: Grammar) -> None:
    g.add("sep", alt(*ITEM_BREAKS))
    # The hyphen is a separate alternative, not part of the character class:
    # grammar engines disagree on how a literal '-' inside [...] is written.
    g.add("name", seq(Chars("a-z"), star(alt(Chars("a-z0-9_"), "-"))))


def _add_init_and_goal(g: Grammar) -> None:
    """Needs an ``atom`` rule."""
    atom, sep, gd = Ref("atom"), Ref("sep"), Ref("gd")
    g.add("facts", seq(star(seq(sep, atom)), ")"), comment="the rest of (:init after its opening")
    g.add("init", seq(INIT_OPEN, Ref("facts")))
    g.add("literal", alt(atom, seq("(not ", atom, ")")))
    g.add("gd", alt(
        Ref("literal"),
        seq("(and", plus(seq(sep, gd)), ")"),
        seq("(or", plus(seq(sep, gd)), ")"),
    ))
    g.add("goal", seq("(:goal ", gd, ")"))


def _header(problem_name: Node, domain_name: Node | str) -> list[Node | str]:
    return ["(define (problem ", problem_name, ")", SECTION_BREAK,
            "(:domain ", domain_name, ")", SECTION_BREAK, Ref("objects")]


def _body() -> list[Node | str]:
    return [SECTION_BREAK, Ref("init"), SECTION_BREAK, Ref("goal"), CLOSING]


def _add_domain_objects(g: Grammar, domain: Domain) -> None:
    name, sep = Ref("name"), Ref("sep")
    if domain.typed:
        g.add("type", alt(*domain.all_types()))
        g.add("objgroup", seq(name, star(seq(" ", name)), " - ", Ref("type")))
        g.add("objects", seq("(:objects", plus(seq(sep, Ref("objgroup"))), ")"))
    else:
        g.add("objects", seq("(:objects", plus(seq(sep, name)), ")"))


# ------------------------------------------------------------------ L1

def generic_problem_grammar() -> Grammar:
    g = Grammar()
    name, sep = Ref("name"), Ref("sep")
    g.add("root", seq(*_header(name, name), *_body()))
    _add_shared_rules(g)
    # Each item is an object name or a "- type" annotation, told apart by its first
    # character. Grouping names as name (" " name)* instead, between separators that
    # may also be " ", reads k objects in 2^(k-1) ways; an engine that tracks every
    # reading while decoding then slows down exponentially as a model lists objects.
    g.add("objitem", alt(name, seq("- ", name)), comment="an object, or the type of those before it")
    g.add("objects", seq("(:objects", plus(seq(sep, Ref("objitem"))), ")"))
    g.add("atom", seq("(", name, star(seq(" ", name)), ")"))
    _add_init_and_goal(g)
    return g


# ------------------------------------------------------------------ L2

def domain_problem_grammar(domain: Domain) -> Grammar:
    if not domain.predicates:
        raise ValueError(f"domain '{domain.name}' declares no predicates")
    g = Grammar()
    g.add("root", seq(*_header(Ref("name"), domain.name), *_body()))
    _add_shared_rules(g)
    _add_domain_objects(g, domain)

    rules = []
    for i, predicate in enumerate(domain.predicates.values()):
        parts: list[Node | str] = [f"({predicate.name}"]
        for _ in predicate.params:
            parts += [" ", Ref("name")]
        parts.append(")")
        rules.append(g.add(f"p{i}", seq(*parts), comment=predicate.signature()))
    g.add("atom", alt(*rules))
    _add_init_and_goal(g)
    return g


# ------------------------------------------------------------------ L3

def header_grammar(domain: Domain, aligned: bool = True) -> Grammar:
    """Stage 1: up to ``(:objects ...)``, plus the opening of ``:init`` if ``aligned``."""
    g = Grammar()
    tail = [SECTION_BREAK, INIT_OPEN] if aligned else []
    g.add("root", seq(*_header(Ref("name"), domain.name), *tail))
    _add_shared_rules(g)
    _add_domain_objects(g, domain)
    return g


def objects_from_header(header: str) -> list[tuple[str, Types]]:
    """Read the declared objects back out of a stage-1 output (either split)."""
    rest = ")" if header.endswith(INIT_OPEN) else f"{SECTION_BREAK}{INIT_OPEN})"
    return parse_problem(header + rest + _EMPTY_GOAL).objects


def body_grammar(domain: Domain, objects: list[tuple[str, Types]], aligned: bool = True) -> Grammar:
    """Stage 2: ``:init`` and ``:goal`` over the given objects only.

    ``aligned`` must match the header grammar that produced the objects.
    """
    pool: dict[str, Types] = dict(domain.constants)
    for name, types in objects:
        pool.setdefault(name, types)

    g = Grammar()
    g.add("root", seq(Ref("facts"), *_body()[2:]) if aligned else seq(*_body()))
    _add_shared_rules(g)

    slot_rules: dict[Types, Ref | None] = {}

    def slot(param_types: Types) -> Ref | None:
        if param_types not in slot_rules:
            fitting = [name for name, types in pool.items() if domain.fits(types, param_types)]
            slot_rules[param_types] = (
                g.add(f"t{len(slot_rules)}", alt(*fitting), comment="objects of type " + "/".join(param_types))
                if fitting else None
            )
        return slot_rules[param_types]

    rules = []
    for i, predicate in enumerate(domain.predicates.values()):
        slots = [slot(param_types) for _, param_types in predicate.params]
        if any(s is None for s in slots):
            continue  # no declared object can fill one of its arguments
        parts: list[Node | str] = [f"({predicate.name}"]
        for s in slots:
            parts += [" ", s]
        parts.append(")")
        rules.append(g.add(f"p{i}", seq(*parts), comment=predicate.signature()))
    if not rules:
        raise ValueError("no predicate of the domain can be instantiated with the declared objects")
    g.add("atom", alt(*rules))
    _add_init_and_goal(g)
    return g
