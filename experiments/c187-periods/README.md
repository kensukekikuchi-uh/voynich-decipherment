# C187-P | Do the first five numerals identify a period?

**No. Every one of the ten minimal-gap, two-break alignments that works for period 5 also works unchanged for every longer period.** Without any restart, the only possible period at this same gap allowance is 7. Neither observation establishes a seven-day sequence, a counting system or any historical interpretation.

## Held fixed

We use the conditional setup of [C185](../c185-offset/README.md), not new readings. [The Quire 7 description of f49v](https://www.voynich.nu/q07/index.html) places numerals 1–5 by text lines 2–6. [The same author's writing summary](https://www.voynich.nu/writing.html) places them by the first five separate signs. We take the [reported pattern starts](https://www.cascade.training/pages/corpus-review/voynich.html) 2, 10, 17 as sign indices. These are published premises. The number model is our own test.

With one unmatched item per side, text line 1 has no partner and one sign t from 6 through 26 has none. Earlier signs pair one line ahead; later ones pair with their own line number. For r in {0,2,3,4}, signs 2+r, 10+r and 17+r must all have partners of equal numeric value (mask 29). We also tested all r from 0 through 4 (mask 31), or just r=0 (mask 1). The five numbered lines retain values 1–5. Start with value p on line 1 and count cyclically from 1 to p. Optional breaks after distinct internal lines restart the count at 1. A break that makes no difference is still counted.

## Exact enumeration

| Breaks | Periods possible | Solutions per period for mask 29 or 31 |
|---:|---|---|
| 0 | 7 only | 3 |
| 1 | 6, 7, 8 | 2, 29, 7 respectively |
| 2 | All integers ≥5 | 5: 10; 6: 26; 7: 132; 8: 52; every other: 10 |

Mask 1 gives the same sets of periods but different counts. These are counts of (t, break set), not odds. No period below 5 can display 1 through 5; all periods at least 26 act identically on lines 2–26 because no wrap can be observed. In particular a never-wrapping ordinal counter starting from 1 on line 2 is not ruled out with two restarts.

* **No breaks.** The three starts must pair to lines whose successive distances are multiples of p. With t omitted before sign 10 these distances are 7 and 7. With t between 10 and 17 they are 8 and 6; later they are 8 and 7. Only the first case can have a common divisor of at least 5. For mask 29 or 31, t=6 itself is mandatory as a partner, leaving t=7, 8 or 9. Restarts after any two of lines 1, 8, 15, 22 do not alter this seven-count.
* **Two breaks.** For cuts (8,15) and t=7–9, the three five-sign stretches start beside lines 3, 10 and 17. Each is exactly the second counted line of its segment, the first segment starting its count at line 2. The same argument holds for (9,15) with t=15–16 and (9,16) with t=22–26: all three starts are at the same relative position. Thus every tested offset agrees regardless of p. By C185 this exhausts the ten period-5 solutions for either mask. The period-5 predictions are not specific to period 5.

## Checks and replay

The main calculation compared the line offset after the latest restart with a direct line-by-line counter and checked the continuous case by divisibility. All nine period-5 single-gap solution lists were checked against C185. Synthetic tests covered 30,864 small trials. A separate calculation matched both records byte for byte, across 198 result rows. Neither calculation measured the actual registration or paragraph boundaries on f49v.

Run offline in this directory with Node.js; no writes:

    node periods.cjs --toys
    node periods.cjs --full

In expected.jsonl line one is [eligible break-set counts for 0,1,2 breaks, candidate omissions, eligible omissions by mask 1,29,31]. Line two holds [mask, period, number of breaks, solution count, digest, nonempty [cuts, list of t] rows]. Each SHA-256 covers the compact JSON array of [t,cuts] solutions, sorted numerically then lexicographically, with a final LF. The command checks the stored records, not the cited descriptions.
