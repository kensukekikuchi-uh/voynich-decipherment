# C409, C414–C415: how much literal text is within the current active alphabet?

The 11 active source symbols from the four f75r training forms are insufficient to cover even one of the eligible four-word runs in the body sample, even if the 11 letter values were correctly known. This is limited to the historical recorded slice, and no letter values or plaintexts are claimed.

## Input and notation

Run `node replay.cjs F75R F68R1 F68R2 F68R3` with the exact held historical files [f75r](https://voynich.nu/q13/f075r_tr.txt), [f68r1](https://www.voynich.nu/q09/f068r1_tr.txt), [f68r2](https://www.voynich.nu/q09/f068r2_tr.txt), [f68r3](https://www.voynich.nu/q09/f068r3_tr.txt). The program checks digests over normalized physical lines with a final LF, with no network or write behavior. In a separate sensitivity arm treat `!` as synchronization padding and remove it only inside an otherwise complete letter form. Do not repair unknown symbols. The initial four L entries define the active alphabet only; they supply no known plaintext values.

## Sensitivity of the additional-anchor plan (C409)

Keep C405's same-number shared H/V one-word S, S, and X file categories and common ordinary f75r P types, with the original withheld L candidate words fixed. Independently switch between rejecting bangs or cleaning internal bangs for P and for the f68 categories. Deduplicate literal types before evaluating the joint candidate pool; only fully active extra types excluding the original training types contribute. The requirement assumes the four training bags are correct and shared with a fixed injective code including the other folio. Values remain unknown.

| P notation | f68 notation | Exposed types | Sorted separation supports of 4 unresolved pairs | Minimum extra bags / type sets to tolerate one lost bag |
| --- | --- | ---: | --- | --- |
| Strict | Strict | 26 | 2, 4, 11, 12 | 5 / 47 |
| Strict | Bang cleanup | 26 | 2, 4, 11, 12 | 5 / 47 |
| Bang cleanup | Strict | 27 | 2, 4, 12, 13 | 5 / 52 |
| Bang cleanup | Bang cleanup | 27 | 2, 4, 12, 13 | 5 / 52 |

No arm guarantees correction of one arbitrary wrong added bag at an unknown location; the loss case in the table assumes the location of the missing bag is known. Removing P-side bangs changes the merged exposed population and the number of minimal sets, but not the required count. Removing S/X bangs changes the number of individually accepted panel types, not the merged exposed sets or their scores. It does not verify any anchor or demonstrate a shared key.

## Four-word coverage in f75r (C414)

Use numbered P rows present in H and V. Inside an edition count possible dot-interior cells and four adjacent cells within the same owned physical fragment. For conservative joint agreement compare only rows with the same number of fragments, then match fragments by ordinal with equal numbers of inner cells; an unalignable fragment is not an erroneous reading. There are 50 aligned and 17 shape-excluded fragment pairs. Exact agreement at the same editorial cell does not establish physical ink alignment.

| Joint arm | Whole-word literal agreements | Fully active whole words | Literal agreeing consecutive four-word windows | Fully active four-word windows |
| --- | ---: | ---: | ---: | ---: |
| Strict | 155 | 29 | 37 | 0 |
| Bang cleanup | 165 | 31 | 44 | 0 |

In each edition individually there are also no fully active four-word windows. This is eligibility assuming a key exists, not an accuracy rate on known sentences.

## Upper bounds given more character information (C415)

The agreed position pool in either arm has five distinct observed source characters outside the active inventory. For each budget, enumerate all subsets of that size from those five. Independently maximize the number of agreed, fully exposed word positions and four-word positions: a position is covered if all its inactive symbols fall in the selected subset. Do not skip or join across fields. The padded sensitivity arm has this coverage curve:

| Hypothetical additional active symbols | Maximum covered agreeing word positions / 165 | Maximum covered agreeing four-word positions / 44 |
| --- | ---: | ---: |
| 0 | 31 | 0 |
| 1 | 75 | 6 |
| 2 | 90 | 10 |
| 3 | 138 | 20 |
| 4 | 162 | 42 |
| 5 | 165 | 44 |

With budget two the maxima cannot be realized by the same subset. These are finite possible coverage bounds if the corresponding extra values were all correct, with no claim that their values are known or their choice feasible. Even complete coverage here would apply only to the held, agreeing records. No individual characters, words, candidate masks, locations, or mappings are included.
