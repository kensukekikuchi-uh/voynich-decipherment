# C650–C652: how easily a random sample would reach different positive folio numbers

The input is only the archived C268 outside-example inventory. Ninety indexed herbal positions were eligible in all three transcriptions, and four had complete agreement in segmentation coverage, spelling and a single division. The earlier diagnostic puts those four positives in three numeric folio groups, so their sizes are necessarily 2, 1, and 1. A shape positive is **not** a verified reading or even a known plant label. Treating three versions of a position as separate observations, or a repeated numeric folio as physical independence, is not justified.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c268-outside-examples/expected.jsonl ../c268-outside-examples/replay.cjs | diff - expected.jsonl
```

## C650: a fixed-population design calculation, not a new historical test

Suppose the target is selected by sampling n indexed positions uniformly without replacement from these 90 eligible ones, without knowing the statuses. If the three positive group sizes are m₁,m₂,m₃, count samples with draws x₁,x₂,x₃ from the groups by multiplying the three binomial coefficients for selecting those draws and the coefficient for selecting the remaining sample from the 86 nonpositive positions. To hit k distinct positive folio groups, keep terms where at least k of the x_i are positive. The exact probability divides by the number of all n-element position samples.

| Distinct positive folio numbers required | Probability with eight positions | Minimum positions for ≥80% | Minimum positions for ≥95% |
| --- | ---: | ---: | ---: |
| 1 | 31.55% | 30 | 47 |
| 2 | 3.22% | 57 | 72 |
| 3 | 0.093% | 81 | 88 |

These numbers describe the already frozen finite position population and a hypothetical sample. They are not the chance that a new text is meaningful, the coverage of the whole manuscript, or a probability law for independently authored pieces. A sampled nonpositive position does not count merely because its folio might also contain a positive one.

## C651–C652: repeated positives and removing one exposed position

If grouping is ignored and any two or three positive *positions* qualify, the 95% thresholds instead become 67 and 81 selected positions. This would understate what is needed for two or three different positive numeric folio groups in the documented inventory. Sampling without replacement does not make the positional events independent.

Separately, hypothetically remove **only** the one known positive position that is the opposite face of a cited example. The resulting position universe for this calculation is 89, with three positives in two folio groups (sizes two and one). An eight-position sample then has about a 1.38% chance to hit both groups; the minimum for at least 80% is 74 positions, and for at least 95% it is 85. No sample can hit three positive groups in this reduced pool. Removing whole previously seen folios, excluding different overlapping records, or sampling folio groups rather than positions would require a different population, not supplied by the old aggregate. No sampled trials or independent semantic adjudications have been performed.
