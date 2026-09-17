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


def build_messages(domain_text: str, domain: Domain, example_description: str,
                   example_problem: Problem, task_description: str) -> list[dict[str, str]]:
    return [
        {"role": "system", "content": SYSTEM.format(domain=domain_text.strip())},
        {"role": "user", "content": example_description.strip()},
        {"role": "assistant", "content": problem_text(example_problem, domain)},
        {"role": "user", "content": task_description.strip()},
    ]
