# C161-J | Hitting all four f27r windows is not the same as hitting either 1390 window

**Under the reconstructed calendar, 79 of 1,026 offsets put the two 1390 windows at least as close as their respective named dates.** This fraction (7.70%) is not the 58.0% in the source table. That row tests *either* window using the **same, tighter** standard. Requiring *both* under that same tighter standard gives **zero**. These are different questions, not competing estimates of one probability.

Source: J. G. Molina, [f27r Prospective Harmonic Transfer Report](https://voynichmanuscriptdecoded.com/research/f27r_Prospective_Harmonic_Transfer_Report.pdf), tables 1–3. This follow-up is our own question. It uses only [C160-F](../c160-calendar70/) aggregates for the fitted 70-day rule and does not ascribe a four-window claim, denominator choice or phase model to the author. It is not a prospective test, an estimate of discovery odds, or evidence that MS 408 encodes the dates.

## How the counts follow

Use zero-based indices relative to 1 January 1389, 1410 and 1435 (Julian). Shift both 1390 windows together by the same circular offset. Offsets include zero. A window qualifies if **at least one** of its shifted days meets the threshold. Calculate the named error within each of the two C160 sky series. All the relevant counts agree across them.

* **Broad**: error at most 0.5°. By inclusion-exclusion the number of offsets hitting both 1390 windows is 878 + 884 − 1,011 = **751**.
* **Named**: for 1390 the first window [231,469] has reference day 444, and the second [565,806] has the tighter reference day 618. These are each unique minima in their respective unshifted windows. There are three qualifying days for the first threshold and two for the second in the entire calendar. The remaining day must be outside both windows. Of all such days only index 561 (16 July 1390) reproduces the three phase counts 413, 299 and 595 together. The second window alone admits 299 offsets, the union of two 242-day intervals. Their difference in start positions must be 57 days. The other possible day, 618 + 57, lies inside the second window, so is excluded.
* The first window's three intervals of offsets cover [−25,387]; the second's two cover [−245,53]. Their intersection covers **[−25,53]**, 79 integers. As a separate check, with the **second** threshold applied to both, the first window covers 239 + 57 = 296 offsets. The second covers 299, and the union is 595. Their intersection is empty.
* For the later calendars, only the named day qualifies for the named threshold. The 1410 window admits [−4,39], and the 1435 window [−102,163], modulo 296.

## What depends on the model

|Event|1390 both|1410|1435|All four, independent offsets by calendar|
|---|---:|---:|---:|---:|
|Broad|751/1,026|133/296|296/296|29,565,368 / 89,894,016 (32.889%)|
|Named|79/1,026|44/296|266/296|924,616 / 89,894,016 (1.029%)|

In that model the named fraction *conditional on all four broad hits* is 924,616 / 29,565,368 (3.127%). Incorrectly giving the two 1390 windows separate independent offsets instead would give 1.567% unconditionally for the named case. If all three calendars move by the same number of days, the named fraction is 1,738 / 151,848 (1.145%); the two later intervals share all 44 offsets of the shorter one, evenly split between parities. There are 22 compatible offsets per successful 1390 residue because gcd(1026,296) is 2. A direct enumeration of the common cycle verifies the count.

If individual calendar offsets are uniform but their dependence is unspecified, the sharp intersection bounds on the common grid of size 151,848 are 27,529 to 68,229 for broad and 0 to 11,692 for named. They follow from the three marginal counts by the Fréchet bounds. No dependence model is established from the manuscript.

### Threshold caveat (after the registered calculation)

A rank comparison **in each sky series** is not an absolute decimal replication of the published orbs. For example, the 1410 and 1435 errors in [C136-E2](../c136-ephemeris/) exceed the published 0.035879797° and 0.065682701° in both independent-theory evaluations. Since each reference day is the *only* day on its C160 circle at least that close by the within-series rule, replacing the threshold by the corresponding smaller published number leaves **no** qualifying day on either circle. This only illustrates why the numerical convention matters. It is not a test of the source's own ephemeris.

## Replay

Standard Python 3.10+, working here. No network or writes. The last mode reads the sibling C160 result ledger and checks its full digest; no ephemeris files are used.

```sh
sha256sum -c SHA256SUMS
python3 -I -B phases.py --toys
python3 -I -B phases.py --aggregates
python3 -I -B phases.py --exact
```

Toy checks cover 544 two-window layouts, 180 common cycles and 440 sets of marginals. The three export modes were checked with the same ledger bytes supplied in memory. Separate implementations on the same C160 ledger agreed byte for byte. Registration SHA-256 e0019384a31bdb2caa89f5048ffb5c124911a2707fedfae7a0bbc11d0dbda450; common line SHA-256 1d0e3b7b9768c01f9c871db39ed3211a771466d94ef7dbbea3abde94e62d98e4.

The single line is [calendar sizes, feasible extra-day count, 1390 named intersection size, its phase digest, two later phase digests, broad, named, conditional pair, common-step pair]. Each event row holds [first, second, both, 1410, 1435, by-calendar pair, separate-window reference pair, lower/upper/common denominator]. Pairs are unreduced. Digest input is the sorted nonnegative offset array as compact JSON plus LF.
