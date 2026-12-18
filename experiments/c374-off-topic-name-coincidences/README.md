# C374–C377: five of six two-label comparisons fit an unrelated shortlist; no three fit

**Two labels can look convincing against a reference list from another genre that is not verified as the true one.** In this deliberately off-topic control, five of the six pairs of short f75r L entries fit some pair of Latin Macer chapter names under one systematic symbol relabeling with free rearrangement within each word. None of the tested triples, and none of the four entries together, have a compatible exact shared mapping. These are tests of structural coincidence, not plant or label readings.

## Fix the inputs first

Take only the four legacy [f75r](https://voynich.nu/q13/f075r_tr.txt) complete single-word L entries admitted under the C357 bang-padding rule which are written identically by H and V at the same historical L number. Use a whole label word, terminal equals, reject multiword entries instead of deleting their dots, and exclude percentages, unreadable or otherwise unclean words; do not guess a glyph. The numbered historical L group is not mapped to independently named figures or to actual label referents.

Use the same pinned [Macer chapter names](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer_complete.json), normalized as C346, with 76 distinct single-word names from 77 titles. This is **deliberately unrelated** reference wording: we make no claim that a Latin herbal chapter is what one of these short f75r entries names. As a controlled way to form options, admit only candidate names with the same anonymous counts of distinct letters as the matching L item under arbitrary within-word rearrangement. Give each selected L a different reference word. No actual spelling or label referent is used to pick a candidate.

## One label at a time vs a common map

Three of the four L entries each admit four candidate names locally; the fourth admits two. This gives 128 products before removing repeated assigned names. To test a global injection, match the multisets of each character's vector of counts across the correspondingly ordered words. This comparison preserves literal word lengths but not the order of letters inside each word. It permits one globally shared mapping, not a separate map per word.

| Test | Distinct assignments over all fixed subsets | Exact assignments compatible with one shared map |
| --- | ---: | ---: |
| All 6 two-label subsets (C377) | 60 | 16, spread over 5 subsets |
| All 4 three-label subsets (C376) | 96 | 0 |
| All four labels (C374) | 48 | 0 |

With no exact compatible three-label prefix, the proposed check of a held fourth label has no qualifying trained prefix; do not treat this as accuracy on an unseen label. In the four-item set, absence of a fit is not failure to find local candidates: 48 distinct options survived locally, none jointly.

For the exact same 48 shape-filtered assignments, compute the minimum character replacements allowing free within-word reorder and one globally injective mapping (C375). Each potential character correspondence is weighted by the sum across words of the smaller of the two counts; the best assignment is optimal. The smallest edit count is **3**: 7 candidates require 3, 35 require 4, and 6 require 5. This is a bounded follow-up only on those same locally shaped options. It does not rule out changes to shapes, label segmentation, dictionary or language, or identify an actual plant or other object. The subset comparisons share the same four spellings and the same historical leaf and cannot be counted as independent samples.

## Reproduce offline

With Bash, Node.js 18+ and sha256sum:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
node replay.cjs "$DIR/f075r_tr.txt" "$MACER_JSON" | diff - expected.jsonl
```

The replay checks the canonical f75r input and matching exact Macer byte length and SHA before scoring; it emits only anonymous candidate and error totals. A separately authored implementation matched the fixed-source aggregates. The wrapper ran through in-memory file/hash/stdout adapters. No manuscript letters, titles, assignment keys, example mappings, original images or location-level predictions are distributed.
