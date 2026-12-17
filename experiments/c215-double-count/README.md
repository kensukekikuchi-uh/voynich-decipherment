# C215-D | Counting distinct editorial disagreements

**1,906 scored decisions describe 953 anchored disagreements, not 1,906 independent readings.** For 193 the dissenting file is ZL (Z), for 367 it is IT (I), and for 393 it is RF (R). On this set, an editor-only rule can select the majority spelling twice in at most 393 cases. The old diagnostic H is guaranteed to do so in at least 452. This is about agreeing with other transcriptions, not judging the handwriting.

## Why two decisions per disagreement

Use only the full scorable rows of [C120](../c120-adjudication/) and [C122](../c122-preference/). Each address contains a face, locus and ordered pair of neighbors, not image coordinates. A scorable pair has unique entries for all three files, two proposed pure centers differing in exactly one character, and a third pure center equal to one of those two. The same conditions hold for the other pair containing the dissenter. The pair of agreeing files does not propose a disagreement. Both calls use the same held-out folio, so each such address is counted exactly twice, in the same split. This argument is specific to the full scorable set. It need not hold after filtering by what each pair has seen in training.

Each fixed order of the three editors takes the first available file in each pair. It is right twice exactly when the dissenter is last, wrong twice when the dissenter is first. From training counts, global rule G actually chooses Z over I, Z over R and I over R in both folds. Thus G is known to have 393 double agreements and 193 double disagreements. Applying the marginal relaxation even to G below is a diagnostic; the rule is known more precisely.

## Sharp bounds, not observed joint scores

For the full scorable set, the same anchor is present exactly once in all three sources by definition. If a proposed pair disagrees and the third file agrees with one, the other dissenting-versus-majority pair also has two valid candidates, same address, parity and one-character difference. Its response equals the majority. The two copies agreeing with one another are not candidates. Thus the triangle has one edge of distinct addresses for each dissenting source and two calls at its endpoints. For one binary flag such as strict correctness, split each pair's total between its two incident edges by all feasible integers. On an edge of size n with endpoint success counts x,y, success intersections reach max(0,x+y-n) and min(x,y), by separating or nesting the successful subsets. All edges are disjoint address sets, and unused outcomes (wrong and abstaining) can be assigned to give any remaining permitted totals. Optimize the sum over all splits. Apply separately to the wrong flag. These are sharp marginal relaxations, not identified overlap counts for a fixed prediction engine; the two extrema need not be attained by the same joint assignment.

The two held-out folds have 467 and 486 addresses. The order of each row below is training on even folios, training on odd folios, and both together. Strict means an abstention earns nothing. Unlike the original C122 half-credit test, the target here is success in both views of the same address.

| Rule | Fold 0 | Fold 1 | Pooled |
|:--|--:|--:|--:|
| Best fixed order | 196 | 197 | 393 |
| V (spelling) | 157–312 | 157–321 | 314–633 |
| T (directed character preference) | 187–327 | 160–323 | 347–650 |
| P (T odds × V odds) | 214–340 | 195–340 | 409–680 |
| H (fourth power of T odds × V odds) | 230–348 | 222–354 | 452–702 |

Only H has a lower bound above the best order in **each** fold. P clears it in the pooled count but not necessarily in fold 1. The ranges do not rank H against P, T or V, identify the individual joint successes, or supply a significance test. The data and the high H totals were already known. H was diagnostic, and this follow-up does not change C122's failed joint criterion. There is no independent truth label here, no new image registration, no inference of sound or meaning.

## Offline checks

Keep the sibling aggregate files as published. Run in this directory with recent Node.js (18 or newer); no packages, raw inputs, external calls or writes are needed.

```sh
sha256sum -c SHA256SUMS
node check.cjs --toys
node check.cjs --full
```

The small check enumerates 9,261 binary assignments covering 891 different size-and-margin combinations in 27 layouts, six orders per layout and 27 triples of possible editorial values. The full check pins both sources by SHA-256, checks the shared answer counts and V scores, and reconstructs expected.jsonl. The packaged logic was also checked in memory with file and hash inputs supplied. A separate implementation evaluated the extrema and produced the same compact output byte for byte.

One ASCII JSON line, ending in LF: rows [training parity (2=pooled), minority counts Z/I/R, distinct addresses, pair calls, baselines, methods]. Baselines give [twice majority, twice minority] in ZIR, ZRI, IZR, IRZ, RZI, RIZ priority order. Methods give [rule, majority calls, minority calls, abstentions, twice-majority interval, twice-minority interval, lower twice-majority bound exceeds the best fixed order]. F is training word frequency, C uses V on F ties, U uses global editor odds times spelling odds; see the prior reports for full definitions. No individual choices, addresses, words or original images are included.
