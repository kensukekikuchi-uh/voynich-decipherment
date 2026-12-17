# C153-N | Nest the thresholds and place both reported best days

**Requiring the first window's best-day rate pushes the smallest possible circle past 1,000 days.** Under the specific whole-cycle model below, including phase zero needs at least 1,026 days, excluding phase zero needs 1,025 (denominator 1,024). These minima are attained by abstract date sets. No particular cycle is attributed to the source.

## What is now simultaneous?

Use only the previously reported numbers in [C136-W](../c136-windows/) and the calendar reconstruction in [C136-E2](../c136-ephemeris/), derived from J. G. Molina's [f27r report, tables 1–3](https://voynichmanuscriptdecoded.com/research/f27r_Prospective_Harmonic_Transfer_Report.pdf). As in [C152-A](../c152-circles/), windows [0,239), [334,576) on one common circle include March 21 and September 11 of 1390 (Julian), days 213 and 387 respectively. The reconstruction of the first window remains an assumption.

The second day's reported error was smaller. Let T mark days at least that good; R includes T and marks all days at least as good as the first day's error. Require R to contain only day 213 within window 1. Require T absent there and present at day 387. P allows other T days within window 2. U does not. E adds to U the assumption of no T day **between** the two windows. Shift both windows together, counting all phases.

* Three rates are now constraints on the **same nested sets**. B measures T in window 2 (29.1%); J measures T in at least one of the two windows (58.0%); A measures R in window 1 (40.3%).
* The three ordinary hit rates still constrain the denominator through C136-W D, not the constructed dates. No astronomical, textual or glyph data were added.
* Scan lengths 242 through 4,096. I includes phase 0. O removes its guaranteed hit from each count and removes one from the denominator. Nearest tenth of a percentage point with both edges admitted.

|Convention|Mode|Minimum length|Lengths possible|Distinct (N,B,J,c,A)|
|---|---|---:|---:|---:|
|I|P and U separately|1,026|1,372|6,664|
|I|E|1,729|738|3,258|
|O|P and U separately|1,025|2,073|14,321|
|O|E|1,658|1,411|8,347|

P and U have identical passing tuples, not just the same count. N=1,095 survives P and U but fails E. In particular, with a unique best within window 2 this cycle would require another date at least that good in the 95-day gap. These are implications of a model, not evidence that such a date occurred or that the author used this cycle.

## Why the third rate is restrictive

Retain c, the number of runs in the second window's T-success phases. By C152 each run of length q has defining dates spanning q−242 days, so its corresponding contribution to the first window is a continuous run shorter by three. The baseline count for the first window against T is B−3c. In the run containing the reported day 387, write r for how many days its earliest event precedes 387. The first window's corresponding shift interval starts at 149−r. The preceding run cannot reach the shifts [−25,214) covered by day 213: otherwise the union count would be too small (bound below).

Adding day 213 therefore gains 174−r phases. For each feasible q, placing the reported date last maximizes r at q−242 and minimizes A. Under U the allowable spans are 0 or ≥54; under E only 0. The construction and checks in C152 realize each allowed endpoint. From this minimum, adding consecutive dates immediately after day 387 to R gains at most one phase per date, eventually covering every shift without adding another date inside window 1. Thus every larger integral count up to N is possible.

For clarity on the preceding interval, let g be the gap immediately before the run containing phase 0. If g < 334, the preceding first-window interval ends 334−g shifts into the next second-window interval. If their starts are inverted, it still overlaps by at least 242−95 = 147 shifts, exceeding the permitted total loss 2B−J ≤16. Otherwise it overlaps by at least min(334−g,242). Thus 334−g ≤16, and the preceding contribution ends no later than −188+16 = −172. Earlier intervals end no later. The code checks a sharper residual bound, subtracting 3c of unavoidable loss.

## Replay

From this directory with the sibling C152 ledger present, standard Python 3.10+, no network or writes:

```
sha256sum -c SHA256SUMS
python3 -I -B nested.py --toys
python3 -I -B nested.py --aggregates
python3 -I -B nested.py --exact
```

The exact path re-creates C136-W D and every row of C152 before the new count. Tests cover 1,923 miniature parameter cases, including 258 in-scope date masks, and 1,815 direct completion checks. The two output rows matched a separate implementation byte-for-byte.

`expected.jsonl` first commits to both previous rows. The new result is indexed [I,O] then [P,U,E]. Entries: pre-A counts of N and of (N,B,J,c), digest of sorted [N,B,J,c,minimum A], least N, counts of N / quadruples / quintuples after imposing A, sorted surviving-length and quintuple digests, PROBES flags, then minimum and maximum required increment over B−3c before the A-rate filter. SHA-256 of compact ASCII JSON plus LF. No actual or constructed date sequence is provided.
