"""The pieces of the plan - execute - replan loop that do not talk to a model.

Shared by scripts/run_loop.py (the 2026-11 loop experiments) and
scripts/run_agent.py (the end-to-end agent): staging a surprise in the true
world, the one local look at it that a failed step allows, and the report the
executor hands back to the model.
"""

from __future__ import annotations

from .pddl import Atom, Problem
from .simulate import run_plan
from .verify import invariant_violations

DIAGNOSE = (
    "Your plan failed against reality, so something about the starting situation is not "
    "what you assumed. This is what happened:\n\n{report}\n\n"
    "The task description was:\n{description}\n\n"
    "The problem file you wrote:\n{problem}\n\n"
    "Rewrite the problem file so that :init describes the actual situation as you now "
    "understand it. Keep the objects and the goal as they are, and keep the layout of the "
    "previous answer. Reply with the problem file only."
)



def hide_a_fact(problem: Problem, actions, plan: list[tuple[str, ...]], domain: str = "blocksworld"):
    """A true state that contradicts the plan's assumption, in one relocation.

    Deterministic: the first candidate in sorted order that is physical, makes
    the plan fail somewhere, and (checked by the caller) stays solvable.
    Returns (true atoms, what was hidden) or None.
    """
    if domain == "gripper":
        return hide_a_ball(problem, actions, plan)
    belief = list(problem.init)
    blocks = sorted(name for name, _ in problem.objects)
    held = {a[1] for a in belief if a[0] == "holding"}
    place_of = {}
    for atom in belief:
        if atom[0] == "on" and len(atom) == 3:
            place_of[atom[1]] = ("on", atom[2])
        elif atom[0] == "on-table":
            place_of[atom[1]] = ("on-table",)
    for moved in blocks:
        if moved in held or moved not in place_of:
            continue
        for new in [("on-table",)] + [("on", b) for b in blocks if b != moved]:
            if new == place_of[moved]:
                continue
            truth = [a for a in belief if not (a[0] in ("on", "on-table") and moved in a[1:])
                     and a[0] != "clear"]
            truth.append(("on-table", moved) if new[0] == "on-table" else ("on", moved, new[1]))
            covered = {a[2] for a in truth if a[0] == "on"} | {a[1] for a in truth if a[0] == "holding"}
            truth += [("clear", b) for b in blocks if b not in covered]
            # one relocation cannot put a block on itself or hold two things: those the
            # loop leaves to the verifiers, it is testing the execution-feedback path
            true_problem = Problem(problem.name, problem.domain_name, problem.objects,
                                   truth, problem.goal)
            ok, why = run_plan(actions, true_problem, plan)
            if ok or "precondition" not in why:
                continue  # the surprise must actually trip the plan mid-execution
            if invariant_violations(domain, true_problem):
                continue  # relocated onto something held, or a loop the belief implies
            return truth, (f"{moved} is not {describe(place_of[moved])} but {describe(new)}")
    return None


def hide_a_ball(problem: Problem, actions, plan: list[tuple[str, ...]]):
    """The gripper variant: a ball secretly in another room, in a gripper the belief
    says is free, or on the floor where the belief says it is carried. Objects come
    untyped in these problems, so rooms and grippers are read from the facts."""
    belief = list(problem.init)
    rooms = sorted(a[1] for a in belief if a[0] == "room")
    grippers = sorted(a[1] for a in belief if a[0] == "gripper")
    at_room = {a[1]: a[2] for a in belief if a[0] == "at" and len(a) == 3}
    carried = {a[1]: a[2] for a in belief if a[0] == "carry" and len(a) == 3}
    for moved in sorted(set(at_room) | set(carried)):
        candidates = ([("at", r) for r in rooms if r != at_room[moved]] if moved in at_room
                      else [("at", r) for r in rooms])
        free = [g for g in grippers if ("free", g) in belief]
        candidates += [("carry", g) for g in free]
        for kind, other in candidates:
            truth = [a for a in belief if not (a[0] == "at" and a[1] == moved)]
            truth = [a for a in truth if not (a[0] == "carry" and a[1] == moved)]
            if kind == "at":
                if moved in carried:  # back on the floor: the gripper is free again
                    truth.append(("free", carried[moved]))
                truth.append(("at", moved, other))
            else:  # into a gripper: that gripper is no longer free
                truth = [a for a in truth if not (a[0] == "free" and a[1] == other)]
                truth.append(("carry", moved, other))
            true_problem = Problem(problem.name, problem.domain_name, problem.objects,
                                   truth, problem.goal)
            ok, why = run_plan(actions, true_problem, plan)
            if ok or "precondition" not in why:
                continue
            if invariant_violations("gripper", true_problem):
                continue
            if kind == "at":
                note = (f"{moved} is not in {at_room[moved]} but in {other}" if moved in at_room
                        else f"{moved} is not carried by {carried[moved]} but in {other}")
            else:
                note = f"{moved} is not in {at_room[moved]} but already carried by {other}"
            return truth, note
    return None


def describe(place: tuple) -> str:
    return "on the table" if place[0] == "on-table" else f"on {place[1]}"


def sense(truth: set[Atom], belief: set[Atom], plan: list[tuple[str, ...]], step: int) -> list[str]:
    """True facts about the objects of the failed action that the belief lacked.

    The only channel the true state leaks through: one local look at what the
    failed action was touching, never the whole truth.
    """
    touched = {t for a in (plan[step - 1],) for t in a[1:]}
    return [f"({' '.join(a)})" for a in sorted(truth - belief) if touched & set(a[1:])][:4]


def execution_report(step: int, why: str, plan: list[tuple[str, ...]], revealed: list[str]) -> str:
    """What the executor tells the model: the prefix that ran, and why step k failed.

    The failure names the atoms that turned out false; `revealed` is what a look
    at the objects the failed action touches actually shows - the only place the
    true state leaks into the loop, one local perception at a time.
    """
    done = "\n".join(f"  {i}: ({' '.join(args)}) - done" for i, args in enumerate(plan[:step - 1], 1))
    lines = [f"Your plan had {len(plan)} steps. The steps before the failure:",
             done or "  (none ran)",
             f"Step {step} cannot be executed: {why.replace(f'step {step}: ', '')}"]
    if revealed:
        lines.append("Looking at the situation, what is actually true:")
        lines += [f"  - {fact}" for fact in revealed]
    return "\n".join(lines)
