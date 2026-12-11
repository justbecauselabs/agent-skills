#!/usr/bin/env python3
"""Build and print a binary heap whose elements are real English words."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

SCRABBLE = {
    **dict.fromkeys("aeioulnstr", 1),
    **dict.fromkeys("dg", 2),
    **dict.fromkeys("bcmp", 3),
    **dict.fromkeys("fhvwy", 4),
    "k": 5,
    **dict.fromkeys("jx", 8),
    **dict.fromkeys("qz", 10),
}

STARTER = (
    "lantern",
    "moss",
    "harbor",
    "oak",
    "velvet",
    "axiom",
    "thunder",
    "kin",
    "meadow",
    "quartz",
)


def load_lexicon(path: Path | None = None) -> set[str]:
    lexicon_path = path or Path(__file__).with_name("words.txt")
    if not lexicon_path.is_file():
        return set(STARTER)
    words: set[str] = set()
    for line in lexicon_path.read_text(encoding="utf-8").splitlines():
        word = line.strip().lower()
        if word and word.isalpha():
            words.add(word)
    return words


def normalize(word: str, *, case_sensitive: bool) -> str:
    stripped = word.strip()
    return stripped if case_sensitive else stripped.lower()


def is_real_word(word: str, lexicon: set[str], *, case_sensitive: bool) -> bool:
    key = word if case_sensitive else word.lower()
    return key.lower() in lexicon and word.isalpha()


def scrabble_score(word: str) -> int:
    return sum(SCRABBLE.get(ch.lower(), 0) for ch in word)


def key_value(word: str, key: str):
    if key == "alpha":
        return word
    if key == "length":
        return len(word)
    if key == "scrabble":
        return scrabble_score(word)
    raise ValueError(f"unknown key {key!r}")


class WordHeap:
    def __init__(self, mode: str = "min", key: str = "alpha"):
        if mode not in {"min", "max"}:
            raise ValueError("mode must be min or max")
        if key not in {"alpha", "length", "scrabble"}:
            raise ValueError("key must be alpha, length, or scrabble")
        self.mode = mode
        self.key = key
        self.items: list[str] = []
        self.log: list[str] = []

    def _precedes(self, left: str, right: str) -> bool:
        lv = key_value(left, self.key)
        rv = key_value(right, self.key)
        if lv != rv:
            return lv < rv if self.mode == "min" else lv > rv
        # Stable tie-break so equal keys still form a valid heap.
        return left < right

    def _sift_up(self, index: int) -> None:
        while index > 0:
            parent = (index - 1) // 2
            if not self._precedes(self.items[index], self.items[parent]):
                return
            self.log.append(f"sift-up {self.items[index]!r} <-> {self.items[parent]!r}")
            self.items[index], self.items[parent] = self.items[parent], self.items[index]
            index = parent

    def _sift_down(self, index: int) -> None:
        n = len(self.items)
        while True:
            left = 2 * index + 1
            right = 2 * index + 2
            best = index
            if left < n and self._precedes(self.items[left], self.items[best]):
                best = left
            if right < n and self._precedes(self.items[right], self.items[best]):
                best = right
            if best == index:
                return
            self.log.append(f"sift-down {self.items[index]!r} <-> {self.items[best]!r}")
            self.items[index], self.items[best] = self.items[best], self.items[index]
            index = best

    def insert(self, word: str) -> None:
        self.log.append(f"insert {word!r}")
        self.items.append(word)
        self._sift_up(len(self.items) - 1)

    def extract(self) -> str:
        if not self.items:
            raise IndexError("extract from empty heap")
        root = self.items[0]
        last = self.items.pop()
        self.log.append(f"extract {root!r}")
        if self.items:
            self.items[0] = last
            self._sift_down(0)
        return root

    def heapify(self, words: list[str]) -> None:
        self.items = list(words)
        self.log.append(f"heapify {len(self.items)} words")
        for index in range(len(self.items) // 2 - 1, -1, -1):
            self._sift_down(index)

    def valid(self) -> bool:
        for index in range(1, len(self.items)):
            parent = (index - 1) // 2
            if self._precedes(self.items[index], self.items[parent]):
                return False
        return True

    def height(self) -> int:
        n = len(self.items)
        if n == 0:
            return 0
        level = 0
        while (1 << (level + 1)) - 1 < n:
            level += 1
        return level

    def tree_lines(self) -> list[str]:
        if not self.items:
            return ["(empty)"]
        width = max(len(word) for word in self.items)
        lines: list[str] = []
        n = len(self.items)
        level = 0
        while True:
            start = (1 << level) - 1
            if start >= n:
                break
            end = min(n, (1 << (level + 1)) - 1)
            row = self.items[start:end]
            lines.append("  ".join(word.ljust(width) for word in row))
            level += 1
        return lines

    def render(self) -> str:
        root = self.items[0] if self.items else "-"
        header = (
            f"mode={self.mode} key={self.key} size={len(self.items)} "
            f"height={self.height()} root={root}"
        )
        array = "[" + ", ".join(self.items) + "]"
        tree = "\n".join(self.tree_lines())
        return f"{header}\narray: {array}\ntree:\n{tree}\nheap-property: {'ok' if self.valid() else 'BROKEN'}"


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Binary heap of real English words (tree + array)."
    )
    parser.add_argument("words", nargs="*", help="Real English words to insert in order")
    parser.add_argument("--mode", choices=("min", "max"), default="min")
    parser.add_argument("--key", choices=("alpha", "length", "scrabble"), default="alpha")
    parser.add_argument(
        "--extract",
        type=int,
        default=0,
        metavar="N",
        help="Extract the root N times after inserts",
    )
    parser.add_argument(
        "--heapify",
        action="store_true",
        help="Build with Floyd heapify instead of sequential insert",
    )
    parser.add_argument(
        "--case-sensitive",
        action="store_true",
        help="Keep original case (ASCII: uppercase precedes lowercase)",
    )
    parser.add_argument(
        "--allow-any",
        action="store_true",
        help="Skip the lexicon check (still requires alphabetic tokens)",
    )
    parser.add_argument(
        "--trace",
        action="store_true",
        help="Print sift-up / sift-down swaps",
    )
    parser.add_argument(
        "--lexicon",
        type=Path,
        help="Alternate word list (one word per line)",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run built-in checks and exit",
    )
    return parser.parse_args(argv)


def self_test() -> int:
    lexicon = load_lexicon()
    failures = 0

    def check(name: str, condition: bool) -> None:
        nonlocal failures
        if condition:
            print(f"ok  {name}")
        else:
            print(f"FAIL {name}")
            failures += 1

    check("lantern in lexicon", "lantern" in lexicon)
    check("qxzzq not in lexicon", "qxzzq" not in lexicon)

    heap = WordHeap("min", "alpha")
    for word in ("harbor", "quartz", "ember", "lighthouse", "kin"):
        heap.insert(word)
    check("min-alpha heap property", heap.valid())
    check("min-alpha root is ember", heap.items[0] == "ember")
    check(
        "min-alpha array",
        heap.items == ["ember", "kin", "harbor", "quartz", "lighthouse"],
    )

    extracted = [heap.extract() for _ in range(5)]
    check("min-alpha extract order", extracted == ["ember", "harbor", "kin", "lighthouse", "quartz"])
    check("empty after extracts", heap.items == [])

    heap = WordHeap("max", "length")
    heap.heapify(["oak", "lighthouse", "kin", "harbor", "quartz"])
    check("max-length heap property", heap.valid())
    check("max-length root is lighthouse", heap.items[0] == "lighthouse")
    check("max-length extract", heap.extract() == "lighthouse")
    check("max-length still valid", heap.valid())

    heap = WordHeap("max", "scrabble")
    heap.heapify(["quartz", "oak", "velvet"])
    check("max-scrabble root is quartz", heap.items[0] == "quartz")
    check("quartz scores 24", scrabble_score("quartz") == 24)

    return 1 if failures else 0


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    if args.self_test:
        return self_test()

    lexicon = load_lexicon(args.lexicon)
    raw_words = args.words or list(STARTER)
    words: list[str] = []
    for raw in raw_words:
        word = normalize(raw, case_sensitive=args.case_sensitive)
        if not word.isalpha():
            print(f"error: {raw!r} is not alphabetic", file=sys.stderr)
            return 2
        if not args.allow_any and not is_real_word(word, lexicon, case_sensitive=args.case_sensitive):
            print(f"error: {raw!r} is not a real English word in the lexicon", file=sys.stderr)
            return 2
        words.append(word)

    heap = WordHeap(args.mode, args.key)
    if args.heapify:
        heap.heapify(words)
    else:
        for word in words:
            heap.insert(word)

    extracted: list[str] = []
    for _ in range(args.extract):
        if not heap.items:
            break
        extracted.append(heap.extract())

    print(heap.render())
    if extracted:
        print("extracted:", ", ".join(extracted))
    if args.trace:
        print("trace:")
        for line in heap.log:
            print(f"  {line}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
