# C136-W | Rounding and whole-cycle constraints on f27r's reported rates
Source: J. G. Molina, [Prospective Harmonic Transfer Report](https://voynichmanuscriptdecoded.com/research/f27r_Prospective_Harmonic_Transfer_Report.pdf), 11 September 2026, tables 1–3. This is a count audit of published summary figures, **not** a rerun of a date-selection process, astronomical observations, or a reading of a page.

## Result
Suppose each mask is shifted by **every** phase of the same length-N circle with unit weights. The first three windows cannot have the published rates if N is 365 or 366; the last can. This statement holds both including shift 0 (I) and excluding it (O; denominator N−1). With O the last window permits N=366 but not 365. For example, a denominator 365 cannot round an integer count to 14.9%. More fundamentally the second 1390 mask has 242 starts and its best-hit rate is only 29.1%. With shift 0 it needs N at least 831, even with conservative rounding.

Minimum N / number of candidate N, searching from the number of starts to 4096 inclusive:

|Case|I|O|
|---|---:|---:|
|1390 W1|596 / 3359|591 / 3360|
|1390 W2|831 / 3243|828 / 3245|
|1410|296 / 3401|297 / 3400|
|1435|296 / 3557|297 / 3556|
|1390 joint C|839 / 3199|828 / 3199|
|1390 joint D|839 / 3199|828 / 3199|

These are **necessary**, not sufficient, conditions. The masks, their common date space if any, denominator, selection standards, and phase-zero convention are not established. Do not infer an error in the report, a significance value, or a calendar-year interpretation.

## Proof and file schema
For a fixed one of the best days, moving each of k distinct starts onto it gives k distinct shifts. Excluding phase zero drops at most one. Thus any-hit ≥ best-hit ≥ k−o, where o=0 or 1. For a reported t per thousand we require |2000 c−2 t (N−o)| ≤ N−o. This includes both rounding boundaries. C requires all six printed rates for 1390 and the union bounds on any-hit; the combined best threshold is not treated as a union of the two individual best thresholds. D also assumes a single success set and two contiguous windows. If its circular spacings are g, then f(k)=sum min(k,g) counts the successful starts, with 0 restored if omitted. Its increments are nonincreasing integers. For Δ=f(242)−f(239) this implies f(239)≥239 ceil(Δ/3); Δ≥3 if f(242)<N. Adding these necessary conditions does not further shrink the candidate sets.

Run `python3 -I -B audit.py` from this directory using Python 3.10+; no third-party packages, network or writes. The self-check enumerates 1013 nonempty binary circles of lengths 1–9, all corresponding contiguous widths, one-hit displacement counts for every nonempty mask and rounding checks. The one-line output file contains [I,O], each in the six-case order above. A row is [minimum N or −1, count, SHA-256 of sorted candidate N, acceptance flags for 365/366/730/731/1095/1096/1460/1461]. Hashes use compact ASCII JSON followed by LF. Independent code reproduced all 12 rows, including every list digest; common file SHA-256 67662858ab60e2a38c0cd4a9582a6dbb9b04c851104082ffcfaea6246e18ca2d.
