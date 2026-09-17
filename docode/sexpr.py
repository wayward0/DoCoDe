"""Minimal S-expression reader for PDDL text.

PDDL is case-insensitive, so every token is lower-cased. Comments run from
``;`` to the end of the line.
"""

from __future__ import annotations

from typing import Iterator, Union

SExpr = Union[str, list["SExpr"]]


class PddlSyntaxError(ValueError):
    """The text is not a well-formed PDDL S-expression."""

    def __init__(self, message: str, position: int | None = None):
        self.position = position
        if position is not None:
            message = f"{message} (at character {position})"
        super().__init__(message)


def tokenize(text: str) -> Iterator[tuple[str, int]]:
    """Yield ``(token, position)`` pairs; parentheses are their own tokens."""
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        if ch.isspace():
            i += 1
        elif ch == ";":
            while i < n and text[i] != "\n":
                i += 1
        elif ch in "()":
            yield ch, i
            i += 1
        else:
            start = i
            while i < n and not text[i].isspace() and text[i] not in "();":
                i += 1
            yield text[start:i].lower(), start


def parse(text: str) -> list[SExpr]:
    """Parse exactly one top-level parenthesised expression."""
    stack: list[list[SExpr]] = []
    result: list[SExpr] | None = None
    for token, pos in tokenize(text):
        if result is not None:
            raise PddlSyntaxError("unexpected text after the closing parenthesis", pos)
        if token == "(":
            stack.append([])
        elif token == ")":
            if not stack:
                raise PddlSyntaxError("unmatched ')'", pos)
            done = stack.pop()
            if stack:
                stack[-1].append(done)
            else:
                result = done
        else:
            if not stack:
                raise PddlSyntaxError(f"expected '(' but found {token!r}", pos)
            stack[-1].append(token)
    if stack:
        raise PddlSyntaxError(f"{len(stack)} unclosed '('", len(text))
    if result is None:
        raise PddlSyntaxError("empty input", 0)
    return result
