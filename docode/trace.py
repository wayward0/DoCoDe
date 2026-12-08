"""Run a plan step by step and record why every step was allowed: the auditable
proof of the course topic's third point.

docode.simulate.run_plan answers "does the plan work?". This module answers
"why does it work", in a form a person can check by hand: for every step, each
precondition literal together with where it comes from - the initial state, or
the earlier step whose effect made it true (or false). The goal is justified the
same way at the end. A failing step records exactly which literals did not hold
and stops there, as execution would.

Everything is derived symbolically from the domain's actions, never written by
a model, so the trace is exactly as trustworthy as the domain file.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .narrate import pddl, say_action, say_fact
from .pddl import Atom, Formula
from .simulate import ActionSchema, _bind, _bind_atom, holds

INIT = 0  # "step 0" is the initial state


@dataclass
class Literal:
    atom: Atom
    positive: bool  # the formula wants the atom true (or, if False, false)
    holds: bool
    source: int | None  # the step that last made it so (INIT = initial state); None if it does not hold


@dataclass
class Step:
    index: int
    action: tuple[str, ...]
    preconditions: list[Literal]
    ok: bool
    added: list[Atom] = field(default_factory=list)  # facts that became true
    deleted: list[Atom] = field(default_factory=list)  # facts that stopped being true
    error: str = ""  # an unknown action or a wrong argument count


@dataclass
class Trace:
    steps: list[Step]
    goal: list[Literal]
    reached_goal: bool
    failed_at: int | None  # index of the step that could not run

    @property
    def ok(self) -> bool:
        return self.failed_at is None and self.reached_goal


def _literals(formula: Formula | None, positive: bool = True) -> list[tuple[Atom, bool]]:
    if formula is None:
        return []
    if formula[0] == "atom":
        return [(formula[1], positive)]
    if formula[0] == "not":
        return _literals(formula[1], not positive)
    found: list[tuple[Atom, bool]] = []
    for child in formula[1:]:
        found += _literals(child, positive)
    return found


def _check(formula, state, made_true, made_false) -> list[Literal]:
    checked = []
    for atom, positive in _literals(formula):
        ok = (atom in state) == positive
        source = (made_true.get(atom, INIT) if positive else made_false.get(atom, INIT)) if ok else None
        checked.append(Literal(atom, positive, ok, source))
    return checked


def trace_plan(actions: dict[str, ActionSchema], init: list[Atom], goal: Formula,
               plan: list[tuple[str, ...]]) -> Trace:
    state = set(init)
    made_true: dict[Atom, int] = {}  # atom -> last step that added it
    made_false: dict[Atom, int] = {}  # atom -> last step that deleted it
    steps = []
    for index, (name, *args) in enumerate(plan, 1):
        schema = actions.get(name)
        if schema is None or len(args) != len(schema.params):
            error = (f"the domain has no action '{name}'" if schema is None else
                     f"'{name}' takes {len(schema.params)} argument(s), got {len(args)}")
            steps.append(Step(index, (name, *args), [], False, error=error))
            return Trace(steps, [], False, index)
        binding = dict(zip(schema.params, args))
        precondition = _bind(schema.precondition, binding)
        checked = _check(precondition, state, made_true, made_false)
        if not holds(precondition, state):
            steps.append(Step(index, (name, *args), checked, False))
            return Trace(steps, [], False, index)
        deletes = {_bind_atom(a, binding) for a in schema.delete}
        adds = {_bind_atom(a, binding) for a in schema.add}
        after = (state - deletes) | adds  # STRIPS: delete first, then add
        step = Step(index, (name, *args), checked, True,
                    added=sorted(after - state), deleted=sorted(state - after))
        for atom in step.added:
            made_true[atom] = index
        for atom in step.deleted:
            made_false[atom] = index
        state = after
        steps.append(step)
    goal_checked = _check(goal, state, made_true, made_false)
    return Trace(steps, goal_checked, holds(goal, state), None)


def _source(literal: Literal, start: str = "初始状态") -> str:
    if not literal.holds:
        return "**不成立**"
    if literal.source == INIT:
        return start if literal.positive else f"{start}中即不成立"
    return f"第 {literal.source} 步的效果"


def render(trace: Trace, domain: str, title: str = "执行轨迹", start: str = "初始状态") -> list[str]:
    """Markdown: one block per step, then the goal check. `start` names the state step 1 began in."""
    lines = [f"#### {title}", ""]
    for step in trace.steps:
        mark = "✓" if step.ok else "✗"
        lines.append(f"**{mark} 第 {step.index} 步** `{pddl(step.action)}` — {say_action(domain, step.action)}")
        if step.error:
            lines += ["", f"- 无法执行：{step.error}", ""]
            continue
        lines.append("")
        for literal in step.preconditions:
            lines.append(f"- 前置条件 `{pddl(literal.atom) if literal.positive else '(not ' + pddl(literal.atom) + ')'}`"
                         f"（{say_fact(domain, literal.atom, literal.positive)}）：{_source(literal, start)}")
        if step.ok:
            changes = [f"+`{pddl(a)}`" for a in step.added] + [f"−`{pddl(a)}`" for a in step.deleted]
            lines.append(f"- 效果：{'，'.join(changes) if changes else '（状态不变）'}")
        else:
            lines.append("- **前置条件不满足，执行在此中止**")
        lines.append("")
    if trace.failed_at is None:
        mark = "✓ 目标达成" if trace.reached_goal else "✗ 计划执行完毕，但目标未达成"
        lines += [f"**{mark}**", ""]
        for literal in trace.goal:
            lines.append(f"- 目标 `{pddl(literal.atom) if literal.positive else '(not ' + pddl(literal.atom) + ')'}`"
                         f"（{say_fact(domain, literal.atom, literal.positive)}）：{_source(literal, start)}")
        lines.append("")
    return lines


def to_json(trace: Trace) -> dict:
    def literal(item: Literal) -> dict:
        return {"atom": list(item.atom), "positive": item.positive, "holds": item.holds, "source": item.source}
    return {
        "ok": trace.ok, "reached_goal": trace.reached_goal, "failed_at": trace.failed_at,
        "steps": [{"index": s.index, "action": list(s.action), "ok": s.ok, "error": s.error,
                   "preconditions": [literal(p) for p in s.preconditions],
                   "added": [list(a) for a in s.added], "deleted": [list(a) for a in s.deleted]}
                  for s in trace.steps],
        "goal": [literal(g) for g in trace.goal],
    }
