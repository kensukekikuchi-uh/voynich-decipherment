# C104-A | Repeated context near an assumed marker

**Primary result: no deficit detected.** In a strict model for the first 主治 in each entry, test whether identical *two-character* contexts just before it could leave identical two-letter suffixes next to a marker. This count test does not eliminate such a rule. At three characters, a secondary test finds shortages of 23, 28 and 24 entries in ZL, IT and RF respectively. The more generous allowance for uncertain rows leaves 0, 20 and 15. Thus the latter does **not** give a finding robust across all three transcriptions and both treatments of uncertainty.

This tests a local consequence of a hypothesized correspondence, not a new independent source, alignment, transcription or translation. The source is the [Chinese Wikisource text](https://zh.wikisource.org/wiki/%E7%A5%9E%E8%BE%B2%E6%9C%AC%E8%8D%89%E7%B6%93), revision 2490492 (Chinese Wikisource contributors, footer CC BY-SA 4.0, [terms](https://foundation.wikimedia.org/wiki/ToU)). See [C101](../c101-markers/README.md) and [C100](../c100-cohort/README.md) for provenance, including [Stolfi's draft](https://www.ic.unicamp.br/~stolfi/EXPORT/projects/papers/voynich/2026-02-10-sps-is-sbj.pdf), and the required three IVTFF files. WS is a separate numerical comparator; the author's exact edition and paragraph choices have not been established. The WS HTML here was 140,636 bytes, SHA-256 805fde74c3ab298bda2bd9d5ffa11f36a14b8110be103fb7991e7dee698d20d5.

## Necessary condition

Use W1 (entry heading included). Only the first 主治 in each of the 359 entries matters. For each pair of widths (l,r), take exactly the l Han characters before that first marker and r after it as a class label. Exclude entries without that marker, with insufficient surrounding text, or with a second 主治 starting inside the right window. Sort class frequencies descending to give d.

On every face separately, use the joined line text from C100 with no paragraph cuts. V takes **all** occurrences of daiin, dair and laiin, even allowing incidental occurrences and any order. The three strings do not overlap one another or themselves. Take lm and rm letters to the left and right of each hit, excluding windows that extend beyond the face. Group the ordered left/right pairs and sort their frequencies descending to give c. V treats # as one common symbol, not a marker character. In U, give one more unrestricted slot for each line containing #. This is an optimistic upper bound if each entry occupies whole lines, lines cannot be shared, and a segment with uncertainty can account for at most one first marker. Keep any original credits on those lines too.

Assume a given source class can produce at most b different window pairs. Distinct classes may collide. Any i largest source classes need at least sum(d[:i]) − 29 retained occurrences, because 29 whole entries may be omitted. Their targets occupy at most ib window classes and have total capacity at most sum(c[:ib]). The largest positive deficit, or zero, is a lower bound on exceptions. U subtracts the uncertain-line allowance, clipping at zero. The maxima for different settings are not additive. Under deterministic nonempty per-character spelling with these required marker variants, m=1 and b=1 are necessary; the cases m=2 or 3 explicitly require more stable letters, not an inferred average. The b>1 tests allow multiple variants per entire class, not per character independently.

## Checks and scale

Primary line setting: P0 lines, left bracket alternative (L0). At l=2,r=0,m=1,b=1, WS has 319 eligible entries and 27 classes. The manuscript counts are 438/422/443 eligible windows in 66/63/66 classes. A zero lower bound is **not** a construction. For l=3 rather than 2, the diagnostic witness is:

| L0 | Number of leading source classes | Original entries in them | Required after omissions | Available windows at most | V deficit | U deficit |
|---|---:|---:|---:|---:|---:|---:|
| ZL | 15 | 250 | 221 | 198 | 23 | 0 |
| IT | 17 | 262 | 233 | 205 | 28 | 20 |
| RF | 17 | 262 | 233 | 209 | 24 | 15 |

Allowing two variants per whole class removes these particular shortfalls. Requiring a stable four-letter suffix for the two preceding Han, i.e. l=2,m=2,b=1, leaves 146/149/145 exceptions even before checking a segmentation; U leaves 85/141/136. Neither setting changes the primary result. Different marker spellings, fewer surviving entries, changed grapheme handling, omissions or a context-dependent encipherment change what is being tested.

## Offline verification

From this directory, Python 3.12 with lxml 6.1.1. No network calls or file writes:

```bash
set -eo pipefail
sha256sum -c SHA256SUMS
python3 -I -B contexts.py "$WS_HTML" "$IVTFF_DIR" | cmp - expected.jsonl
```

Line 1: C102-A position digest, ten source rows [n,class count,sequence digest,frequency digest], and twelve manuscript rows [line count,uncertain-line count,marker count,marker-list digest]. Line 2: digest of the complete numeric audit and twelve rows [row digest, deficit pairs, eligible primary count and classes, diagnostic witness]. The deficit pairs are indexed by (l,r) in [(1,0),(2,0),(3,0),(4,0),(0,1),(0,2),(0,3),(0,4),(1,1),(2,2)], m=1,2,3 and b=1,2,3,4. Witnesses give [V deficit,U deficit,first maximizing i,source count,capacity]. SHA-256 on compact ASCII sorted-key JSON + LF. The full audit contains 360 cells with 1,440 V/U comparisons. Its 169,512 bytes were reconstructed and matched between independent implementations. The compact proof omits individual strings, mappings and position-level decisions. Offline checks covered syntax, synthetic exact assignments and reserialization of all twelve frozen rows, not a new full local extraction.
