"""Rename a gold problem's objects to the names a translation chose, when the
description left the names open.

An abstract description ("9 blocks in 7 towers of heights 1, 1, 1, 1, 1, 1, 3")
does not say which block is where, so a translation may be right and still name
the blocks differently from the gold answer. Planetarium's equivalence accounts
for that by graph isomorphism. An agent that executes in the gold world has to
do the same, or a correct translation fails at the first step for naming alone.

align() looks for an isomorphism between the two initial states (objects and
atoms as a graph, argument positions on the edges). Among the isomorphisms it
keeps the one under which the most goal atoms coincide, since the goal is where
symmetric choices (which tower is which) still matter. When the initial states
are not isomorphic - the translation got the world wrong - there is nothing to
align, and the gold names stand.

Use it only where the description leaves names open: renaming objects that an
explicit description names outright would excuse a real mistake.
"""

from __future__ import annotations

from .pddl import Atom, Formula, Problem, iter_atoms

LIMIT = 5000  # isomorphisms tried; symmetric scenes (many equal towers) have many


def _graph(objects: list[tuple[str, tuple[str, ...]]], atoms: list[Atom]):
    import networkx as nx

    graph = nx.DiGraph()
    for name, types in objects:
        graph.add_node(("object", name), kind=("object", tuple(sorted(types))))
    for index, atom in enumerate(sorted(set(atoms))):
        node = ("atom", index)
        graph.add_node(node, kind=atom[0])
        for position, argument in enumerate(atom[1:]):
            if ("object", argument) not in graph:  # undeclared: matches only another undeclared one
                graph.add_node(("object", argument), kind=("undeclared",))
            graph.add_edge(node, ("object", argument), position=position)
    return graph


def _rename_formula(formula: Formula, mapping: dict[str, str]) -> Formula:
    if formula[0] == "atom":
        return ("atom", rename_atom(formula[1], mapping))
    return (formula[0], *(_rename_formula(child, mapping) for child in formula[1:]))


def rename_atom(atom: Atom, mapping: dict[str, str]) -> Atom:
    return (atom[0], *(mapping.get(term, term) for term in atom[1:]))


def align(gold: Problem, translation: Problem) -> dict[str, str] | None:
    """A mapping gold object -> translation object, or None if the worlds differ."""
    from networkx.algorithms.isomorphism import DiGraphMatcher

    gold_objects, their_objects = list(dict(gold.objects).items()), list(dict(translation.objects).items())
    if len(gold_objects) != len(their_objects):
        return None
    left, right = _graph(gold_objects, gold.init), _graph(their_objects, translation.init)
    matcher = DiGraphMatcher(left, right, node_match=lambda a, b: a["kind"] == b["kind"],
                             edge_match=lambda a, b: a["position"] == b["position"])
    their_goal = set(iter_atoms(translation.goal))
    best, best_score, best_order = None, -1, []
    for tried, pairs in enumerate(matcher.isomorphisms_iter()):
        if tried >= LIMIT:
            break
        mapping = {g[1]: t[1] for g, t in pairs.items() if g[0] == "object"}
        score = sum(rename_atom(atom, mapping) in their_goal for atom in iter_atoms(gold.goal))
        # ties go to the first mapping in sorted order: networkx enumerates in hash order,
        # which changes from one process to the next
        order = sorted(mapping.items())
        if score > best_score or (score == best_score and order < best_order):
            best, best_score, best_order = mapping, score, order
    return best


def renamed(problem: Problem, mapping: dict[str, str]) -> Problem:
    return Problem(problem.name, problem.domain_name,
                   [(mapping.get(name, name), types) for name, types in problem.objects],
                   [rename_atom(atom, mapping) for atom in problem.init],
                   _rename_formula(problem.goal, mapping))
