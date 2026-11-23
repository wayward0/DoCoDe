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

import re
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


_ORDINALS = {w: i for i, w in enumerate(
    "first second third fourth fifth sixth seventh eighth ninth tenth".split())}


def _natural(name: str) -> tuple:
    """robot2 before robot10: "the second robot" is the one numbered second."""
    return tuple(int(part) if part.isdigit() else part for part in re.split(r"(\d+)", name))


def _grid(tiles: list[str], atoms: set[Atom]) -> tuple[dict[str, tuple[int, int]] | None, list[str]]:
    """Place every tile at (row, column) from the up / right facts; row 0 is the top.

    (up y x): y is directly above x. (right y x): y is directly right of x. Those
    are the meanings the domain's move and paint actions give them.
    """
    steps = defaultdict(list)  # tile -> [(neighbour, d_row, d_col)]
    for atom in atoms:
        if atom[0] in ("up", "right") and len(atom) == 3:
            y, x = atom[1], atom[2]
            d = (-1, 0) if atom[0] == "up" else (0, 1)  # where y is, seen from x
            steps[x].append((y, *d))
            steps[y].append((x, -d[0], -d[1]))
    place: dict[str, tuple[int, int]] = {}
    for start in tiles:
        if start in place:
            continue
        if place:
            return None, [f"the tiles are not one connected grid: {start} is cut off from {next(iter(place))}"]
        place[start], queue = (0, 0), [start]
        while queue:
            tile = queue.pop()
            for other, dr, dc in steps[tile]:
                where = (place[tile][0] + dr, place[tile][1] + dc)
                if other not in place:
                    place[other] = where
                    queue.append(other)
                elif place[other] != where:
                    return None, [f"the up / right facts put {other} in two places"]
    top, left = min(r for r, _ in place.values()), min(c for _, c in place.values())
    return {t: (r - top, c - left) for t, (r, c) in place.items()}, []


def _floor_tile_description(problem: Problem, text: str) -> list[str]:
    start = text.split("Your goal")[0]
    typed = defaultdict(list)
    for name, types in problem.objects:
        typed[types[0]].append(name)
    robots, colors, tiles = (sorted(typed[k], key=_natural) for k in ("robot", "color", "tile"))
    init = set(problem.init)
    issues = []

    counts = re.search(r"You have (\d+) robots?, (\d+) colors?, and (\d+) unpainted tiles", start)
    if counts:
        for said, have, what in zip(map(int, counts.groups()), (robots, colors, tiles), ("robots", "colors", "tiles")):
            if said != len(have):
                issues.append(f"the description has {said} {what}, the problem declares {len(have)}")
        painted = sorted(a[1] for a in init if a[0] == "painted")
        if painted:
            issues.append(f"the tiles start unpainted, but the problem paints {', '.join(painted)}")
    if "All colors are available" in start:
        missing = [c for c in colors if ("available-color", c) not in init]
        if missing:
            issues.append(f"all colors are available, but (available-color ...) is missing for {', '.join(missing)}")

    place = None
    shape = re.search(r"arranged in a grid with (\d+) rows? and (\d+) columns?", start)
    if shape:
        rows, cols = map(int, shape.groups())
        place, problems = _grid(tiles, init)
        issues += problems
        if place is not None:
            height = 1 + max((r for r, _ in place.values()), default=-1)
            width = 1 + max((c for _, c in place.values()), default=-1)
            cells = defaultdict(list)
            for tile, cell in place.items():
                cells[cell].append(tile)
            stacked = [ts for ts in cells.values() if len(ts) > 1]
            if (height, width) != (rows, cols):
                issues.append(f"the description has a {rows} x {cols} grid, the up / right facts make {height} x {width}")
                place = None
            elif stacked:
                issues.append(f"{' and '.join(stacked[0])} are placed on the same square")
                place = None
            else:
                at = {cell: tile for tile, cell in place.items()}
                for (r, c), tile in sorted(at.items()):
                    for (r2, c2), name, fact in (((r, c + 1), "right", lambda o: ("right", o, tile)),
                                                 ((r + 1, c), "up", lambda o: ("up", tile, o))):
                        other = at.get((r2, c2))
                        if other is None and r2 < rows and c2 < cols:
                            issues.append(f"the {rows} x {cols} grid has no tile at row {r2 + 1}, column {c2 + 1}")
                        elif other is not None and fact(other) not in init:
                            issues.append(f"neighbouring tiles without ({' '.join(fact(other))})")

    # Robots, read up to renaming. Planetarium matches problems up to a renaming of
    # objects (and, for placeholder tasks, matches :init on its own), so "the first
    # robot" need not be robot1, nor "the first color" color1: a row written mirrored
    # with its two colors swapped is the same world. What no renaming changes: which
    # squares hold a robot, and which robots share a color. Only those are checked,
    # so an answer Planetarium accepts can never be flagged here.
    if place is None:
        return issues
    corners = {"top-left": (0, 0), "top-right": (0, cols - 1),
               "bottom-left": (rows - 1, 0), "bottom-right": (rows - 1, cols - 1)}
    said = []  # (square, color label)
    for _, where, colour in re.findall(
            r"The (\w+) robot is at the ([\w-]+ corner|\w+ row and \w+ column), and has the (\w+) color", start):
        if where.endswith("corner"):
            cell = corners.get(where.split()[0])
        else:
            r, c = re.match(r"(\w+) row and (\w+) column", where).groups()
            cell = (_ORDINALS[r], _ORDINALS[c]) if r in _ORDINALS and c in _ORDINALS else None
        if cell is None:
            return issues  # a phrase this reader does not know: no opinion on robots
        said.append((cell, colour))
    if not said or len(said) != len(robots):
        return issues  # the count check above already speaks
    at = {a[1]: a[2] for a in init if a[0] == "robot-at" and len(a) == 3}
    has = {a[1]: a[2] for a in init if a[0] == "robot-has" and len(a) == 3}
    if any(_count(init, name, 1)[r] != 1 for r in robots for name in ("robot-at", "robot-has")) \
            or any(at[r] not in place for r in robots):
        return issues  # the invariants already speak
    found = [(place[at[r]], has[r]) for r in robots]
    square = lambda cell: f"row {cell[0] + 1} column {cell[1] + 1}"
    if sorted(c for c, _ in said) != sorted(c for c, _ in found):
        issues.append(f"the description puts robots at {', '.join(square(c) for c, _ in sorted(said))}; "
                      f"the problem's grid puts them at {', '.join(square(c) for c, _ in sorted(found))}")
    elif len({c for c, _ in said}) == len(said):  # one robot per square: pair them by square
        label = dict(said)
        pairs = {(label[cell], colour) for cell, colour in found}
        if len({a for a, _ in pairs}) != len(pairs) or len({b for _, b in pairs}) != len(pairs):
            issues.append("robots the description gives the same color have different colors in the problem, "
                          "or the other way round")
    return issues


def description_mismatches(domain: Domain | str, problem: Problem, description: str) -> list[str]:
    """Where the problem contradicts what the task description states outright. [] if nowhere.

    A third gold-free check, beside invariants and solvability: it reads the
    input, which an agent has at run time, never the answer. Written against
    the sentences of Planetarium's floor-tile template (counts, "a grid with R
    rows and C columns", each robot's corner or row and column, its color), so
    it measures how much an input-consistency check could catch, not a parser
    for free text. For the grid it needs no tile numbering convention: tiles
    are placed by the up / right facts, then compared with the stated shape
    and robot positions. Other domains get no opinion yet.
    """
    domain_name = domain if isinstance(domain, str) else domain.name
    if not isinstance(domain, str) and not _PREDICATES.get(domain_name, set()) <= set(domain.predicates):
        return []
    if domain_name == "floor-tile":
        return _floor_tile_description(problem, description)
    return []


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
