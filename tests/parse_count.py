"""Count the parse trees of a text under a Grammar (test helper).

Grammar.accepts works on sets of reachable end positions, which merges
different readings of the same text and so cannot see ambiguity. A grammar
engine that constrains decoding may not be so lucky: it can end up tracking
every reading at once, and an ambiguity that doubles with each list item makes
it exponential. This counts the readings instead, with the same structure as
the recogniser: for a node and a start, a map from end position to the number
of ways to get there.
"""

from __future__ import annotations

from collections import defaultdict

from docode.grammar.cfg import Alt, Chars, Grammar, Lit, Opt, Ref, Seq, Star


def parse_count(grammar: Grammar, text: str) -> int:
    grammar.validate()
    memo: dict[tuple[int, int], dict[int, int]] = {}

    def ends(node, pos: int) -> dict[int, int]:
        key = (id(node), pos)
        if key not in memo:
            memo[key] = {}  # no left recursion in these grammars; guard anyway
            memo[key] = compute(node, pos)
        return memo[key]

    def compute(node, pos: int) -> dict[int, int]:
        if isinstance(node, Lit):
            return {pos + len(node.text): 1} if text.startswith(node.text, pos) else {}
        if isinstance(node, Chars):
            return {pos + 1: 1} if pos < len(text) and node.matches(text[pos]) else {}
        if isinstance(node, Ref):
            return ends(grammar.rules[node.name], pos)
        if isinstance(node, Alt):
            total: dict[int, int] = defaultdict(int)
            for option in node.options:
                for end, n in ends(option, pos).items():
                    total[end] += n
            return dict(total)
        if isinstance(node, Opt):
            total = defaultdict(int, ends(node.item, pos))
            total[pos] += 1
            return dict(total)
        if isinstance(node, Seq):
            current = {pos: 1}
            for item in node.items:
                following: dict[int, int] = defaultdict(int)
                for start, n in current.items():
                    for end, m in ends(item, start).items():
                        following[end] += n * m
                current = following
            return dict(current)
        if isinstance(node, Star):  # every path of non-empty repetitions, one step at a time
            total, frontier = defaultdict(int, {pos: 1}), {pos: 1}
            while frontier:
                following = defaultdict(int)
                for start, n in frontier.items():
                    for end, m in ends(node.item, start).items():
                        if end > start:
                            following[end] += n * m
                for end, n in following.items():
                    total[end] += n
                frontier = following
            return dict(total)
        raise TypeError(node)

    return ends(grammar.rules[grammar.root], 0).get(len(text), 0)
