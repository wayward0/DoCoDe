"""What a grammar does to the model's next-token distribution at one position.

Constrained decoding masks every token that would leave the grammar and
renormalises what is left. Usually the mask removes tokens the model did not
want anyway. It becomes harmful when the token the model *prefers* is masked
for a reason that has nothing to do with meaning (it merely spans past the end
of the grammar, say): the probability mass then moves to whatever legal token
is next in line, which can be a semantically absurd continuation.
"""

from __future__ import annotations

from dataclasses import dataclass

from .grammar import Grammar


@dataclass
class MaskReport:
    rows: list[tuple[str, float, bool]]  # (token, unconstrained probability, legal under the grammar)
    seen_mass: float                     # probability covered by the tokens we were given
    masked_mass: float                   # part of seen_mass that the grammar forbids
    choice: tuple[str, float] | None     # the token greedy constrained decoding picks, and its
    #                                      probability renormalised over the legal tokens seen

    @property
    def preferred_token_is_masked(self) -> bool:
        return bool(self.rows) and not self.rows[0][2]


def mask_report(grammar: Grammar, prefix: str, distribution: list[tuple[str, float]]) -> MaskReport:
    """``distribution``: the unconstrained top-k next tokens after ``prefix``, most likely first."""
    rows = [(token, p, bool(token) and grammar.is_valid_prefix(prefix + token)) for token, p in distribution]
    legal_mass = sum(p for _, p, legal in rows if legal)
    choice = next(((token, p / legal_mass) for token, p, legal in rows if legal), None)
    seen = sum(p for _, p, _ in rows)
    return MaskReport(rows, seen, seen - legal_mass, choice)
