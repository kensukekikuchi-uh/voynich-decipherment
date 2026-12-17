# C156-I | What the matching cycle forces between the two windows

**July 16, 1390 (Julian)** is forced as the other date as tight as September 11, conditional on the model and astronomical summaries in [C155-E](../c155-sky/). The date was not read from f27r, and this calculation is **not** another independent observation of the sky. No ephemeris was reread. The argument assigns a previously computed minimum to a date by inversion.

Use [J. G. Molina, f27r report, tables 1–3](https://voynichmanuscriptdecoded.com/research/f27r_Prospective_Harmonic_Transfer_Report.pdf) only through the previous rate summaries. Keep both reconstructed masks [0,239) and [334,576), all phases including zero, N=1,026, and both clocks and error criteria of C155. In particular, the first mask remains hypothetical. C155 found compatible placements, not evidence that this N was used. The six rounded rates uniquely specify B,J,A,L,H,U = **299, 595, 413, 878, 884, 1,011** at this N.

## Tight dates

T is the set at least as close as day 387 (September 11). R uses the looser day 213 (March 21) threshold. C155 found unique minima in each original window and exactly one T date in the 95-day gap.

1. Each T date covers 242 consecutive window-2 phases. Two components would cover at least 484, so B=299 forces just one component. Its defining dates occupy an arc of span 57. The arc cannot extend past day 387: all later dates within 57 days are still in window 2, contradicting uniqueness there. Thus it begins on day **330**, four days before the second window opens. Only those two dates are possible: no other T is permitted in window 2 and the gap has just one. J follows: 299+296=595, with the corresponding two windows' phase sets disjoint. In particular, the C155 gap minima, approximately 0.00937° and 0.01169°, belong to that same day under these assumptions.
2. The three required R dates 213, 330, 387 already span 174 days without any intervening gap wider than 239. They cover 239+174=413 first-window phases. A allows no more. An extra R date must be in [213,387], and among days in the first window only 213 is allowed. Every subset of {213} ∪ [239,387] containing the three required dates is therefore feasible for the **three best rates**, ignoring the broad rates and any unobserved constraints of a real ephemeris. Cardinality 3…150. This is not a count of actual astronomical hits.

## Where a cut could lie

In the C155 calendar [−l,1026−l), 0≤l≤450. Given one successful BJA placement, the preceding argument fixes the core requirements. BJA remains valid exactly while **no further R date** enters on either exterior side. Increasing l only adds dates on the left and removes them on the right. Hence qualifying l form an interval. The result of 293 such l implies there are 159 geometrical possibilities for its first index. Every such interval contains l=158…292, a 135-element common core. The intersection of the calendars across all of these possible intervals and all their l is the original 576 days, of which at least 426 are not R. The 73 placements meeting **all six** rates need not be an interval. No individual actual cut was recovered.

## Broad dates alone

Now ignore the tight-date requirements, positions and counts in the original windows. Mark V dates within 0.5°. Each cyclic gap p generates max(0,p−239) misses of window 1 and max(0,p−242) misses of window 2. There are 148 and 142 misses, respectively, including 15 joint misses.

- A gap longer than 242 contributes three to the difference 6. There can only be one or two such gaps. With one, its own two miss intervals are disjoint (shift 334, lengths 145 and 142); the other gaps contribute at most three. This cannot yield 15. Therefore there are **two**, and none of length 240–242.
- Write these as 242+x and 242+y; x+y=142. Their intervening shorter gaps occupy u and v days, u+v=400. Orient so u≤v. In the forward orientation the first-window hole [0,x+3) meets a shifted second-window hole [x+u−92,x+u−92+y). The reverse orientation has no overlap because v≥200. Thus the total is max(0,min(x+3,y,95−u,50+u)).
- Equality to 15 requires 0≤u≤80, 12≤x≤127 and at least one of u=80, x=12 or x=127. The equal-distance case is excluded. Exactly **276 profiles** [x,y,u,v] remain: 116 at u=80 and two for each smaller u. Every profile can be realized in this relaxed problem by filling all intervening spaces with marked dates. This does not establish 276 simultaneous astronomical solutions.

## Reproduce

From here with the sibling C155 ledger in place, standard Python 3.10+, no network or writes:

```
sha256sum -c SHA256SUMS
python3 -I -B inverse.py --toys
python3 -I -B inverse.py --aggregates
python3 -I -B inverse.py --exact
```

Toys enumerate 12,171 short mask comparisons and 30 in-scope arc cases. An initial toy showed why the remaining width after the named date must be checked before inferring the arc endpoint. The final check includes that guard before the main count. Exact mode verifies the short-arc construction, all optional R additions, all cut intervals and the large-gap profiles as bit masks. A separate implementation returned an identical aggregate line.

`expected.jsonl` contains [six counts, T, R, cuts, gaps]. T and R start with minimum and maximum cardinality and required dates; T ends with the size of the possible union, R with its sorted SHA. Cuts give possible first indices, mandatory count and endpoints, common days excluded from R. Gaps give numbers over 242 and from 240 to 242, profile count, u range, count at maximum u, and sorted tuple digest. SHA-256 over compact ASCII JSON plus LF. No daily sky arrays or photographs.
