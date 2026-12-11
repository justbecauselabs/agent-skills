---
name: real-words-heap
description: Build, explain, and print binary heaps whose elements are real English dictionary words rather than integers or foo/bar placeholders. Use when inserting or heapifying strings, teaching min/max heaps, comparing lexicographic vs length vs Scrabble priority, drawing the tree next to the array, tracing sift-up/sift-down, or rejecting nonce tokens.
---

# Real Words Heap

## Overview

Every node is a real English word. Integers hide how comparisons work; nonce tokens skip the dictionary check. Show the array and the tree together after every operation.

## Rules

1. Casefold words unless the user asks for ASCII case-sensitive order.
2. Reject tokens that are not alphabetic English words in the lexicon.
3. Name the mode (`min` or `max`) and the key (`alpha`, `length`, or `scrabble`) before drawing.
4. Restore the heap property along a single parent/child path after insert or extract.
5. Tie-break equal keys with lexicographic `<` so the structure stays deterministic.

## Keys

- `alpha` — dictionary order after casefolding. `ember` precedes `harbor` precedes `kin`.
- `length` — character count. `lighthouse` outranks `oak`.
- `scrabble` — English tile scores (Q/Z=10, J/X=8, K=5, …). `quartz` scores 24.

Case-sensitive ASCII is an exam trick: uppercase precedes lowercase (`'A'` is 65, `'a'` is 97). Do not use it unless asked.

## Index math

The tree is the array in level order. For 0-based index `i`:

- children at `2i+1` and `2i+2`
- parent at `floor((i-1)/2)`

## Script

Run `scripts/heap_words.py` instead of rewriting heap code. It loads `scripts/words.txt`, inserts only real words, and prints mode, array, tree, and heap-property.

```bash
python3 scripts/heap_words.py harbor quartz ember lighthouse kin --trace
python3 scripts/heap_words.py --mode max --key length --heapify
python3 scripts/heap_words.py --extract 3 --trace
python3 scripts/heap_words.py --self-test
```

`--allow-any` skips the lexicon. `--case-sensitive` keeps original case. `--lexicon PATH` swaps the word list.

## Worked inserts

Read [references/worked-example.md](references/worked-example.md) when you need a full sift trace, extract order, or the starter ten-word heap.

Minimum path to reproduce the five-word min-heap:

1. Insert `harbor`, then `quartz` — already a heap.
2. Insert `ember` — sift-up with `harbor`. Root becomes `ember`.
3. Insert `lighthouse` — sift-up with `quartz` (`l` precedes `q`).
4. Insert `kin` — sift-up with `lighthouse`. Array is `[ember, kin, harbor, quartz, lighthouse]`.
