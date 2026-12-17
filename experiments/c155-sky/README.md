# C155-E | Six f27r rates on astronomical rather than freely marked days

**One length, 1,026 days, works with phase zero included.** There are 451 ways to locate this span around the two reconstructed windows. In each of two sky calculations 73 placements reproduce all six printed rates together. With phase zero omitted there are none among the 6,200,481 (length, placement) choices. This is conditional compatibility, **not** recovery of a procedure from a manuscript. Neither the two sets of 73 placements nor their equality were recorded.

Source: J. G. Molina, [f27r prospective report, tables 1–3](https://voynichmanuscriptdecoded.com/research/f27r_Prospective_Harmonic_Transfer_Report.pdf). The calculations reuse the figures in [C136-W](../c136-windows/) and the assumptions in [C136-E2](../c136-ephemeris/), not a re-transcription. The earlier [C154-X](../c154-six-rates/) used completely free day sets. It showed that the minimum length under inclusion could equal 1,026. It did not require that actual celestial estimates produce those sets.

## Specific experiment

Use civil Julian dates, 00:00 UT. Day 0 is 238 days before April 15, 1390. **The first mask [0,239) is reconstructed from its reported end and size**, not a verified schedule. The second mask is [334,576). March 21 and September 11 are days 213 and 387 respectively. For each length N=576…4,096 and offset l=0…N−576, retain days [−l,N−l), then move both masks through every phase of this same ring. Changing l can change which actual dates are included, not merely where the ring is numbered.

Each day counts by its error in folded Earth-relative Mars–Sun longitude from the nearest of 60°, 90°, 120°, 180°. To make comparisons reproducible the code rounds this error to integer nanodegrees; this is a computational unit, **not** an accuracy claim. Within each series the thresholds use that series' own errors, not copied orbs from a different ephemeris. For both calculations the two named dates are unique minima in their respective windows.

|Mask(s)|Day threshold|Label|Printed %|Hit phases at 1,026, I|
|---|---|---|---:|---:|
|2|as good as 387|B|29.1|299|
|either|as good as 387|J|58.0|595|
|1|as good as 213|A|40.3|413|
|1|≤0.5°|L|85.6|878|
|2|≤0.5°|H|86.2|884|
|either|≤0.5°|U|98.5|1,011|

Each qualifying phase contributes once. The joint best test J uses the tighter threshold in **both** windows. I takes all N phases. O removes the unshifted hit and one trial. For a printed rate t/1,000, accept |2,000(K−o)−2t(N−o)| ≤ N−o; o is zero for I, one for O. No Monte Carlo, irregularly sampled, weighted, differently wrapped or partial shifts are tested.

### Passing lengths / passing placements across lengths

|Criterion|Apparent I|Apparent O|Geometric I|Geometric O|
|---|---:|---:|---:|---:|
|B|56 / 33,887|54 / 32,956|87 / 40,336|85 / 39,411|
|B and J|2 / 942|11 / 7,576|6 / 4,114|16 / 9,162|
|B, J, A|1 / 293|0 / 0|1 / 293|0 / 0|
|L and H|5 / 192|3 / 75|5 / 192|3 / 75|
|L, H, U|1 / 73|0 / 0|1 / 73|0 / 0|
|All six|1 / 73|0 / 0|1 / 73|0 / 0|

A diagnostic length of 1,095 fails even B for all 520 placements. Both I and O would require B=319 after restoring zero. Each tight day generates 242 consecutive hit phases, so 319 requires a single component spanning 77 days between its first and last tight dates. Day 387 is tight; from 387 through 387+77 all dates are still inside window 2, where no other day is as good. Therefore day 387 must be last and day 310 (June 26) first. Its error is about 6.44°, much larger than the threshold (≈0.0365° apparent or 0.0414° geometric). These estimates do find one day as tight as 387 in the 95-day gap, just not on that required date. No particular alternative calendar length is ascribed to the author.

## Implementation and independence

Credit: **IMCCE, Observatoire de Paris**, [VSOP87 data and documentation](https://ftp.imcce.fr/pub/ephem/planets/vsop87/), [conditions](https://www.imcce.fr/mentions-legales), Bretagnon & Francou (1988), [A&A 202, 309–315](https://articles.adsabs.harvard.edu/pdf/1988A%26A...202..309B), and [NASA GSFC ΔT polynomials](https://eclipse.gsfc.nasa.gov/SEcat5/deltatpoly.html). See C136-E2 for the barycentric VSOP87E J2000 calculation. Primary estimates include iterated light time and an approximate velocity correction; the diagnostic uses simultaneous geometric positions. This is not a replication of Swiss Ephemeris / Moshier apparent-of-date positions.

The four byte signatures, 90 reference coordinates and prior four event summaries were checked first. Compute all 7,616 dates twice in opposite order, with the Julian leap day in 1400, and require the same integer arrays and digests. The main counter ORs success masks between offsets where dates enter or leave the ring. A separate implementation updates failure intervals between consecutive qualifying dates. Both received the **same computed inputs**; the independence is in phase counting, not two independent ephemerides or readings. Both agreed exactly on all aggregate rows and on the digests of offset counts by length. The search and retained summaries do not test whether the printed rates were estimated from the same set of days.

## Replay

Standard Python 3.10+ from this directory. No network access or writes by the program. Final command needs your own authorized copies of `vsop87.chk`, `VSOP87E.ear`, `VSOP87E.mar`, `VSOP87E.sun` matching the lengths and hashes in the code. Last-bit differences in platform math may affect the daily digests. No raw data, coefficients, coordinates or day arrays are redistributed.

```
sha256sum -c SHA256SUMS
python3 -I -B sky.py --toys
python3 -I -B sky.py --aggregates
python3 -I -B sky.py INPUT_DIR
```

The geometric and rounding checks include 8,934 miniature placements representing 241,092 phases. Aggregate mode verifies consistency and integer requirements, not the sky data. The full calculation was performed in memory; the local-file adapter was not rerun against new downloads.

`expected.jsonl` lines: (1) C136-E2 position receipt [band digest, reference count, ceil(maximum discrepancy in 10⁻¹² au)], old result digest; (2) digests of the ordered apparent and geometric integer error arrays; (3) two series, each [local, [I,O]]. Local is [errors on 213 and 387, each window's minimum, their multiplicities, gap minimum, gap count ≤ error on 387, error on 310, its qualification flag, B lists for 1095 I and O]. For each convention the six result rows follow the preceding table, each [number of lengths, number of placements, least length or −1, digest of 3,521 placement counts in order, number at 1,095]. SHA-256 on compact sorted-key ASCII JSON + LF.
