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


# L4 asks twice: work the task out first, then write the answer under the grammar.
# A model with a thinking mode does the first part by itself and ANALYSE is unused;
# one without a thinking mode has to be asked for it, which is the only difference
# between L4 on the two kinds of model.
ANALYSE = (
    "Before writing anything, work the task out in words: list the objects the description "
    "names, then every fact it states about the starting situation, then every fact it asks "
    "for at the end. Do not write the problem file yet."
)

RECALL = ("This is the analysis you have already made of the task:\n\n{analysis}\n\n"
          "Now write the problem file only, in the layout of the previous answers.")


# The grammar-prompting baseline (level GP): the model is shown the grammar that L2 enforces,
# and nothing enforces it. Simpler than Wang et al. (2023), who have the model first predict
# a specialised grammar for each task.
GRAMMAR_NOTE = ("\n\nYour answer must be derivable from this grammar (GBNF notation, start symbol "
                "root). Use no predicate, type or layout that it does not allow, and close every "
                "parenthesis it opens:\n{grammar}")


def build_messages(domain_text: str, domain: Domain, example_description: str | None,
                   example_problem: Problem | None, task_description: str,
                   more_examples: list[tuple[str, Problem]] = (),
                   shown_grammar: str | None = None) -> list[dict[str, str]]:
    """One worked example, or several: benchmarks have conventions (facts that the
    description leaves implicit, such as type predicates) that only examples convey."""
    shots = ([(example_description, example_problem)] if example_problem is not None else []) + list(more_examples)
    system = SYSTEM.format(domain=domain_text.strip())
    if shown_grammar:
        system += GRAMMAR_NOTE.format(grammar=shown_grammar.strip())
    messages = [{"role": "system", "content": system}]
    for description, problem in shots:
        messages.append({"role": "user", "content": description.strip()})
        messages.append({"role": "assistant", "content": problem_text(problem, domain)})
    messages.append({"role": "user", "content": task_description.strip()})
    return messages
