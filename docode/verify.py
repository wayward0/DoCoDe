"""Checks a problem file can fail without anyone knowing the right answer.

Constrained decoding and the conformance checker see only form. Two things a
planner-side verifier can see beyond form, still without a gold answer:

* invariant_violations - the initial state describes a world that cannot exist
  (a block both on the table and on another block, a ball in two rooms), or the
  goal asks for one. The rules per domain are the :init assumptions Planetarium
  lists in its ASSUMPTIONS.md, plus a few equally physical ones marked [+].
  "Exactly one" rules apply to :init, which describes a whole state; the goal
  is partial, so only its "at most one" rules apply.
* solvable - the problem has a plan. For blocksworld and gripper, Planetarium's
  own oracle plans it and the plan is run on the problem (docode.simulate):
  the benchmark's definition of solvable, with our simulator standing in for
  VAL. Planetarium has no floor-tile planner (it falls back on Fast Downward),
  but there the delete relaxation is exact: painting is never undone, moves
  are reversible on a fixed grid, and a robot can switch to any available
  colour, so any colour it cannot get back is simply used first. So a
  floor-tile goal is reachable exactly when it is reachable relaxed.

Neither needs the gold answer, so an agent could run both at run time. How
many wrong answers they catch is the question scripts/verify_run.py answers.
"""

from __future__ import annotations

from collections import Counter, defaultdict

from .pddl import Atom, Domain, Problem, iter_atoms

# The rules below read these predicates. A domain that shares a name but not the
# predicates (the classic blocksworld has ontable/handempty) gets no opinion.
_PREDICATES = {
    "blocksworld": {"on", "on-table", "clear", "holding", "arm-empty"},
    "gripper": {"room", "ball", "gripper", "at-robby", "at", "free", "carry"},
    "floor-tile": {"robot-at", "robot-has", "painted", "up", "right"},
}


def _count(atoms: set[Atom], name: str, position: int) -> Counter:
    return Counter(atom[position] for atom in atoms if atom[0] == name and len(atom) > position)


def _cycle(edges: dict[str, str]) -> list[str] | None:
    for start in edges:
        seen, node = [], start
        while node in edges:
            if node in seen:
                return seen[seen.index(node):]
            seen.append(node)
            node = edges[node]
    return None


def _blocksworld(objects: list[str], atoms: set[Atom], whole: bool) -> list[str]:
    issues = []
    on = [(a[1], a[2]) for a in atoms if a[0] == "on" and len(a) == 3]
    held = [a[1] for a in atoms if a[0] == "holding" and len(a) == 2]
    for block in objects:
        places = ([f"(on-table {block})"] if ("on-table", block) in atoms else []) \
            + [f"(on {block} {under})" for top, under in on if top == block] \
            + ([f"(holding {block})"] if block in held else [])
        if len(places) > 1:
            issues.append(f"[+] {block} is in two places at once: {' '.join(places)}")
        elif whole and not places:
            issues.append(f"[+] {block} is nowhere: not on the table, on a block, or held")
    for under, n in Counter(under for _, under in on).items():
        if n > 1:
            issues.append(f"two blocks are on {under}")
    for top, n in Counter(top for top, _ in on).items():
        if n > 1:
            issues.append(f"{top} is on two blocks")
    loop = _cycle(dict(on))
    if loop:
        issues.append(f"blocks stacked in a loop: {' -> '.join(loop)}")
    if len(held) > 1:
        issues.append(f"the arm holds {len(held)} blocks")
    if held and ("arm-empty",) in atoms:
        issues.append(f"[+] (arm-empty) and (holding {held[0]}) together")
    if whole and not held and ("arm-empty",) not in atoms:
        issues.append("[+] the arm is neither empty nor holding a block")
    covered = {under for _, under in on} | set(held)
    for block in objects:
        if ("clear", block) in atoms and block in covered:
            issues.append(f"[+] (clear {block}) but something is on it or it is held")
        elif whole and ("clear", block) not in atoms and block not in covered:
            issues.append(f"[+] nothing is on {block}, but (clear {block}) is missing")
    return issues


def _gripper(objects: list[str], atoms: set[Atom], whole: bool) -> list[str]:
    issues = []
    kinds = defaultdict(list)
    for atom in atoms:
        if atom[0] in ("room", "ball", "gripper") and len(atom) == 2:
            kinds[atom[1]].append(atom[0])
    for thing in objects:
        if len(kinds[thing]) > 1:
            issues.append(f"{thing} is typed twice: {', '.join(sorted(kinds[thing]))}")
        elif whole and not kinds[thing]:
            issues.append(f"[+] {thing} has no type (room, ball or gripper)")
    robby = [a[1] for a in atoms if a[0] == "at-robby" and len(a) == 2]
    if len(robby) > 1 or (whole and not robby):
        issues.append(f"[+] the robot is in {len(robby)} rooms")
    at = [(a[1], a[2]) for a in atoms if a[0] == "at" and len(a) == 3]
    carry = [(a[1], a[2]) for a in atoms if a[0] == "carry" and len(a) == 3]  # (carry ?ball ?gripper)
    balls = [t for t in objects if "ball" in kinds[t]]
    for ball in balls:
        places = [f"(at {ball} {room})" for b, room in at if b == ball] \
            + [f"(carry {ball} {g})" for b, g in carry if b == ball]
        if len(places) > 1:
            issues.append(f"{ball} has two locations: {' '.join(places)}")
        elif whole and not places:
            issues.append(f"[+] {ball} is nowhere")
    for gripper, n in Counter(g for _, g in carry).items():
        if n > 1:
            issues.append(f"{gripper} holds {n} balls")
        if ("free", gripper) in atoms:
            issues.append(f"[+] {gripper} is free and carries a ball")
    for gripper in (t for t in objects if "gripper" in kinds[t]):
        if whole and ("free", gripper) not in atoms and gripper not in {g for _, g in carry}:
            issues.append(f"[+] {gripper} is neither free nor carrying")
    return issues


def _floor_tile(objects: list[str], atoms: set[Atom], whole: bool, typed: dict[str, str]) -> list[str]:
    issues = []
    robots = [o for o in objects if typed.get(o) == "robot"]
    for name, what, listed in (("robot-at", "tile", False), ("robot-has", "color", True)):
        counts = _count(atoms, name, 1)
        for robot in robots:
            if counts[robot] > 1:
                issues.append(f"{'' if listed else '[+] '}{robot} has {counts[robot]} {what}s ({name})")
            elif whole and counts[robot] == 0:
                issues.append(f"[+] {robot} has no {what} ({name})")
    for tile, n in _count(atoms, "painted", 1).items():
        if n > 1:
            issues.append(f"[+] {tile} is painted {n} colors")
    for relation in ("up", "right"):
        pairs = {(a[1], a[2]) for a in atoms if a[0] == relation and len(a) == 3}
        for x, y in pairs:
            if x == y:
                issues.append(f"[+] ({relation} {x} {x}): a tile next to itself")
            elif (y, x) in pairs and x < y:
                issues.append(f"[+] ({relation} {x} {y}) and ({relation} {y} {x}) together")
        for position, side in ((1, "first"), (2, "second")):
            for tile, n in Counter(p[position - 1] for p in pairs).items():
                if n > 1:
                    issues.append(f"[+] {tile} is the {side} argument of {n} ({relation} ...) facts")
    return issues


def invariant_violations(domain: Domain | str, problem: Problem) -> list[str]:
    """What is impossible about the initial state, then about the goal. [] if nothing is.

    Pass the Domain when you have it: the rules are then used only if its
    predicates are the ones they are written for.
    """
    domain_name = domain if isinstance(domain, str) else domain.name
    if not isinstance(domain, str) and not _PREDICATES.get(domain_name, set()) <= set(domain.predicates):
        return []
    objects = [name for name, _ in problem.objects]
    typed = {name: types[0] for name, types in problem.objects}
    goal = set(iter_atoms(problem.goal))  # negated goal atoms rarely occur here; read as asserted
    rule = {"blocksworld": _blocksworld, "gripper": _gripper,
            "floor-tile": lambda o, a, w: _floor_tile(o, a, w, typed)}.get(domain_name)
    if rule is None:
        return []
    return ([f"init: {m}" for m in rule(objects, set(problem.init), True)]
            + [f"goal: {m}" for m in rule(objects, goal, False)])


def solvable(domain_name: str, domain_text: str, problem_text: str) -> tuple[bool | None, str]:
    """(solvable?, why not). None when the problem cannot be read or no method applies."""
    from .pddl import parse_domain, parse_problem
    from .simulate import parse_actions, relaxed_reachable, run_plan

    problem = parse_problem(problem_text)
    actions = parse_actions(domain_text)
    if domain_name == "floor-tile":
        ok = relaxed_reachable(parse_domain(domain_text), actions, problem)
        return ok, "" if ok else "the goal is unreachable even if nothing is ever undone"

    from planetarium import builder, oracle

    try:
        graph = builder.build(problem_text)
    except Exception as error:  # noqa: BLE001 - its parser's own complaint
        return None, f"planetarium cannot read it: {type(error).__name__}"
    try:
        steps = oracle.plan(graph)
    except NotImplementedError:
        return None, "no oracle for this domain"
    except Exception as error:  # noqa: BLE001 - the benchmark counts this as unsolvable
        return False, f"the oracle found no plan: {type(error).__name__}: {error}"[:200]
    plan = [(str(step.name), *(str(p) for p in step.parameters)) for step in steps]
    return run_plan(actions, problem, plan)
