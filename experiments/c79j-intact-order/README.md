# C79-J | The order effect survives intact words

The trained manuscript model prefers the **actual** line interior to the same interior in reverse word order. Every word stays intact. The first and last words of each run stay in place. This eliminates damage to spelling as a necessary cause of the contrast seen in C72-Y. It does not establish grammatical order: changing which word endings meet which word beginnings remains enough to change the result.

| Data | Pairs | Changed four-grams | Last-to-first only | Three prior units | Extra contrast | Positive groups (three prior units) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ZLGN+ | 1598 | 12552 | 0.2685 | 0.3443 | 0.0758 | 13/13 |
| ITGN+ | 1707 | 18130 | 0.2819 | 0.3647 | 0.0828 | 13/13 |
| RFGN+ | 1729 | 17271 | 0.2813 | 0.3794 | 0.0981 | 13/13 |
| MA | 1021 | 11726 | 0.0321 | 0.2997 | 0.2676 | 32/32 |
| GA | 2385 | 28653 | 0.0475 | 0.1748 | 0.1273 | 74/75 |

G in the three manuscript tags refers to the grouped transcription units, N+ retains explicit separators in normal order. MA and GA are the two known German controls; GA is not a way of segmenting manuscript text. Units are bits per changed four-gram, not bits per letter. Positive numbers favor the original. All five primary series pass the three-unit and extra-contrast rules. The last-to-first comparison alone passes in the manuscript but misses the minimum 0.05 in each German control. R and P are sensitivity analyses, not substitutes.

## How to read this result

* Use C75-E's unseen whole runs (not necessarily unseen individual words), with K-rank units, length at least 16 and all units known. Compute the direct model D on training runs only. Control groups use their original consecutive 256-position blocks. Manuscript groups are physical quires from ZL. Three transcriptions of one manuscript are not independent replications.
* As in C68/C72, O selects the most frequent unit with at least three occurrences, breaking ties by the smaller training rank. Keep the prefix before its first occurrence and suffix after its last occurrence fixed; reverse the order of the intervening blocks, not their contents. A and B split O according to whether the marker is the separator. In W the marker is always the separator, so only intact interior words reverse. W overlaps O and is not independent evidence. Drop identities and counterparts occurring in training. All reversals are involutions, preserving the first and last units and the complete adjacent-pair counts.
* D uses additive-one smoothing at order zero, then eight pseudo-observations from the next shorter suffix at each order, including the end of the run. Each event costs the ceiling of 65,536 times its negative binary log probability. All comparisons are reversed cost minus original cost. Order one ties by construction. For W at order two, only the symbol after each separator can change the sum; we checked the full difference against the sum over those contacts. At order three only the first and second events after the separator can change that sum (including short words). These identities were verified for each W pair. The extra column subtracts the order-two contrast from the order-three contrast. It does not hold contacts fixed. It is not a conditional information estimate.
* C75-E preserved the entire multiset of edge contacts and averaged over a different set of alternatives. Its nonpass is not overturned by W. O/A/B are diagnostics, not post hoc test choices. Only the previously inspected material was used. No language, translation, scribe, exact segmentation or causal account follows.

A comparison needs at least 100 pairs, 100 changed four-grams, 12 nonzero groups, positive minimum sum after dropping any one group, nominal upper sign tail at most 1/200 and at least 0.05 bit per changed four-gram. Each four-gram count is the sum of positive multiplicity differences, with three leading start markers and one terminal marker. The sign reference assumes independent symmetric groups; exchangeability is not established. The calibrated decision requires all three grouped-unit transcriptions and both controls. Ratios are descriptive, not posterior probabilities.

## Offline verification

Use CPython 3.12.16, standard library, no optimization flags, Bash, one CPU. Place authorized copies outside this directory, with INPUTS containing ZL3b-n.txt, structure/IT2a-n.txt and calendar/RF1b-er.txt; source copies as in the [pinned tree](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw). For M use the complete [Giessen Promptuarium medicinae HTML](https://www.uni-giessen.de/de/fbz/fb05/germanistik/absprache/sprachverwendung/gloning/ch/1483pm.htm) including its header (Seidensticker transcription; personal non-commercial research). The page wrapper varies: check the preformatted body, lines and sections. For G use the [TextGrid TEI](https://hdl.handle.net/21.11113/4gssq.0) of Grimmelshausen, Simplicissimus, from the Borcherdt edition; [metadata](https://textgridrep.de/browse/4gss0.0). See C56 for provenance and terms. Raw inputs and per-position assignments are not included.

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
python3 -I -B decompose79.py "$INPUTS" "$PROMPTUARIUM_HTML" "$TEXTGRID_TEI" | cmp - expected.jsonl
```

The three lines contain [toy receipt, per-target previous input digest and O/A/B/W counts, changed multiplicities and position digests]; the old D digest and C72 original order-three control totals; and O/A/B/W score digests followed by the order-two, order-three and excess rows. Each row starts with pair counts by positive/zero/negative sign, then [positive, zero, negative groups, sum, worst deletion, exact upper numerator and denominator, decision]. Keep full integer precision.

The original experiment froze the stages separately. New outputs were computed only after the old direct costs and C72 order-three totals had matched. The bundled replay replaces manual stage receipts with automatic digest checks. An in-memory replay on verified inputs produced all 15,825 bytes. Independent implementations agreed on all 44 contrast digests, 132 series and their decisions.

Rule, exposure, replay, score, independent comparison SHA-256:
```
a3c29c7a87881bb04d948b780c5e7f9ad3a32905e8a9f3fd32fbe2bc37c2bb68
9c07883abc75bbe0e2c1e1041a4f4f68954cb1bb61195109d3d24879583d0a89
62aad82b0fc3f14dcb5f599d0d638c1e87d0843422848f1bf526b891578a46a3
70e5b735770ab7f9b500ef2acc7a69e85c7917e1bd8be789dde680cd94f5d1bd
8b478e5cb315f2a9ba09812356375df27922d0f77d116847f1209fe427db24b3
```
