# C102 | How close to the start, and how much room on both sides?

**Finding.** An exact marker at every 主治 in the Wikisource text is *not ruled out* by the primary capacity tests below. Under a supplementary limit of 10–19 segments per full face and 1–19 on the last partial face, however, at least 11/16/6 assignments in ZL/IT/RF would have to violate the model. Omitting entry headings also changes the result: even without the per-face limit the shortfall is at least 14/17/11. These are bounds on a strict mechanical transcription model, not a translation test in general.

## Setup

The selected source is [Chinese Wikisource](https://zh.wikisource.org/wiki/%E7%A5%9E%E8%BE%B2%E6%9C%AC%E8%8D%89%E7%B6%93), revision 2490492, credited to Chinese Wikisource contributors ([terms](https://foundation.wikimedia.org/wiki/ToU); footer CC BY-SA 4.0), not an authenticated copy of the text used in [Stolfi's draft](https://www.ic.unicamp.br/~stolfi/EXPORT/projects/papers/voynich/2026-02-10-sps-is-sbj.pdf). See [C101](../c101-markers/README.md) for the extraction, [C100](../c100-cohort/README.md) for the three existing IVTFF transcriptions and line selection. Raw downloaded HTML differed between A and B: 140,636 bytes / 805fde74c3ab298bda2bd9d5ffa11f36a14b8110be103fb7991e7dee698d20d5 and 140,635 / 723aeccca3d734b41e0f2b3bdc262fc694051bfb299cd2fb529be75595070edf. The revision ID, heading and content checks, all extracted positions and previous aggregates agreed. No raw material, maps or per-position results are included.

The 359 entries may lose any 29 and be reordered arbitrarily. W1 includes the bold entry headings and W0 drops them. L and R use the left and right alternatives in brackets; 0 uses only P0 lines, A also includes Pc/Pr. Within each of 23 faces we retain whole lines and strip spaces and breaks. Read a segment of 1–7 consecutive lines as a single string. No segment may cross a face. No one else's paragraph boundaries or alignment are assumed. The 330 total and the 1–7 range are explicit hypotheses, not recovered annotations.

Z requires a marker for each 主, T only for each 主治. S is literal daiin; V allows daiin, dair and laiin, even using different variants within a single entry. Additional hits are allowed. In V and S an unknown # is one character and does not match part of a marker. U gives a segment containing # unlimited credit, an optimistic upper bound. The three transcriptions concern one manuscript, not three independent sources.

## A. First required marker only

Let x be the number of preceding Han characters, and suppose their total output length is at most wx. For each observed x threshold t, at least the number with 0 ≤ x ≤ t minus 29 must have an admissible first hit by wt. Compute the maximum count of disjoint intervals meeting that delay by standard earliest-finish selection. After choosing the earliest finish no later qualifying interval that could follow another first choice is lost. Here unused rows, incomplete layouts, reuse of the same source item and different choices for every t are all allowed. Widening w cannot increase the deficit. This test is deliberately weaker in layout than C101.

Primary W1 T L0 V: no shortfall at w=8 in any transcription; first observed zero at w=5, whereas w=4 leaves at least 24/32/22 exceptions. For literal S the deficits at 8 are 32/42/33 and do not disappear even by 64. A zero does not exhibit an assignment.

## B. All markers, both sides, full partition

Here we require 330 segments covering every line exactly once. N imposes no other count per face. P additionally requires 10–19 segments on each full face and 1–19 on f116r. We test all occurrences of T, not just its first. A source item's profile g lists the Han counts before, between and after its 主治 occurrences. If there are none it is simply [length]. Each other Han character independently emits between m and w letters, not necessarily the same letters, even on repetition. An empty gap always has length zero, including with infinite w.

A bit set of candidate entries is propagated between ordered marker matches within a segment. At step j, for each end position, keep all entries that reached it after j nonoverlapping markers; the next gap of a characters can span precisely m·a through w·a letters. Also check the suffix if all markers have been consumed. Since no other identity constraints are imposed, merging states at the same step and end is exact. V and U use the same table except that U admits all entries for a segment containing #.

For each of 25 prespecified groups separately, a segment earns one if *any* entry in the group fits, zero otherwise. A dynamic program maximizes this sum over all partitions, first by number of segments within each face, then by the total across faces. Every group needs at least its size minus 29 segments. We take the largest positive deficit, **not the sum**. This permits the same entry to supply every admissible segment of the group, and the layout to change across groups. The optimization is exact for the upper bound, not an exact simultaneous matching.

| W1, L0, V, 1–8 letters | ZL | IT | RF |
|---|---:|---:|---:|
| Required with first marker after at most 7 preceding Han | 272 | 272 | 272 |
| N maxima for this group | 277 | 272 | 282 |
| P maxima for this group | 261 | 256 | 266 |
| Largest shortfall, any group, N | 0 | 0 | 0 |
| Largest shortfall, any group, P | 11 | 16 | 6 |

For W0, the group with at most 5 preceding Han needs 281. N allows 267/264/270, P allows 262/258/265. For W1 V, allowing deletion (0–8) removes all these shortfalls. Keeping the lower bound 1 but widening to 16 or to infinity leaves only IT with a P deficit of 2. W1 U 1–8 gives 0/0/0 for N and 0/9/0 for P. Neither 8 nor any other assumed width is a historical measurement. These bounds do not validate a segmentation, a stable writing system or the proposed book.

## Verification and numerical format

Python 3.12, lxml 6.1.1; run from this directory. Supply authorized inputs locally: WS_HTML is the HTML and IVTFF_DIR contains the three fixed files listed in C100. The script performs no retrieval or writes. Use the files in order:

```bash
set -eo pipefail
sha256sum -c SHA256SUMS
python3 -I -B capacity.py "$WS_HTML" "$IVTFF_DIR" | cmp - <(cat expected-a.jsonl expected-b.jsonl)
```

Compact sorted-key ASCII JSON with LF, one line per stage; SHA-256. Each file has positions then aggregate results. A positions include the 12 line settings plus counts, maximum first position and first-position sequence hashes for the four source settings. A results: 36 interval-list hashes and 144 rows of [deficit vector, first zero width or −1, binding t/demand/capacity triple at 8 or empty, all-threshold hash]. Widths 1–16,24,32,64. B positions: A input hash and for each W variant [profile hash, number of distinct profiles, item counts by number of markers]. Each B result key is W0 or W1 + transcription + V or U + m + w (I for infinity). Values: [entry-candidate mask hash, per-group per-face maxima hash, 25 demand/N/P triples, maximum N deficit, maximum P deficit]. Groups: all, ≥1 marker, ≥2 markers, then marked items with prefix ≥4…10, prefix ≤4…10, suffix ≥10/20/30/40, suffix ≤10/20/30/40. −1 denotes impossible coverage, not a zero score.

The two implementations used separate algorithms and agreed on the signed outputs. Checks included exhaustive small interval selections, marker assignments and line partitions, unknowns and empty gaps, repeated markers, seven-line and face boundaries, per-face counts and unlimited-width behavior. The offline packaging uses the same computation with local inputs and digest assertions. Its syntax, synthetic tests and output commitments were checked, not a separate new end-to-end run on local files.
