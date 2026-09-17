"""Pull the PDDL out of a model reply.

Unconstrained models wrap their answer in code fences or add explanations.
Every constraint level goes through the same extraction so that the
comparison between levels is not skewed by post-processing.
"""

from __future__ import annotations


def extract_pddl(reply: str) -> str | None:
    """The first ``(define ...)`` expression in ``reply``.

    If its parentheses never balance, the rest of the reply is returned so that
    the checker reports a syntax error instead of the answer silently vanishing.
    ``None`` means the reply contains no ``(define`` at all.
    """
    start = reply.lower().find("(define")
    if start < 0:
        return None
    depth = 0
    in_comment = False
    for i in range(start, len(reply)):
        ch = reply[i]
        if in_comment:
            in_comment = ch != "\n"
        elif ch == ";":
            in_comment = True
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return reply[start:i + 1]
    return reply[start:]
