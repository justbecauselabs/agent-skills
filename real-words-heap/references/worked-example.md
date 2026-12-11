# Worked real-words heap

Sequential insert, min-heap, key `alpha`, casefolded.

Words in order: `harbor`, `quartz`, `ember`, `lighthouse`, `kin`.

## After each insert

| Insert | Sifts | Array |
| --- | --- | --- |
| harbor | — | `[harbor]` |
| quartz | — | `[harbor, quartz]` |
| ember | ember <-> harbor | `[ember, quartz, harbor]` |
| lighthouse | lighthouse <-> quartz | `[ember, lighthouse, harbor, quartz]` |
| kin | kin <-> lighthouse | `[ember, kin, harbor, quartz, lighthouse]` |

`lighthouse` precedes `quartz` because `l` precedes `q`. Do not assume longer words sort later.

Tree levels (left to right):

```
ember
kin       harbor
quartz    lighthouse
```

Extract order is sorted order: `ember`, `harbor`, `kin`, `lighthouse`, `quartz`.

## Starter ten-word min-heap

Default script input, sequential insert, min/alpha:

`lantern`, `moss`, `harbor`, `oak`, `velvet`, `axiom`, `thunder`, `kin`, `meadow`, `quartz`

Root is `axiom`. Array:

```
[axiom, kin, harbor, meadow, quartz, lantern, thunder, oak, moss, velvet]
```

Extracting three roots yields `axiom`, `harbor`, `kin`.

## Max-heap by length

Floyd heapify of `oak`, `lighthouse`, `kin`, `harbor`, `quartz` with `--mode max --key length` puts `lighthouse` at the root. Equal lengths tie-break lexicographically.

## Scrabble scores used in tests

English tiles: A/E/I/O/U/L/N/S/T/R=1, D/G=2, B/C/M/P=3, F/H/V/W/Y=4, K=5, J/X=8, Q/Z=10.

`quartz` = 10+1+1+1+1+10 = 24, which wins a max/scrabble heap over `oak` and `velvet`.
