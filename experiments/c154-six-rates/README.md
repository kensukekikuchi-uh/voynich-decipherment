# C154-X | Can one artificial calendar produce all six rounded rates?

**Yes.** All six percentages can be met on one circle, not just on a collection of unrelated denominators. This is an existence test for artificial threshold sets. It does not establish a calendar reading, verify the sky, recover the source procedure or translate a manuscript.

## Setup

J. G. Molina, [f27r report, tables 1–3](https://voynichmanuscriptdecoded.com/research/f27r_Prospective_Harmonic_Transfer_Report.pdf). Continue the explicit two-window reconstruction of [C136-W](../c136-windows/), [C152-A](../c152-circles/) and [C153-N](../c153-nested/). The two windows [0,239) and [334,576) move together through every phase on an N-day circle, N at most 4,096. Days 213 and 387 are distinguished. Use three freely constructed, nested day sets T ⊆ R ⊆ V:

- T: days at least as tight as day 387. It contains 387 and misses window 1 in the original phase. B is the number of phases hitting T in window 2; J counts phases hitting T in either window.
- R: days at least as tight as day 213. It hits window 1 originally only on day 213; A counts phases hitting R there.
- V: days in the broad tolerance band. L, H and U count hits on V in window 1, window 2, and at least one respectively. We do not impose the number of individual dates in each window estimated in a separate astronomical calculation.

Rates (B,J,A,L,H,U) must round to (29.1,58.0,40.3,85.6,86.2,98.5)% with both endpoints admitted. I uses denominator N, O removes phase zero and one success from every count. P allows further T in window 2; U-mode disallows it. E-mode additionally disallows T in the gap [239,334). The letter U in a numeric row is a count, not the mode label.

|Convention|Mode|N left by necessary tests|Least N attained|Witness at N=1,095|Possible at N=1,096|
|---|---|---:|---:|---|---|
|I|P and U separately|1,372|1,026|yes|no|
|I|E|738|1,729|no|no|
|O|P and U separately|2,072|1,025|yes|no|
|O|E|1,411|1,658|no|no|

These minima agree with C153's three-rate minima. The other passing lengths are **not** generally certified possible. The two probes illustrate sensitivity to length, not choices attributed to the author.

## Proof and construction

Use C153's full ledger of admissible (N,B,J,c,A), where c counts runs of successful T phases in window 2. For V, a cyclic distance p between successive days creates max(p−239,0) failed starts of window 1 and max(p−242,0) of window 2. Let G=N−H, Δ=H−L, M=N−U, with zero phase restored. G is positive for the target rates. Each p>242 contributes 3 to Δ, hence at most min(G,⌊Δ/3⌋) such gaps exist. All p≥240 together consume at least 239 ceil(Δ/3)+G+Δ days. Since days 213 and 387 are both in V and separated by 174, this sum must fit into N−174. If only one gap can exceed 242, it gives at most max(G−334,0) simultaneous failures from its own two shifted holes (G≤N−337); the other first-window holes add at most Δ−3. These bounds supplement the C136 and C153 screens. The code checks their preconditions.

The constructor places a few large gaps, retains required dates through rotation, and fills short intervals. It is a search for witnesses, **not** exhaustive rejection by a heuristic. For every claimed minimum a witness attains the necessary bound. A direct phase-by-phase loop checks inclusion, original positions, all six counts and their rounding. Two implementations agreed on the screens and minima and checked each other's ten witnesses, despite differing date sets. For example, at N=1,095 under O, L may be 937 or 938 before omission and still round correctly.

## Replay

With both preceding sibling ledgers present, standard Python 3.10+, from this directory, no network or writes:

```
sha256sum -c SHA256SUMS
python3 -I -B six.py --toys
python3 -I -B six.py --aggregates
python3 -I -B six.py --exact
```

Toys check 5,840 small masks, 1,354 in-scope bounds and 11,680 placement tests. Aggregate mode checks every witness directly. Exact mode also regenerates C152/C153, screens and constructors.

`expected.jsonl` lines: (1) two C153 row SHA-256s; (2) necessary screens, by [I,O] then [P,U,E], [minimum N, length count, SHA of sorted lengths, 1095 and 1096 flags]; (3) attained minima followed by the same flags; (4) artificial [N,omission,mode,B,J,c,A,L,H,U,T,R,V] rows with mode 0/1/2 and sorted zero-based synthetic day lists. Compact ASCII JSON + LF. No observed day sequence, image, transcription, key or individual manuscript score is included.
