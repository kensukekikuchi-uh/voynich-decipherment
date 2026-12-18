# C618–C620: a shared quire is not a shared adjusted comparison

This uses only frozen C239–C242 marked-row aggregates and method bytes. The earlier statistic is a difference of learned beginning/interior character-profile scores at two recorded word indices just after an editorial break. The adjustment subtracts the mean of ordinary rows at the same length and word indices, using either a same-quire or a same-face control requirement. Neither option measures a physical gap or known meaning. No original token or actual matched row ID is read.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c239-line-structure/expected.jsonl ../c239-line-structure/replay.cjs | diff - expected.jsonl
```

## C618: the quire-sign comparison is by common group IDs, not independent rows

In every edition/fold, the old same-quire arm's represented quire IDs are a subset of those in the unadjusted sample and have the same cardinality. Consequently every quire ID represented in the same-face arm is also represented in the same-quire arm. This conclusion is at the group level only. We do not assume the two arms use exactly the same rows or that the face-supported row set is always contained in the quire-supported row set. Row overlap is bounded separately by the corresponding sample sizes.

The number of represented quire IDs with strictly opposite adjusted signs under the two reference designs follows by comparing the published signed counts over the shared IDs:

| Edition, held quire parity | Quire/face adjustment groups | Shared groups with strictly opposite signs |
| --- | ---: | ---: |
| ZL even | 3/0 | No face comparison |
| ZL odd | 8/3 | 0–2 |
| IT even | 4/3 | 3 |
| IT odd | 9/7 | 1–3 |
| RF even | 4/2 | 0 |
| RF odd | 9/6 | 1–3 |

The replay enumerates all anonymous sign assignments allowed by the margins and the group-ID containment, not observed precise group identifiers. The same manuscript is read through three editions, so signs are not independent repeat measurements.

## C619: what is omitted by the quire-reference requirement?

Subtract the stored total of the raw actual contrast on the quire-supported rows from the stored total over all admitted marked rows. Dividing by the number of omitted rows estimates their mean **unadjusted** actual contrast. This calculation uses rounded stored means and does not recover a row, a reference score, or a measurement at a physical gap. The nonempty results are ZL even (1 omitted, −0.492006), ZL odd (5, +2.141609), IT odd (7, +0.917194), and RF odd (4, +0.527613). In the IT and RF even folds nothing was omitted by that particular requirement, so there is no omitted mean. The replay includes a rounding-only error bound to avoid interpreting the last digits.

## C620: where the descriptive sign reversal survives a shared group label

In IT even, all four same-quire signs are positive while the three face-adjusted signs are negative. Thus all three shared group IDs switch sign. In IT odd, at least one more, disjoint by the held parity, must switch. There are four to six distinct recorded quire IDs with a reversal between these reported designs **within that one edition**. This is not evidence of four independent physically comparable observations: the selected marked rows and the reference sample can both differ within a shared quire, and no within-row effect of changing the references alone has been identified. No reading direction, glyph value or meaning follows.
