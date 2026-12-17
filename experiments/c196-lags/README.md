# C195-O | Which connections between the lists have an order?

**We found comparisons of sign classes and of counts, not a reported position-by-position match between f57v’s fourfold ring and a list on another leaf.** We did not establish that their orders differ, either.

This audit distinguishes a reproducible cross-list match (common units, starts, direction, length and exceptions), an explicit claim of such a match with details missing, overlap of inventories only, and reports insufficient to tell. Neither of the first two was established by the accounts below. We checked the published prose, not pictures, individual sign values, transcription files or proposed translations.

* [Voynich Studies, “The list pages”](https://voynich.site/en/findings/list-pages/), column and bridge sections. The reported shift of seven (printed probability 0.0003) is **within f49v**. It is not a comparison to the ring. The proposed bridge concerns **f57v and f66r**. Two transcription codes are reported to be confined to these leaves. This does not enumerate each code on each leaf or locate both within the two specific lists. A pooled rare-sign statistic of 21/41 uses f57v, f66r **and the rosettes**, not those two leaves alone. Model residuals are page-level statistics, not list alignment. The authors call for a separate test. We have not reproduced their estimates.
* [Koen Gheuens, 29 January 2021](https://herculeaf.wordpress.com/2021/01/29/sylord-glyphs-and-the-matter-of-glyphhood/), f49v, f66r, f57v and summary sections. Selected common sign classes are compared across five leaves, setting aside some rare signs. The description for f57v spans more than one band. The f49v column is described as largely recurrent; there is no clear recurrence reported in the f66r column. The inventory exercise is not an ordered cross-page comparison.
* [Teddington meeting notes, items on f66r](https://voynich.nu/extra/teddington.html) draw attention to **17 and 34** and suggest comparing the two leaves. [Elmar Vogt, 9 May 2025](https://voynichthoughts.wordpress.com/2025/05/09/margin-of-error/) describes **35** individual letters for f66r, distinguishes a column of words and mentions recurrence on the third ring from the center of f57v. The two counts were independently checked against these descriptions. Without common unit and coverage rules, the discrepancy is unresolved. Neither a doubling ratio nor a one-position adjustment identifies an ordered match.
* A reported mismatch of a first-leaf column to the other lists concerns **f1r as the reference** ([C188](../c188-columns/)). It is not a mismatch test between the other three lists.

The two reviews agree on the within-column versus between-leaves distinction and on the lack of a specified ordered comparison here. They do not establish a shared underlying alphabet, a key for the main text or a negative finding about all available research.

# C196-S | Which count would distinguish the f49v hypotheses?

**A greater match rate at lag 7 than at lag 8 is possible under either count. If each number has a unique sign, the raw number of matches at lag 7 separates the two counts. If a number can have several signs, the separation disappears.** This is a conditional prediction. No position count was measured from the manuscript and we have not reproduced the published probability or assumed the author uses this statistic.

## Inputs

We keep the sign indices and alignments of [C187](../c187-periods/) (76f2e5d). In a column of 26 anonymous signs, the first five are now required to be distinct. At offsets 0,2,3,4 from the three reported starts 2,10,17, the corresponding three signs have the same label (mask 29). The sensitivity branch adds offset 1 (mask 31). These are assumptions, not new readings. With only those constraints (A), no exact seven-shift repeat is possible: sign 2 equals sign 10, but sign 3 differs from sign 2. The raw pairs 3 and 10 therefore differ. Exact lag 8 also fails: signs 1,9,17 would agree while sign 17 must equal sign 2. An exact lag 15 remains possible.

For the numerical models use all admissible one-gap alignments from C187: text line 1 and one sign t are unpaired, with order preserved elsewhere. Start at 1 on line 2 and keep 1–5 on lines 2–6. The seven-count never restarts, with t in 7–9. The five-count restarts twice at 1, after lines (8,15) with t in 7–9, (9,15) with t in 15–16, or (9,16) with t in 22–26. These are 3 and 10 possibilities, not occurrences. The count applies to **text lines**; all lag measurements are on the **original 26 signs**, including t.

* F: the same sign cannot stand for different numbers on paired lines. A number may have several signs.
* E: additionally, the same number always has the same sign. The unpaired sign is unrestricted in both models.

## Sharp endpoints

Yh counts equal labels h positions apart, without wrapping. In particular Y7 uses 19 pairs and Y8 uses 18. The difference of the two proportions has numerator Δ = 18 Y7 − 19 Y8 over 342. The table takes the minimum and maximum over all completions and, where applicable, all alignments. Different extrema may require different completions; these are not confidence intervals.

|Mask 29|Y7|Y8|Y15|Δ|
|---|---:|---:|---:|---:|
|A, no numeric model|4–17|4–15|4–11|−177 to 176|
|F, seven|4–13|4–8|4–9|−80 to 158|
|F, five|4–9|4–9|4–9|−99 to 86|
|E, seven|11–13|6–8|6–9|64 to 120|
|E, five|5–9|6–9|6–9|−63 to 48|

Under E, Y7=10 fits neither model. Under F, Y7≥10 still rules out the five-count. But the same positive-Δ triple (5,4,4) is possible under **both** F models, with t=9 for seven and t=26 after lines 9 and 16 for five. These need not be identical sign strings. Even with the extra equality in mask 31 both F models allow (6,5,5) at those placements; the E bounds are unchanged. A positive Δ alone cannot establish a seven-count, much less days of the week.

## Check

Contract all required equalities. Attach numeric tags and disallow equality between different tags. For each possible lag edge keep its original multiplicity. To enumerate the joint support, split into connected components using all eligible edges. Using disjoint sets of labels in different components preserves the three counts. Enumerate every tag-compatible equality partition in each component and add their attainable triples. For an individual linear maximum, only strictly positive edges need link components: separating a label across components loses no positive edge, and may remove negative ones. Apply this argument separately to each objective and its negative, then check the numerical models against the joint support. Δ is optimized directly, not by subtracting marginal extrema.

From this directory, offline with modern Node and the pinned C187 aggregate in the adjacent directory:

    node check.cjs --toys
    node check.cjs --full

The toys compare to direct partition enumeration (100 feasible cases with 2,418 completions; 62 contradictions). The full check reconstructs the two sets of 13 placements, matches C187, then calculates the bounds and overlap. Both paths were run in V8 using in-memory file inputs. Another implementation agreed on the three JSON lines: [mask,period,t,cuts] rows, [mask,mode,period,t,cuts,Y7 range,Y8 range,Y15 range,Δ range] rows and [mask,mode,positive-Δ triple shared] rows. Numerical rows are conditional only. No manuscript transcription, key or proposed solution is included.
