# C160-F | Year limits and a 70-day schedule reproduce all ten f27r control rates

**All ten published percentages reappear under a single rule.** Begin on 1 January and retain only dates on which a 70-day run, counting the start as day one, finishes by the end of the covered years. The shortest blocks of complete Julian calendar years that enclose the proposed start windows are 1389–1391 for the two windows labelled 1390, and the individual years 1410 and 1435 for the other two. This leaves 1,095−69 = **1,026** and 365−69 = **296** possible start dates, respectively.

The denominator rule is a reconstruction, **not** a statement about what the author did. It was proposed *after* seeing the smallest compatible lengths in [C136-W](../c136-windows/) and the single length admitting six matches in [C155-E](../c155-sky/). The present question fixes the calendar origins and tests the remaining years rather than selecting each best-fitting offset. This is an arithmetic and sky check, not a recovery of the source's 31 manuscript-side constraints.

## Results

Reference: J. G. Molina, [f27r Prospective Harmonic Transfer Report](https://voynichmanuscriptdecoded.com/research/f27r_Prospective_Harmonic_Transfer_Report.pdf), §1 (duration) and tables 1–3 (window sizes, dates, preserved controls). As in [C136-E2](../c136-ephemeris/), the first window is **inferred** as 239 successive starts ending on 15 April 1390. The source notes one more day on a different ledger. The other windows are 20 July 1390–18 March 1391, 3 March–15 April 1410, and 3 January–25 September 1435. For the four individual windows the named best dates are 21 March, 11 September, 11 April and 15 June in their respective years.

|Window|Start count|Phases|Within 0.5°|At least as close as the reference|
|---|---:|---:|---:|---:|
|1390 first|239|1,026|878 (85.6%)|413 (40.3%)|
|1390 second|242|1,026|884 (86.2%)|299 (29.1%)|
|1390 either|481|1,026|1,011 (98.5%)|595 (58.0%)|
|1410|44|296|133 (44.9%)|44 (14.9%)|
|1435|266|296|296 (100.0%)|266 (89.9%)|

Shift the start mask circularly by every possible offset including zero. The two 1390 masks always move together. A hit is existential: at least one start in the shifted mask qualifies. The **either** row takes their union; for the stricter column its threshold is the smaller of the two named errors, applied to both windows. It is not a count of shifts where *both* windows meet their own standards.

Evaluate the folded geocentric Mars–Sun longitude difference at 00:00 UT on each Julian date. Error is the absolute distance to the nearest of 60°, 90°, 120° or 180°, rounded to integer nanodegrees for reproducible comparisons only. Within each series use that series' own error on each named date. These are unique minima in their windows in both series. Each count c out of N agrees with a printed rate t/1,000 if |2000c−2tN| ≤ N.

## Sensitivity, evidence and limits

|Days that must fit|Matching rates, phase zero included / omitted (out of 10)|
|---|---:|
|69|2 / 1|
|70|10 / 5|
|71|5 / 6|
|1 (no clipping)|1 / 1|

Omission removes the actual indicator for zero as well as one phase. Both the approximate apparent calculation and the simultaneous geometric comparison agree, even in their full sequences of hit indicators for all twenty rows. They share a source theory and use closely related inputs. The table does not exclude untested ways to obtain the same rounded rates.

This reuses the [C136-E2](../c136-ephemeris/) conventions and credits for **IMCCE, Observatoire de Paris** [VSOP87E](https://ftp.imcce.fr/pub/ephem/planets/vsop87/), [conditions](https://www.imcce.fr/mentions-legales), Bretagnon & Francou (1988), [A&A 202, 309–315](https://articles.adsabs.harvard.edu/pdf/1988A%26A...202..309B), and [NASA GSFC ΔT polynomials](https://eclipse.gsfc.nasa.gov/SEcat5/deltatpoly.html). It is not an exact Swiss Ephemeris / Moshier recomputation. No planet, year, glyph, translation or rule for admitting a start was inferred from a manuscript image.

First verify the same four source byte digests, 90 reference coordinates and C136's four observations. Compute all 1,825 daily values in each series twice in opposite orders. A circular binary-mask counter and an independently implemented doubled-prefix counter received the **same** computed series. Both matched on all 40 rows, including the 30,050 phase codes committed by their digests. Registration SHA-256: 8d2c0abbc79c1a12e66a0d17579d29e2778d42121956303eacb50c644b0b680e. Result line SHA-256: ad9f144b4e8c9f6fed95a8648bd108947d746a7f5d29da820c9e91690c6f5ce2.

## Replay

From this directory with Python 3.10+ standard library. The last mode needs the caller's own matching local IMCCE files (vsop87.chk, VSOP87E.ear, VSOP87E.mar, VSOP87E.sun). No network or writes by these commands.

```sh
sha256sum -c SHA256SUMS
python3 -I -B calendar70.py --toys
python3 -I -B calendar70.py --aggregates
python3 -I -B calendar70.py INPUT_DIR
```

Toy mode includes 945 layouts and 14,175 phases; the first two modes were rerun on the export. The original full computation used in-memory data, not the local-file adapter. Platform math differences can affect last-bit digests.

The three JSON lines contain the old observation receipt, the daily array digests for the three calendar blocks, and results for the apparent and geometric series, each in duration order 69/70/71/1 and table order above. A row is [N, first index from 0, start count, named threshold, unshifted minimum, multiplicity, local broad-day count, full-circle broad and tight day counts, broad and tight hit-phase counts, digest of the phase codes, rounding flags including and omitting zero]. A hit code or flag uses 1 for broad and 2 for tight, added if both. Digests use compact ASCII JSON plus LF. No coefficients, daily ephemerides or manuscript material are included.
