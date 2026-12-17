# C152-A | Can a common circle produce the two reported best-day rates?

**Sometimes, but the 1390 geometry rules out further cycle lengths.** With phase zero included, 1,394 of the 3,199 lengths surviving the earlier count filters can accommodate the two selected rates together; requiring the second window's best day to be unique leaves 1,375. This says nothing about whether the surviving abstract calendars contain the actual astronomical events.

## Question and data

Source: J. G. Molina, [Prospective Harmonic Transfer Report](https://voynichmanuscriptdecoded.com/research/f27r_Prospective_Harmonic_Transfer_Report.pdf), tables 1–3, through the existing [rate ledger](../c136-windows/) and [date checks](../c136-ephemeris/). The first 239 consecutive dates ending 1390-04-15 are a **reconstruction**, not a confirmed mask. Window 2 begins 1390-07-20 and lasts 242 days. In half-open day offsets use [0,239) and [334,576); the second named best, September 11, is offset 53 within its window. Both windows shift together on one hypothetical N-day circle. No new ephemeris, text or image was used.

Assume a common event criterion: dates as good as the **second**, stricter reported best. Force that day to be in the unknown set T and exclude every date of the first window from T, since its reported best is worse. P allows ties in the second window; U specifies just the named day there. Let B count shifts where the second window covers a day in T; J where either window does. Include phase zero in both counts. I tests reported rates 29.1% and 58.0% against B/N and J/N. O uses (B−1)/(N−1) and (J−1)/(N−1). Rounding includes both endpoints. The other rates constrain N as in C136-W row D, **not** the same constructed T. In particular we do not add the first window's 40.3% best-day rate, which uses a different criterion.

|Phase convention|Ties|Minimum N|Possible N|Possible (N,B,J)|
|---|---|---:|---:|---:|
|I|P|916|1,394|2,150|
|I|U|1,016|1,375|2,131|
|O|P|828|2,136|4,634|
|O|U|828|2,080|4,578|

The scan covers 242 through 4,096. For instance N=1,095 works for all four choices, but 1,096, 1,460 and 1,461 work for none. Feasibility need not be monotone in N. Do not infer a historical period, a true p-value, or an error in the published work.

## Exact argument within the scanned range

For each N, enumerate compatible integer B,J. The second window's successful shifts are c separate runs of lengths qᵢ ≥ 242 summing to B. There is at least one failing phase. Write d = 2B − J. A run [s,s+q) can contribute at most [s+337,s+q+334) to the first window's successes, so

    d ≥ 3c + Σ max(0, qᵢ−337) ≥ 3c + max(0, B−337c).

After this necessary test all remaining tuples satisfy the guards in `geometry`. In particular d≤16 (also follows from rounding), so q≤350. Each run's defining dates span q−242 days, less than 239. Their extreme dates alone therefore fill the two success intervals completely; there are no intervening holes. When c=1 the opposite side cannot wrap into a further overlap, hence d must equal 3+max(0,B−337).

The run containing phase zero can have length 242. If it has greater length, no date later than the named day can be in the same run without also being inside window 2: at most 108 days later is still inside. Under U, the named day must therefore be the last date of this run and the earliest must be at least 54 days earlier. Thus for U the length must be 242 or at least 296. This refers only to the second window at phase zero.

To construct a witness, fix the length of this first run. Balance all remaining lengths to minimize the sum of excesses over 337. If c≥2 and the bound allows a residual x, use a failing gap of length 334−x after the first run; every other gap is at least 334. This fits because N−B≥334c. It creates exactly x further overlap with the second run; the guards exclude any further run overlap. Use each run's two extreme dates (one if identical). Put the first run's last date at the designated day. The other endpoint fits the tie rule, and window 1 stays empty. The code directly reconstructs the two circular coverage masks and checks all accepted (N,B,J,c) witnesses. These are abstract event sets, **not** calculations of locations of Mars.

## Verification

Run in this directory with standard Python 3.10+; no downloads, external packages or writes:

```
sha256sum -c SHA256SUMS
python3 -I -B circles.py --toys
python3 -I -B circles.py --aggregates
python3 -I -B circles.py --exact
```

Tests compare 30,620 miniature date sets to direct shifts and 1,910 in-scope parameter cases to exhaustive existence. The exact path recomputes the old D lists and their hashes before counting. `expected.jsonl` contains (1) the earlier D rows in I,O order and (2) the new ledger in I,O order. Each new row gives [D count, number of (N,B,J) checked, P, U]. Each mode gives [minimum N, N count, triple count, quadruple count, sorted N hash, sorted [N,B,J,c] hash, probe flags in PROBES order, [c,count] pairs]. Hashes use SHA-256 of compact ASCII JSON with LF. Only aggregates and hashes are included. A separately implemented check matched both ledger rows byte-for-byte.
