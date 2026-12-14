"""The end-to-end neuro-symbolic agent, with an auditable trace for every task.

    # live, against an OpenAI-compatible gateway
    python3 scripts/run_agent.py --base-url-var IAH_BASE_URL --key-var IAH_API_KEY \
        --domain blocksworld --cell explicit --limit 5 [--gate native]
    # offline: replay the model's answers recorded by an earlier run_loop.py run
    python3 scripts/run_agent.py --replay experiments/runs/Qwen3.8-27B-FP8-k4-loop --limit 5
    # a description of your own (no gold answer: the world is the agent's belief plus a surprise)
    python3 scripts/run_agent.py ... --domain blocksworld --text "You have 3 blocks. ..."

One task, from words to a checked execution:
  1. translate - the model writes the problem file (L0, or under a grammar with --grammar);
  2. verify    - gold-free symbolic checks: conformance to the domain, state
                 invariants, solvability, and for floor-tile the description check;
                 with --gate, a flagged answer is reconsidered (think first, then
                 answer under the domain grammar), as in scripts/run_gated.py;
  3. plan      - Fast Downward, A* with LM-cut: an optimal (shortest) plan, or a
                 proof that the belief admits none;
  4. execute   - in the true world, step by step, with every precondition justified
                 (docode.trace). For a Planetarium task the true world is the GOLD
                 initial state, and success means reaching the GOLD goal, so a wrong
                 translation fails here just as it would for a real user; for
                 blocksworld and gripper one fact of it is secretly changed
                 (docode.replan.hide_a_fact, chosen from the gold problem alone, so
                 every configuration faces the same world);
  5. replan    - a failed step is reported to the model (the false precondition
                 atoms and one local look at the scene), which rewrites :init under
                 the domain grammar; back to 2, up to --rounds times.
     A plan that runs to its end without reaching the goal is not sent back: the
     goal itself was misread, and the executor has nothing to say about it that
     would not give the answer away.

Writes experiments/agent/<name>/: one task-<id>.md per task (the audit trail a
person reads), episodes.jsonl (the same, machine-readable) and summary.md.
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(1, str(ROOT / "vendor"))

from docode.align import align, rename_atom, renamed  # noqa: E402
from docode.conformance import check_problem_text  # noqa: E402
from docode.data import garbled, load_subset  # noqa: E402
from docode.extract import extract_pddl  # noqa: E402
from docode.gateway import FINGERPRINTS, GatewayError, complete, credentials  # noqa: E402
from docode.grammar import domain_problem_grammar, generic_problem_grammar  # noqa: E402
from docode.narrate import pddl, say_action  # noqa: E402
from docode.pddl import Problem, parse_domain, parse_problem  # noqa: E402
from docode.prompt import ANALYSE, RECALL, build_messages  # noqa: E402
from docode.replan import execution_report, hide_a_fact, sense  # noqa: E402
from docode.serialize import problem_text as serialize_problem  # noqa: E402
from docode.simulate import parse_actions  # noqa: E402
from docode.solver import OPTIMAL_SEARCH, find_planner, optimal_plan  # noqa: E402
from docode.trace import Trace, render, to_json, trace_plan  # noqa: E402
from docode.verify import description_mismatches, invariant_violations  # noqa: E402

THINK_BUDGET = 8192
SURPRISE_DOMAINS = ("blocksworld", "gripper")
_print_lock = threading.Lock()


# --------------------------------------------------------------------------- models

class ReplayMissing(RuntimeError):
    pass


class GatewayModel:
    """The live model. Same request bodies as run_loop.py / run_gated.py."""

    def __init__(self, base_url: str, key: str, model: str):
        self.base_url, self.key, self.name = base_url, key, model
        self.label = model

    def _ask(self, messages, grammar=None, thinking=False, max_tokens=1024):
        body = {"model": self.name, "messages": messages, "temperature": 0, "max_tokens": max_tokens}
        if not thinking:
            body["chat_template_kwargs"] = {"enable_thinking": False}
        if grammar is not None:
            body["structured_outputs"] = {"grammar": grammar}
        return complete(self.base_url, self.key, body)

    def translate(self, task_id, messages, grammar):
        text, tokens, _, _ = self._ask(messages, grammar)
        return text, tokens

    def reconsider(self, task_id, messages, grammar, mode):
        if mode == "prompted":
            analysis, spent, _, _ = self._ask(messages + [{"role": "user", "content": ANALYSE}])
            follow = messages + [{"role": "assistant", "content": analysis},
                                 {"role": "user", "content": RECALL.format(analysis=analysis.strip())}]
        else:
            _, spent, _, analysis = self._ask(messages, thinking=True, max_tokens=THINK_BUDGET)
            follow = messages + ([{"role": "user", "content": RECALL.format(analysis=analysis.strip())}]
                                 if analysis.strip() else [])
        text, tokens, _, _ = self._ask(follow, grammar)
        return text, spent + tokens, analysis

    def revise(self, task_id, round_no, messages, grammar, kind="execution"):
        text, tokens, _, _ = self._ask(messages, grammar)
        return text, tokens


class ReplayModel:
    """Answers recorded by run_loop.py, for running the agent without a gateway.

    The first answer of a task is its recorded L0 problem; the k-th revision is the
    revision recorded after round k-1. Those were written against the world
    run_loop.py staged, so a replayed revision may not fit the world staged here;
    the trace then simply shows it failing. There is nothing recorded to reconsider
    with, so --gate is unavailable in replay.
    """

    def __init__(self, run_dir: Path):
        self.label = f"replay:{run_dir.name}"
        self.records = {}
        for line in (run_dir / "loop.jsonl").read_text().splitlines():
            record = json.loads(line)
            self.records[record["task_id"]] = record

    def translate(self, task_id, messages, grammar):
        rounds = self.records.get(task_id, {}).get("rounds") or []
        if not rounds:
            raise ReplayMissing(f"no recorded answer for task {task_id}")
        return rounds[0]["problem"], 0

    def reconsider(self, task_id, messages, grammar, mode):
        raise ReplayMissing("nothing recorded to reconsider with")

    def revise(self, task_id, round_no, messages, grammar, kind="execution"):
        if kind != "execution":  # run_loop.py never sent verifier feedback
            raise ReplayMissing("nothing recorded for verifier feedback")
        rounds = self.records.get(task_id, {}).get("rounds") or []
        if round_no - 1 < len(rounds) and rounds[round_no - 1].get("revised"):
            return rounds[round_no - 1]["revised"], 0
        raise ReplayMissing(f"no recorded revision {round_no} for task {task_id}")


# --------------------------------------------------------------------------- stages

def verify(domain, domain_name: str, problem_text: str | None, description: str,
           initial: bool = True) -> tuple[Problem | None, list[dict]]:
    """Gold-free checks. Returns (parsed problem or None, [{check, ok, detail}]).

    The description states the INITIAL situation, so it is checked only against a
    problem that claims to describe it (initial=True); a revision describes the
    situation part-way through execution, where robots have moved on.
    """
    checks = []
    if not problem_text or not problem_text.strip():
        return None, [{"check": "可读性", "ok": False, "detail": "回复里没有 problem 文件"}]
    issues = check_problem_text(domain, problem_text)
    checks.append({"check": "domain 符合性", "ok": not issues,
                   "detail": "; ".join(f"{i.kind.value} @ {i.where}: {i.message}" for i in issues[:4])})
    try:
        problem = parse_problem(problem_text)
    except Exception as error:  # noqa: BLE001 - unreadable is itself the finding
        checks.append({"check": "可读性", "ok": False, "detail": f"{type(error).__name__}: {error}"[:200]})
        return None, checks
    violations = invariant_violations(domain, problem)
    checks.append({"check": "状态不变量", "ok": not violations, "detail": "; ".join(violations[:4])})
    if domain_name == "floor-tile" and initial:
        mismatches = description_mismatches(domain, problem, description)
        checks.append({"check": "描述核对", "ok": not mismatches, "detail": "; ".join(mismatches[:4])})
    return problem, checks


DIAGNOSE_NOW = (
    "Your plan failed against reality, so something about the situation is not what you "
    "assumed. This is what happened:\n\n{report}\n\n"
    "The steps before the failure have been carried out and cannot be undone. Applying their "
    "effects to what you believed gives the problem file below: it is what you would expect "
    "the situation to be right now.\n\n{problem}\n\n"
    "The task description was:\n{description}\n\n"
    "Rewrite this problem file so that :init describes the actual situation right now, as you "
    "now understand it. Keep the objects and the goal as they are, and keep the layout of the "
    "previous answer. Reply with the problem file only."
)


def progress(actions, state, steps) -> list:
    """The state after steps that are known to be applicable (STRIPS: delete, then add)."""
    from docode.simulate import _bind_atom
    now = set(state)
    for name, *args in steps:
        schema = actions[name]
        binding = dict(zip(schema.params, args))
        now = (now - {_bind_atom(a, binding) for a in schema.delete}) | {_bind_atom(a, binding) for a in schema.add}
    return sorted(now)


VERIFY_FEEDBACK = (
    "Your rewritten problem file cannot be planned on. Symbolic checks of it found:\n\n{report}\n\n"
    "Fix the problem file so that :init describes a situation that can actually exist and still "
    "agrees with what you have learned. Keep the objects and the goal as they are, and keep the "
    "layout of the previous answer. Reply with the problem file only."
)


def verifier_report(checks: list[dict], planned) -> str:
    lines = [f"- {c['check']}: {c['detail'] or 'failed'}" for c in checks if not c["ok"]]
    if planned is not None and planned.status == "unsolvable":
        lines.append("- planner: it proved that no plan reaches the goal from this :init")
    elif planned is not None and planned.status == "unknown":
        lines.append("- planner: it could not find a plan within its time limit")
    return "\n".join(lines) or "- the file could not be read"


def _goal_literals(formula, positive=True):
    """(atom, wanted truth) for every atom of a goal; or-goals are listed whole (rare here)."""
    if formula[0] == "atom":
        return [(formula[1], positive)]
    if formula[0] == "not":
        return _goal_literals(formula[1], not positive)
    return [lit for child in formula[1:] for lit in _goal_literals(child, positive)]


def why_failed(step, feedback: str = "full") -> str:
    """The executor's message for a failed step, in run_plan's wording (execution_report expects it)."""
    if step.error:
        return f"step {step.index}: {step.error}"
    if feedback == "action":
        return f"step {step.index}: precondition of {pddl(step.action)} does not hold"
    detail = ", ".join(f"({' '.join(lit.atom)}) should be {'true' if lit.positive else 'false'}"
                       for lit in step.preconditions if not lit.holds)
    return f"step {step.index}: precondition of {pddl(step.action)} does not hold ({detail})"


def run_episode(task: dict, args, model, domain_texts, domains, actions_of, examples, grammars) -> dict:
    name = task["domain"]
    domain, actions = domains[name], actions_of[name]
    episode = {"task_id": task.get("id"), "domain": name, "description": task["natural_language"],
               "model": model.label, "rounds": [], "tokens": 0, "outcome": None, "success": False}
    shots = [(e["natural_language"], parse_problem(e["problem_pddl"])) for e in examples[name][:args.shots]]
    messages = build_messages(domain_texts[name], domain, None, None, task["natural_language"], shots)
    translate_grammar = {"none": None, "L1": grammars["L1"], "L2": grammars[name]}[args.grammar]

    # the true world: the gold initial state (plus one hidden change) when there is a gold answer
    gold = parse_problem(task["problem_pddl"]) if task.get("problem_pddl") else None
    truth, true_goal = None, None
    if gold is not None:
        truth, true_goal = list(gold.init), gold.goal
        if not args.no_surprise and name in SURPRISE_DOMAINS:
            gold_plan = optimal_plan(domain_texts[name], task["problem_pddl"], args.planner_seconds)
            hidden = hide_a_fact(gold, actions, gold_plan.plan, name) if gold_plan.plan else None
            if hidden:
                truth, episode["hidden"] = hidden
        episode["world"] = "gold" + ("+hidden" if "hidden" in episode else "")

    feedback = getattr(args, "feedback", "full")
    revise_grammar = grammars[name] if getattr(args, "revise_grammar", "L2") == "L2" else None
    try:
        if getattr(args, "translation", "model") == "gold":
            # isolates the replanning half: every condition starts from the right belief,
            # gets the same (deterministic) first plan and so trips over the same step
            problem_text, used = serialize_problem(gold, domain), 0
        else:
            text, used = model.translate(task.get("id"), messages, translate_grammar)
            problem_text = extract_pddl(text)
        episode["tokens"] += used
        stage = {"round": 0, "kind": "translate", "problem": problem_text, "tokens": used,
                 "grammar": args.grammar if used or getattr(args, "translation", "model") == "model" else "gold"}
        history = messages  # the revision conversation; reset at every execution failure
        now = None  # the true current state, once the world is known
        for round_no in range(1 + args.rounds):
            belief, checks = verify(domain, name, problem_text, task["natural_language"], round_no == 0)
            stage["checks"] = checks
            planned = optimal_plan(domain_texts[name], problem_text, args.planner_seconds) if belief else None
            if planned is not None:
                stage["planner"] = {"status": planned.status, "cost": planned.cost,
                                    "seconds": round(planned.seconds, 2), "search": planned.search}
            flagged = (not all(c["ok"] for c in checks)) or (planned is not None and planned.status == "unsolvable")
            # verifier-gated reasoning: only the first answer, only when a check objects
            if round_no == 0 and flagged and args.gate != "off":
                stage["gate"] = "flagged"
                try:
                    text, used, analysis = model.reconsider(task.get("id"), messages, grammars[name], args.gate)
                except ReplayMissing as error:
                    stage["gate"] = f"flagged, not reconsidered ({error})"
                else:
                    episode["tokens"] += used
                    episode["rounds"].append(stage)
                    problem_text = extract_pddl(text)
                    stage = {"round": 0, "kind": f"reconsider ({args.gate})", "problem": problem_text,
                             "tokens": used, "analysis": analysis[:4000], "grammar": "L2"}
                    belief, checks = verify(domain, name, problem_text, task["natural_language"])
                    stage["checks"] = checks
                    planned = optimal_plan(domain_texts[name], problem_text, args.planner_seconds) if belief else None
                    if planned is not None:
                        stage["planner"] = {"status": planned.status, "cost": planned.cost,
                                            "seconds": round(planned.seconds, 2), "search": planned.search}
            if belief is None or planned is None or planned.plan is None:
                stage["outcome"] = ("unreadable" if belief is None else
                                    f"planner: {planned.status}")
                episode["outcome"] = "翻译无法规划" if round_no == 0 else "改写后无法规划"
                # a revision the checks reject goes back with what they found, while
                # rounds remain; a first translation is the gate's business, not this
                if round_no == 0 or round_no == args.rounds:
                    episode["rounds"].append(stage)
                    break
                report = verifier_report(checks, planned)
                stage["told"] = report
                episode["rounds"].append(stage)
                history = history + [{"role": "user", "content": VERIFY_FEEDBACK.format(
                    report=report, problem=problem_text or "(empty)")}]
                try:
                    text, used = model.revise(task.get("id"), round_no + 1, history, revise_grammar, "verifier")
                except ReplayMissing:
                    stage.pop("told")  # never sent: the recorded run had no such answer
                    break
                episode["tokens"] += used
                history = history + [{"role": "assistant", "content": text}]
                previous, problem_text = problem_text, extract_pddl(text)
                stage = {"round": round_no + 1, "kind": "repair", "problem": problem_text, "tokens": used,
                         "grammar": "L2" if revise_grammar else "none", "previous": previous}
                continue
            plan = planned.plan
            stage["plan"] = [list(s) for s in plan]
            stage["proof"] = to_json(trace_plan(actions, belief.init, belief.goal, plan))
            if truth is None:  # a free-text task: the world is the first belief, plus a surprise
                truth, true_goal = list(belief.init), belief.goal
                if not args.no_surprise and name in SURPRISE_DOMAINS:
                    hidden = hide_a_fact(belief, actions, plan, name)
                    if hidden:
                        truth, episode["hidden"] = hidden
                episode["world"] = "belief" + ("+hidden" if "hidden" in episode else "")
            if now is None:
                # an abstract description leaves the names open: execute in the gold world
                # renamed to the translation's names, if the two worlds are the same up to names
                # (a gold start has the gold names already; aligning it could only swap symmetric objects)
                if gold is not None and task.get("init_is_abstract") \
                        and getattr(args, "translation", "model") != "gold":
                    mapping = align(gold, belief)
                    episode["aligned"] = mapping is not None
                    if mapping:
                        truth = [rename_atom(a, mapping) for a in truth]
                        true_goal = renamed(gold, mapping).goal
                        if episode.get("hidden"):
                            episode["hidden"] = re.sub(r"[\w-]+", lambda m: mapping.get(m.group(0), m.group(0)),
                                                       episode["hidden"])
                now = list(truth)  # the true state; execution moves it on and never rewinds it
            executed = trace_plan(actions, now, true_goal, plan)
            stage["execution"] = to_json(executed)
            if executed.ok:
                stage["outcome"] = "reached the goal"
                episode["success"] = True
                episode["outcome"] = "一次成功" if round_no == 0 else f"第 {round_no} 轮改写后恢复"
                episode["rounds"].append(stage)
                break
            if executed.failed_at is None:  # every step ran, yet the task is not done
                final = progress(actions, now, plan)
                # the agent may look at the world and check ITS OWN goal - that leaks nothing
                # of the gold answer. If its own goal holds, it set out for the wrong goal.
                own_unmet = [(atom, positive) for atom, positive in _goal_literals(belief.goal)
                             if (atom in final) != positive]
                if not own_unmet:
                    stage["outcome"] = "plan ran to its end, goal not reached"
                    episode["outcome"] = "目标理解错误"
                    episode["rounds"].append(stage)
                    break
                stage["outcome"] = "plan ran to its end, own goal not reached"
                if round_no == args.rounds:
                    episode["outcome"] = f"{args.rounds} 轮改写后仍未恢复" if args.rounds else "执行失败（不改写）"
                    episode["rounds"].append(stage)
                    break
                now = final
                expected = progress(actions, belief.init, plan)
                expected_text = serialize_problem(Problem(belief.name, belief.domain_name, belief.objects,
                                                          expected, belief.goal), domain)
                touched = {term for atom, _ in own_unmet for term in atom[1:]}
                revealed = [pddl(a) for a in sorted(set(final) - set(expected)) if touched & set(a[1:])][:4] \
                    if feedback == "full" else []
                if feedback == "action":
                    lines = [f"Your plan of {len(plan)} steps was carried out to its end, but your goal does not hold."]
                else:
                    lines = [f"Your plan of {len(plan)} steps was carried out to its end, but checking the "
                             "situation, these facts of your goal do not hold:"]
                    lines += [f"  - {pddl(atom) if positive else '(not ' + pddl(atom) + ')'}"
                              for atom, positive in own_unmet]
                if revealed:
                    lines += ["Looking at the situation, what is actually true:"] + [f"  - {fact}" for fact in revealed]
                report = "\n".join(lines)
                stage["told"], stage["revealed"], stage["carried_out"] = report, revealed, len(plan)
                episode["rounds"].append(stage)
                history = messages + [{"role": "user", "content": DIAGNOSE_NOW.format(
                    report=report, problem=expected_text, description=task["natural_language"])}]
                text, used = model.revise(task.get("id"), round_no + 1, history, revise_grammar)
                episode["tokens"] += used
                history = history + [{"role": "assistant", "content": text}]
                previous, problem_text = expected_text, extract_pddl(text)
                stage = {"round": round_no + 1, "kind": "revise", "problem": problem_text, "tokens": used,
                         "grammar": "L2" if revise_grammar else "none", "previous": previous}
                continue
            failed = executed.steps[-1]
            stage["outcome"] = f"step {failed.index} failed"
            if round_no == args.rounds:
                episode["outcome"] = f"{args.rounds} 轮改写后仍未恢复" if args.rounds else "执行失败（不改写）"
                episode["rounds"].append(stage)
                break
            # the steps before the failure happened: the world stays where they left it, and
            # the symbolic side moves the belief along by the same steps, so the model only
            # has to correct what it got wrong, not redo the bookkeeping
            done = plan[:failed.index - 1]
            now = progress(actions, now, done)
            expected = progress(actions, belief.init, done)
            expected_text = serialize_problem(Problem(belief.name, belief.domain_name, belief.objects,
                                                      expected, belief.goal), domain)
            revealed = sense(set(now), set(expected), plan, failed.index) if feedback == "full" else []
            report = execution_report(failed.index, why_failed(failed, feedback), plan, revealed)
            stage["told"], stage["revealed"], stage["carried_out"] = report, revealed, len(done)
            episode["rounds"].append(stage)
            # each execution failure starts a fresh request; a verifier objection to the
            # revision continues that conversation
            history = messages + [{"role": "user", "content": DIAGNOSE_NOW.format(
                report=report, problem=expected_text, description=task["natural_language"])}]
            text, used = model.revise(task.get("id"), round_no + 1, history, revise_grammar)
            episode["tokens"] += used
            history = history + [{"role": "assistant", "content": text}]
            previous, problem_text = expected_text, extract_pddl(text)
            stage = {"round": round_no + 1, "kind": "revise", "problem": problem_text, "tokens": used,
                     "grammar": "L2" if revise_grammar else "none", "previous": previous}
    except ReplayMissing as error:
        episode["outcome"] = "回放无记录"
        episode["error"] = str(error)
    except GatewayError as error:
        episode["outcome"] = "模型调用失败"
        episode["error"] = f"{type(error).__name__}: {error}"
    except Exception as error:  # noqa: BLE001 - one broken task must not stop the rest
        episode["outcome"] = "内部错误"
        episode["error"] = f"{type(error).__name__}: {error}"
    return episode


# --------------------------------------------------------------------------- report

def _trace_from_json(data: dict) -> Trace:
    from docode.trace import Literal, Step
    lit = lambda d: Literal(tuple(d["atom"]), d["positive"], d["holds"], d["source"])  # noqa: E731
    steps = [Step(s["index"], tuple(s["action"]), [lit(p) for p in s["preconditions"]], s["ok"],
                  [tuple(a) for a in s["added"]], [tuple(a) for a in s["deleted"]], s["error"]) for s in data["steps"]]
    return Trace(steps, [lit(g) for g in data["goal"]], data["reached_goal"], data["failed_at"])


def _diff(before: str, after: str) -> list[str]:
    changed = [line for line in difflib.unified_diff(before.splitlines(), after.splitlines(), lineterm="", n=0)
               if line[:1] in "+-" and not line.startswith(("+++", "---"))]
    return changed or ["（与上一版完全相同）"]


def render_episode(episode: dict) -> str:
    name = episode["domain"]
    mark = "✓" if episode["success"] else "✗"
    lines = [f"# 任务 {episode['task_id']}（{name}）", "",
             f"**结果：{mark} {episode['outcome']}**　·　模型：{episode['model']}　·　"
             f"模型 token：{episode['tokens']}　·　真实世界：{episode.get('world', '—')}"
             + {True: "（已按同构重命名为模型的命名）", False: "（与模型的世界不同构，未重命名）"}.get(episode.get("aligned"), ""), ""]
    if episode.get("hidden"):
        lines += [f"> 评测者注（Agent 不知道）：真实世界与描述有一处不同——{episode['hidden']}。", ""]
    if episode.get("error"):
        lines += [f"> 运行中止：{episode['error']}", ""]
    lines += ["## 0. 输入（自然语言）", "", "```text", episode["description"].strip(), "```", ""]
    section = 1
    for stage in episode["rounds"]:
        title = {"translate": "翻译：LLM 生成 problem 文件",
                 "revise": f"诊断与重写（第 {stage['round']} 轮）",
                 "repair": f"按符号验证结果修正（第 {stage['round']} 轮）"}.get(stage["kind"], f"门控：重新推理（{stage['kind']}）")
        lines += [f"## {section}. {title}", ""]
        section += 1
        if stage["kind"] in ("revise", "repair"):
            source = "执行反馈" if stage["kind"] == "revise" else "符号验证器的反馈"
            base = "预期当前状态" if stage["kind"] == "revise" else "上一版"
            lines += [f"模型根据{source}改写 `:init`（解码约束：{stage.get('grammar', 'L2')}）。相对{base}的改动：", "",
                      "```diff", *_diff(stage.get("previous") or "", stage.get("problem") or ""), "```", ""]
        else:
            lines += [f"解码约束：{stage.get('grammar', 'none')}，生成 token：{stage.get('tokens', 0) if not episode['model'].startswith('replay:') else '（回放记录，未计）'}", ""]
            if stage.get("analysis"):
                lines += ["<details><summary>模型的推理（截取）</summary>", "", "```text",
                          stage["analysis"][:2000], "```", "</details>", ""]
            lines += ["```pddl", (stage.get("problem") or "（空）").strip(), "```", ""]
        lines += ["**符号验证**（不看标准答案）", "", "| 检查 | 结果 | 说明 |", "|---|---|---|"]
        for check in stage.get("checks", []):
            lines.append(f"| {check['check']} | {'通过' if check['ok'] else '**未通过**'} | {check['detail'] or '—'} |")
        planner = stage.get("planner")
        if planner:
            verdict = {"optimal": f"有解，最优计划长度 {planner['cost']}", "unsolvable": "**证明无解**",
                       "unknown": "未定（超时或无法读取）", "no planner": "未安装规划器"}[planner["status"]]
            lines.append(f"| 可解性（Fast Downward） | {'通过' if planner['status'] == 'optimal' else '**未通过**'} | {verdict} |")
        lines.append("")
        if stage.get("gate"):
            lines += [f"门控：验证未通过 → {stage['gate']}", ""]
        if stage.get("plan") is not None:
            lines += [f"**最优规划**：Fast Downward `{planner['search']}`（可采纳启发式，单位代价下保证最短），"
                      f"{planner['seconds']} 秒", ""]
            lines += [f"{i}. `{pddl(tuple(s))}` — {say_action(name, tuple(s))}" for i, s in enumerate(stage["plan"], 1)]
            lines.append("")
            lines += ["<details><summary>计划在 Agent 信念下的逐步证明</summary>", ""]
            belief_state = "Agent 写下的初始状态" if stage["round"] == 0 else "Agent 改写后的当前状态"
            lines += render(_trace_from_json(stage["proof"]), name,
                            f"证明：从{belief_state}出发，每一步的前置条件都成立", belief_state)
            lines += ["</details>", ""]
        if stage.get("execution"):
            if stage["round"] == 0:
                lines += render(_trace_from_json(stage["execution"]), name, "在真实世界中执行")
            else:
                lines += render(_trace_from_json(stage["execution"]), name,
                                "在真实世界中继续执行（从上一轮停下的状态出发，已执行的步骤不撤销）", "本轮开始时的真实状态")
        unplannable = stage.get("outcome", "").startswith("planner") or stage.get("outcome") == "unreadable"
        if stage.get("carried_out"):
            lines += [f"前 {stage['carried_out']} 步已在真实世界中执行，不撤销；下一轮从这里继续。"
                      "交给模型的是把它原来的信念按这几步的效果推进后的“预期当前状态”。", ""]
        if stage.get("told"):
            who = "符号验证器" if unplannable else "执行器"
            lines += [f"**{who}反馈给模型的内容**", "", "```text", stage["told"], "```", ""]
        elif unplannable:
            lines += [f"→ 无法得到计划（{stage['outcome']}），任务失败。", ""]
    return "\n".join(lines)


def render_summary(episodes: list[dict], meta: dict) -> str:
    counts = Counter(e["outcome"] for e in episodes)
    ok = sum(e["success"] for e in episodes)
    lines = [f"# Agent 运行汇总：{meta['model']}", "",
             f"任务 {len(episodes)} 道 · 端到端成功 **{ok}/{len(episodes)}** · 改写轮数上限 {meta['rounds']} · "
             f"翻译约束 {meta['grammar']} · 门控 {meta['gate']} · 隐藏事实 {'关' if meta['no_surprise'] else '开'}", "",
             "| 结局 | 题数 |", "|---|---|"]
    lines += [f"| {outcome} | {n} |" for outcome, n in counts.most_common()]
    lines += ["", "| 任务 | 结局 | 真实世界 | 模型 token |", "|---|---|---|---|"]
    lines += [f"| [{e['task_id']}](task-{e['task_id']}.md) | {e['outcome']} | {e.get('world', '—')} | {e['tokens']} |"
              for e in episodes]
    return "\n".join(lines) + "\n"


# --------------------------------------------------------------------------- main

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base-url-var", default="OPENAI_BASE_URL")
    parser.add_argument("--key-var", default="OPENAI_API_KEY")
    parser.add_argument("--model", default="Qwen4-35B-A3B")
    parser.add_argument("--replay", type=Path, help="a run_loop.py run directory to replay instead of a gateway")
    parser.add_argument("--subset", help="data/planetarium/subset-<name>.jsonl (default: blocksworld + gripper)")
    parser.add_argument("--domain", help="only this domain's tasks (needed with --text)")
    parser.add_argument("--cell", choices=("explicit", "abstract", "all"), default="all",
                        help="explicit: init and goal stated outright; abstract: both described abstractly")
    parser.add_argument("--task-id", type=int, nargs="+")
    parser.add_argument("--text", help="a task description of your own, instead of Planetarium tasks")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--shots", type=int, default=4)
    parser.add_argument("--grammar", choices=("none", "L1", "L2"), default="none", help="constraint on the translation")
    parser.add_argument("--gate", choices=("off", "native", "prompted"), default="off",
                        help="reconsider a translation the verifiers flag (native thinking or prompted analysis)")
    parser.add_argument("--rounds", type=int, default=2, help="revision rounds after an execution failure")
    parser.add_argument("--translation", choices=("model", "gold"), default="model",
                        help="gold: start from the gold problem file, to measure replanning on its own")
    parser.add_argument("--feedback", choices=("action", "atoms", "full"), default="full",
                        help="what a failure reports: action = which action failed; atoms = also which "
                             "facts were false; full = also one look at the objects involved")
    parser.add_argument("--revise-grammar", choices=("L2", "none"), default="L2",
                        help="constraint on the revisions (none = the ablation)")
    parser.add_argument("--tag", help="appended to the run directory's name, so a repeat never overwrites a run")
    parser.add_argument("--no-surprise", action="store_true", help="execute in the gold world as described")
    parser.add_argument("--planner-seconds", type=int, default=60)
    parser.add_argument("--concurrency", type=int, default=4)
    parser.add_argument("--name", help="output directory name under experiments/agent/")
    args = parser.parse_args()

    if find_planner() is None:
        print("Fast Downward is not installed: bash scripts/setup_planner.sh")
        return 2
    if args.replay:
        model = ReplayModel(args.replay)
        if args.gate != "off":
            print("--gate needs a live model; replay has nothing recorded to reconsider with")
            return 2
    else:
        try:
            model = GatewayModel(*credentials(args.base_url_var, args.key_var), args.model)
        except GatewayError as error:
            print(f"{error} (or pass --replay <run dir> to run offline)")
            return 2

    data = ROOT / "data/planetarium"
    examples = json.loads((data / "examples.json").read_text())
    domain_texts = {path.stem: path.read_text() for path in (data / "domains").glob("*.pddl")}
    domains = {name: parse_domain(text) for name, text in domain_texts.items()}
    actions_of = {name: parse_actions(text) for name, text in domain_texts.items()}
    grammars = {name: domain_problem_grammar(d).to_gbnf(comments=False) for name, d in domains.items()}
    grammars["L1"] = generic_problem_grammar().to_gbnf(comments=False)

    if args.text:
        if not args.domain:
            print("--text needs --domain")
            return 2
        tasks = [{"id": "custom", "domain": args.domain, "natural_language": args.text}]
    else:
        tasks = load_subset(args.subset, data)
        if args.domain:
            tasks = [t for t in tasks if t["domain"] == args.domain]
        if args.task_id:
            tasks = [t for t in tasks if t["id"] in set(args.task_id)]
        if args.cell != "all":
            want = 0 if args.cell == "explicit" else 1
            tasks = [t for t in tasks if t["init_is_abstract"] == want and t["goal_is_abstract"] == want]
        if isinstance(model, ReplayModel):
            tasks = [t for t in tasks if t["id"] in model.records]
        if args.subset == "floor-tile":  # the robot positions of garbled tasks cannot be known
            tasks = [t for t in tasks if not garbled(t)]
        tasks = tasks[:args.limit]
    if not tasks:
        print("no tasks selected")
        return 2

    # the domain belongs in the name (see run_loop.py: a gripper run once overwrote blocksworld)
    only = {t["domain"] for t in tasks}
    name = args.name or "-".join(filter(None, [
        model.label.replace("replay:", "replay-").replace("/", "_"), args.subset,
        args.domain or (only.pop() if len(only) == 1 and only != {args.subset} else None),
        args.cell if args.cell != "all" else None, f"grammar-{args.grammar}" if args.grammar != "none" else None,
        f"gate-{args.gate}" if args.gate != "off" else None, "nosurprise" if args.no_surprise else None,
        "goldstart" if args.translation == "gold" else None,
        f"feedback-{args.feedback}" if args.feedback != "full" else None,
        "revise-nogrammar" if args.revise_grammar == "none" else None, args.tag]))
    out = ROOT / "experiments/agent" / name
    out.mkdir(parents=True, exist_ok=True)
    print(f"{model.label}: {len(tasks)} task(s), planner {OPTIMAL_SEARCH}, writing {out.relative_to(ROOT)}", flush=True)

    done = [0]

    def one(task):
        episode = run_episode(task, args, model, domain_texts, domains, actions_of, examples, grammars)
        (out / f"task-{episode['task_id']}.md").write_text(render_episode(episode))
        with _print_lock:
            done[0] += 1
            print(f"  {done[0]}/{len(tasks)}  task {episode['task_id']}: {episode['outcome']}", flush=True)
        return episode

    start = time.monotonic()
    with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
        episodes = list(pool.map(one, tasks))
    with (out / "episodes.jsonl").open("w") as handle:
        for episode in episodes:
            handle.write(json.dumps(episode, ensure_ascii=False) + "\n")
    meta = {"model": model.label, "tasks": len(episodes), "success": sum(e["success"] for e in episodes),
            "outcomes": dict(Counter(e["outcome"] for e in episodes)), "rounds": args.rounds,
            "grammar": args.grammar, "gate": args.gate, "no_surprise": args.no_surprise,
            "shots": args.shots, "subset": args.subset or "", "cell": args.cell,
            "translation": args.translation, "feedback": args.feedback, "revise_grammar": args.revise_grammar,
            "server_fingerprints": sorted(FINGERPRINTS), "date": time.strftime("%Y-%m-%d %H:%M"),
            "planner": OPTIMAL_SEARCH, "seconds": round(time.monotonic() - start, 1)}
    (out / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    (out / "summary.md").write_text(render_summary(episodes, meta))
    print(f"end-to-end success {meta['success']}/{len(episodes)}: {meta['outcomes']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
