# C605–C607: how many exact copies can the two ordinal predictors explain?

This revisits two existing anonymous archives, C239–C242 and C507–C510. The manuscript is not reopened. The two predictors choose words by their left or right ordinal in an upper clean edited line. Gaps are differences between written locus numbers in the transcription, not physical distances, and not independent selections. Only the previously admitted clean and unequal-length row pairs and positions enter. Among other exclusions, matching upper words were excluded, irrespective of how the lower word reads.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c239-line-structure/expected.jsonl ../c239-line-structure/replay.cjs ../c507-marker-support-and-ordinal-contrast/expected.jsonl ../c507-marker-support-and-ordinal-contrast/replay.cjs | diff - expected.jsonl
```

## C605: relative direction does not imply useful exact-copy coverage

At any fixed admitted gap the archived method admits a single upper row per lower locus; the corresponding two upper word spellings differ. A lower word therefore cannot match both. Allow a hypothetical ideal selector to choose the correct side per lower slot whenever one side matches: it covers exactly the sum of left and right hits. In the already observed gap-2 contrast, the right side has more exact hits in every edition-by-parity cell, but even this selector gives only 1.43%–3.45% exact coverage. Gap 2 was chosen retrospectively from these numeric contrast summaries.

## C606: even selecting the admitted gap per word cannot explain most positions by exact copy

For the three gaps, an admitted lower slot is an edition-specific (face/panel ID, lower numeric locus, lower word index). Each gap can count that same slot at most once. Let each gap have N admitted slots and H exact hits summed across the two sides. The union of admitted slots is at least the largest N. The number of slots with any hit on any admitted gap or side is at most the sum of the three H values. Thus even a selector that knows which lower slots can be copied from any of these six options has the following bounds:

| Edition and lower-quire parity | Gap-2 exact-copy coverage | Maximum possible coverage over gaps 1–3 |
| --- | ---: | ---: |
| ZL odd | 6/179 | ≤31/524 |
| ZL even | 1/70 | ≤15/312 |
| IT odd | 65/1,886 | ≤211/2,568 |
| IT even | 31/1,706 | ≤113/2,487 |
| RF odd | 38/1,704 | ≤126/2,415 |
| RF even | 45/3,088 | ≤163/3,607 |

In each cell, at least 91.78% of the lower slots with any admitted option lack an exact matching option. That rules out a universal exact-copy explanation using just these pre-specified predictors and admissions on those slots. It does not rule out occasional copying, changes to a copied word, excluded slots and gaps, a longer textual reference, or some other model. An oracle that abstains could be precise on the words it returns; the bound is on its coverage, not its precision. Cross-gap slot identities are not available, so we cannot measure the actual union coverage.

## C607: many eligible lower lines lack a single match, not just isolated words

At a fixed gap there is one possible upper row per lower numeric row, so the old eligible pair count also counts distinct admitted lower row IDs. Each hit can cover at most one lower row or face/panel ID. Subtracting possible hit coverage from the larger of the eligible inventories provides a conservative lower bound on the no-hit inventory, even without matching exact IDs.

| Edition | At gap 2: lower rows with no hits (odd/even, at least) | At gap 2: face/panel IDs with no hits (odd/even, at least) | At all three gaps: lower rows with no hits (odd/even, at least) |
| --- | ---: | ---: | ---: |
| ZL | 34/11 | 20/6 | 67/35 |
| IT | 302/220 | 1/18 | 263/254 |
| RF | 311/450 | 33/13 | 359/428 |

Over all three gaps the face/panel lower bound is also positive for ZL (13/18), but zero lower bounds for IT and RF do not identify whether actual no-hit IDs exist. These are counts of indexed transcription units within the admitted design, not independent leaves, physical layout, reading direction, or an exact repetition rate for the entire book. No semantic reading has been verified.
