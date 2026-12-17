# C166-E | How close can the three copies of the bee-larva phrase be?

**Even two letter edits per character occurrence are insufficient.** In [Jorge Stolfi's October example #1033](https://voynich.ninja/thread-4746-page-104.html), the same two written characters immediately precede each of three primary markers. Allow each character its own arbitrary dictionary spelling, choose all the cuts favorably and charge the largest Levenshtein distance over the six occurrences. The smallest possible radius in the printed layout is **3**. When the first occurrence fixes both spellings, the radius is **5**.

These are maxima of per-occurrence distances, not numbers of incorrect characters or errors in the manuscript. A radius of 3 does not mean that all six occurrences require three edits. We test only a local spelling model, not the author's whole proposal, a translation or a historical orthography.

## What may move?

Start with the posted 44-character and 236-letter displays, not additional manuscript transcriptions. Retain positive gap capacity for every character. The first phrase consumes the whole initial gap, and later instances may use any suffix leaving enough letters for the rest of each gap. Each phrase must split into two positive parts. Dictionary spellings are also nonempty, may coincide, and have no length cap. No segmentation outside these three occurrences need repeat.

| Marker rule inherited from C129–130 | Admissible layouts | Free dictionary works at radius 2 | Reported gaps, free / first-fixed |
|---|---:|---:|---:|
| Three canonical | 14 | 0 | 3 / 5 |
| Three allowing alternatives | 82 | 0 | 3 / 5 |
| Five strict | 12 | 0 | 3 / 5 |
| Five allowing alternatives | 59 | 0 | 3 / 5 |

These sets overlap. In each set the reported gaps pick one layout, also the sole minimum of the squared spacing residual at the 5.338 scale. A radius of 3 therefore suffices somewhere in each set, but the first-fixed radii 3–4 outside the reported layouts were not searched. At the reported layouts the triangle inequality provides a cross-check: a free radius r implies a first-fixed radius at most 2r with the same cuts, so 5 requires r ≥ 3.

## Exact decision procedure

Reverse the three eligible suffix ranges and synchronize three edit alignments on one emitted dictionary letter at a time. A target insertion can advance one tape independently. Each dictionary emission consumes the next letter on any nonempty subset of tapes, paying a deletion on the others. It suffices to emit one of the consumed letters: replacing an unmatched emission cannot raise a cost. A column deleted on all tapes can be removed. If this were the only kind of dictionary column, one character from the first positive target can instead be matched, with cost no higher on any tape.

Retain reachable offset triples with a separate budget per tape and flags for three positive outputs and a positive dictionary. At the same offsets discard a path only when a competitor has no higher component costs and covers all its flags. Propagate all eligible breaks to the second character, resetting the three budgets. Enforce full consumption of the initial gap. Reconstruct and check positive witnesses by ordinary pairwise edit distances. There is no time-based rejection.

## Reproduce offline

Node.js, from this directory. Supply an authorized text display of post #1033 for the final command. Fields follow C151, including the four target runs and the labeled source lines. The parser requires both published SHA-256 values.

```
node radius.cjs --toys
node radius.cjs --aggregates
node radius.cjs POST1033
```

The toy and aggregate functions were checked in memory, including 7,352 direct small-alphabet comparisons. Actual display runs used a RAM adapter, not the file-reading CLI. Both independent implementations agreed on the two JSON lines. Registration SHA-256 8c24de2aa8b85bcf4495982cb5a8437260945f02b6063899df153fb294452ce4.

First line: input digests, then by mode [layout count, reported-gap count, ordered span-list digest]. Second: by mode [digest over spacing score and six decision bits, summaries for free/first at 1 then 2, best spacing score, number tied, reported score, pairs of radii at the reported gaps]. Each summary is [count, best admissible score or −1, ties]. The integer score is the sum of (1000 × letter gap − 5338 × character gap)². No texts, keys, individual placements or cuts are included.
