"""The prompt shared by every constraint level.

One worked example is given as a previous chat turn, already in the fixed
layout of :mod:`docode.serialize`, so that what the unconstrained model is
asked for and what the constrained decoder is allowed to write coincide.
"""

from __future__ import annotations

from .pddl import Domain, Problem
from .serialize import problem_text

SYSTEM = (
    "You translate a task description into a PDDL problem file for the domain below. "
    "Reply with the problem file only, in exactly the layout of the previous answer: "
    "no explanations and no code fences. Use only the predicates and types of the domain, "
    "and name the objects exactly as the task does.\n\nDomain:\n{domain}"
)


def build_messages(domain_text: str, domain: Domain, example_description: str | None,
                   example_problem: Problem | None, task_description: str,
                   more_examples: list[tuple[str, Problem]] = ()) -> list[dict[str, str]]:
    """One worked example, or several: benchmarks have conventions (facts that the
    description leaves implicit, such as type predicates) that only examples convey."""
    shots = ([(example_description, example_problem)] if example_problem is not None else []) + list(more_examples)
    messages = [{"role": "system", "content": SYSTEM.format(domain=domain_text.strip())}]
    for description, problem in shots:
        messages.append({"role": "user", "content": description.strip()})
        messages.append({"role": "assistant", "content": problem_text(problem, domain)})
    messages.append({"role": "user", "content": task_description.strip()})
    return messages
