"""A small context-free grammar representation with two back ends.

* :meth:`Grammar.to_gbnf` writes the grammar in llama.cpp's GBNF format, which
  is what actually constrains decoding.
* :meth:`Grammar.accepts` is a pure-Python recogniser for the same grammar, so
  the grammars can be tested (does it accept every gold problem? does it reject
  the mistakes it is supposed to rule out?) without a model or llama.cpp.

The recogniser computes, for a node and a start position, the set of all end
positions it can reach. That handles ambiguity (e.g. object names ``b1`` and
``b10``) without backtracking. Left-recursive rules are not supported; the
PDDL grammars built here have none.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


class Node:
    """Base class of grammar expressions."""


@dataclass(frozen=True, eq=False)
class Lit(Node):
    text: str


@dataclass(frozen=True, eq=False)
class Chars(Node):
    """One character from a class, written like the inside of ``[...]``: ``a-z0-9_-``."""

    spec: str

    def matches(self, ch: str) -> bool:
        spec, i = self.spec, 0
        while i < len(spec):
            if i + 2 < len(spec) and spec[i + 1] == "-":
                if spec[i] <= ch <= spec[i + 2]:
                    return True
                i += 3
            else:
                if spec[i] == ch:
                    return True
                i += 1
        return False


@dataclass(frozen=True, eq=False)
class Ref(Node):
    name: str


@dataclass(frozen=True, eq=False)
class Seq(Node):
    items: tuple[Node, ...]


@dataclass(frozen=True, eq=False)
class Alt(Node):
    options: tuple[Node, ...]


@dataclass(frozen=True, eq=False)
class Star(Node):
    item: Node


@dataclass(frozen=True, eq=False)
class Opt(Node):
    item: Node


def seq(*items: Node | str) -> Node:
    nodes = tuple(Lit(i) if isinstance(i, str) else i for i in items)
    return nodes[0] if len(nodes) == 1 else Seq(nodes)


def alt(*options: Node | str) -> Node:
    nodes = tuple(Lit(o) if isinstance(o, str) else o for o in options)
    return nodes[0] if len(nodes) == 1 else Alt(nodes)


def star(item: Node | str) -> Node:
    return Star(Lit(item) if isinstance(item, str) else item)


def plus(item: Node | str) -> Node:
    node = Lit(item) if isinstance(item, str) else item
    return Seq((node, Star(node)))


def opt(item: Node | str) -> Node:
    return Opt(Lit(item) if isinstance(item, str) else item)


_RULE_NAME = re.compile(r"[a-z][a-z0-9-]*\Z")  # GBNF rule names: no underscores


class Grammar:
    def __init__(self, root: str = "root"):
        self.root = root
        self.rules: dict[str, Node] = {}
        self.comments: dict[str, str] = {}

    def add(self, name: str, node: Node | str, comment: str = "") -> Ref:
        if not _RULE_NAME.match(name):
            raise ValueError(f"invalid GBNF rule name: {name!r}")
        if name in self.rules:
            raise ValueError(f"rule {name!r} defined twice")
        self.rules[name] = Lit(node) if isinstance(node, str) else node
        if comment:
            self.comments[name] = comment
        return Ref(name)

    def validate(self) -> None:
        if self.root not in self.rules:
            raise ValueError(f"no root rule {self.root!r}")
        for name, node in self.rules.items():
            for ref in _refs(node):
                if ref not in self.rules:
                    raise ValueError(f"rule {name!r} refers to undefined rule {ref!r}")

    # ---------------------------------------------------------------- GBNF

    def to_gbnf(self, comments: bool = True) -> str:
        """``comments=False`` drops the ``#`` lines, for engines that reject them."""
        self.validate()
        order = [self.root] + [name for name in self.rules if name != self.root]
        lines = []
        for name in order:
            if comments and name in self.comments:
                lines.append(f"# {self.comments[name]}")
            lines.append(f"{name} ::= {_emit(self.rules[name], top=True)}")
        return "\n".join(lines) + "\n"

    # ---------------------------------------------------------- recogniser

    def accepts(self, text: str) -> bool:
        self.validate()
        return len(text) in _Matcher(self, text).ends(self.rules[self.root], 0)

    def longest_valid_prefix(self, text: str) -> int:
        """Length of the longest prefix that some accepted string could start with.

        Useful in error messages: it points at the first character the grammar
        would have forbidden.
        """
        self.validate()
        matcher = _Matcher(self, text)
        matcher.ends(self.rules[self.root], 0)
        return matcher.furthest

    def is_valid_prefix(self, text: str) -> bool:
        """Could ``text`` still be completed to an accepted string?

        This is the test a constrained decoder applies to every candidate token:
        a token is masked exactly when prefix + token is not a valid prefix.
        """
        return self.longest_valid_prefix(text) == len(text)


def _refs(node: Node):
    if isinstance(node, Ref):
        yield node.name
    elif isinstance(node, Seq):
        for item in node.items:
            yield from _refs(item)
    elif isinstance(node, Alt):
        for option in node.options:
            yield from _refs(option)
    elif isinstance(node, (Star, Opt)):
        yield from _refs(node.item)


def _quote(text: str) -> str:
    escaped = text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\t", "\\t")
    return f'"{escaped}"'


def _emit(node: Node, top: bool = False) -> str:
    if isinstance(node, Lit):
        return _quote(node.text)
    if isinstance(node, Chars):
        return f"[{node.spec}]"
    if isinstance(node, Ref):
        return node.name
    if isinstance(node, (Star, Opt)):
        inner = _emit(node.item)
        mark = "*" if isinstance(node, Star) else "?"
        return f"{inner}{mark}" if isinstance(node.item, (Lit, Chars, Ref)) else f"({inner}){mark}"
    if isinstance(node, Seq):
        parts = []
        for item in node.items:
            text = _emit(item)
            parts.append(f"({text})" if isinstance(item, Alt) else text)
        return " ".join(parts)
    if isinstance(node, Alt):
        return " | ".join(_emit(option) for option in node.options)
    raise TypeError(f"unknown grammar node: {node!r}")


class _Matcher:
    def __init__(self, grammar: Grammar, text: str):
        self.grammar = grammar
        self.text = text
        self.memo: dict[tuple[int, int], frozenset[int]] = {}
        self.furthest = 0

    def ends(self, node: Node, pos: int) -> frozenset[int]:
        key = (id(node), pos)
        cached = self.memo.get(key)
        if cached is not None:
            return cached
        self.memo[key] = frozenset()  # guards against accidental left recursion
        result = self._compute(node, pos)
        self.memo[key] = result
        return result

    def _compute(self, node: Node, pos: int) -> frozenset[int]:
        text = self.text
        if isinstance(node, Lit):
            literal = node.text
            if text.startswith(literal, pos):
                self.furthest = max(self.furthest, pos + len(literal))
                return frozenset((pos + len(literal),))
            matched = 0
            while matched < len(literal) and pos + matched < len(text) and text[pos + matched] == literal[matched]:
                matched += 1
            self.furthest = max(self.furthest, pos + matched)
            return frozenset()
        if isinstance(node, Chars):
            if pos < len(text) and node.matches(text[pos]):
                self.furthest = max(self.furthest, pos + 1)
                return frozenset((pos + 1,))
            return frozenset()
        if isinstance(node, Ref):
            return self.ends(self.grammar.rules[node.name], pos)
        if isinstance(node, Alt):
            found: set[int] = set()
            for option in node.options:
                found |= self.ends(option, pos)
            return frozenset(found)
        if isinstance(node, Seq):
            current = {pos}
            for item in node.items:
                following: set[int] = set()
                for p in current:
                    following |= self.ends(item, p)
                if not following:
                    return frozenset()
                current = following
            return frozenset(current)
        if isinstance(node, Opt):
            return frozenset({pos} | self.ends(node.item, pos))
        if isinstance(node, Star):
            reached = {pos}
            frontier = {pos}
            while frontier:
                following = set()
                for p in frontier:
                    following |= {e for e in self.ends(node.item, p) if e > p}
                frontier = following - reached
                reached |= frontier
            return frozenset(reached)
        raise TypeError(f"unknown grammar node: {node!r}")
