# C216-U | The same disagreement must pass both filters

**After restricting both calls to directed letter contrasts supported by the training files, the diagnostic H still beats any fixed priority of the editors by at least one double agreement in the pooled data.** The conclusion is not guaranteed in each fold. P no longer has a guaranteed positive pooled difference. The signed minima are bounds, not observed paired scores.

Use the same two calls per anchored disagreement as [C215](../c215-double-count/). Read only the [C120](../c120-adjudication/) and [C122](../c122-preference/) aggregate records. A disagreement counts only if **both** calls pass their own filter. Strict success means agreeing twice with the two-to-one majority. For each set, a fixed priority takes the first available editor in the same order for both calls, all positions and both folds. Such an order gets both calls right if and only if the dissenter ranks last. Compare to the best of these six orders on the **very same** doubly eligible positions.

|Subset|Eligible in both, pooled|P minimum difference|H minimum difference|H minimum differences in folds 0, 1|
|:--|--:|--:|--:|:--|
|A: full scorable|953|+16|+59|+34, +25|
|S: directed contrast supported in training|845–893|−41|+1|+12, −11|
|D: directed contrast absent from training|0–48|−37|−32|−14, −18|
|N: neither spelling seen in training|0–229|−98|−91|−46, −45|

On S, H has 387–669 double agreements. A priority rule can get at most 389, but these isolated bounds miss the guarantee of +1. Making more positions eligible can make it necessary for the model to succeed on more of them too. The calculation must minimize the **paired difference**, not subtract two separately optimized extrema. For training parity 0 the RF-minority group alone has 192–194 eligible in both calls; parity 1 has 194–195.

By contrast N is a filter on the pooled vocabulary of each *pair*. For both calls to be eligible neither candidate can occur in any of the three training vocabularies. Even though many calls qualify separately, the released margins alone cannot certify that a single address qualifies twice. This is not evidence for an empty actual intersection. Likewise D is not the complement of S at the address level: a mixed address is in neither. On individual D calls the fallback for T is G, and P equals U. The released counts agree with these identities.

## Exact optimization of the marginal relaxation

A group is indexed by the dissenting editor, not the election winner. From each proposer's answer totals we know how many of the group's two calls satisfy a filter, but we do not know how they pair up. Preserve the full group sizes and both eligibility counts per group, and preserve each method's agreement, disagreement and abstention counts per pair. All claims of sharpness refer to these constraints **alone**, separately by subset and method. In particular we do not impose the original numeric scores, dependencies on shared training sets or the fact that G itself follows a known priority order.

For an edge of n positions with a,b eligible endpoints, their intersection m runs through [max(0,a+b−n),min(a,b)] by placing the two selected sets appropriately. For given success sizes u,v within them, the smallest number of double successes is (u+v−a−b+m)_+ (fill singletons first, then separate within the intersection); the largest is min(u,v,m) (pack into the intersection first). Abstentions and errors can then be freely assigned within each view. The minimum occurs at m=L and the maximum at m=U. For a fixed order, the comparator succeeds on all addresses of just its last minority, so minimize a gap by using m=U on that group and m=L on the others: the lower function increases by at most one per unit of m. Minimize separately for each of the three possible last minorities and take the minimum, also after adding the folds before choosing a single last minority. No cross-method or cross-filter coherence intended.
Let x,y be the successes assigned to minority Z from calls ZI and ZR. Then minority I gets A−x and h successes from ZI and IR, R gets B−y and C−h from ZR and IR (A,B,C pair success totals). Loop over all x,y and take the min over feasible h of (h−k)_+ + (ell−h)_+ by max(0,ell−k,L−k,ell−U) for h in [L,U]; this also handles the upper via min(A−x,h)+min(B−y,C−h)=C−(h−(A−x))_+−((C−B+y)−h)_+. Among rows satisfying one eligibility count, N cannot be treated automatically as both-views N.

For the last formula A, B and C are success totals for ZI, ZR and IR respectively. Subtracting the positive-part penalties counts successes that cannot be paired. Failures, including abstentions, are left out when counting strict successes.

## Offline verification

Run here with Node.js 18+ and the two sibling records, without installing packages or retrieving any raw text:

```sh
sha256sum -c SHA256SUMS
node check.cjs --toys
node check.cjs --full
```

The toys cover 44,983 direct eligibility/success allocations in 23 small layouts, 10,800 different margins and 3,888 integer minima. The full run verifies input hashes and common summaries, then reproduces the output. The packaged logic was tested in V8 with in-memory inputs. An independent implementation reproduced all 3,823 output bytes. This is a follow-up to known data; neither the old primary criterion nor the interpretation as editorial agreement has changed. We do not infer a difference between H and P, significance, accuracy against an image, or what a word means.

One compact ASCII JSON line with LF. Rows [subset, fold 0, fold 1, pooled]. Each fold [groups, total doubly eligible range, methods]. In Z/I/R order each group is [full size, eligible count in first and second incident calls in ZI/ZR/IR order, lower and upper common eligibility]. Each method row is [name, strict agreements, disagreements, abstentions, double-success range, three minimum differences for Z/I/R last, smallest difference]. The three call totals count all individual eligible calls, including those that lack an eligible partner. See C122 for V, G, T, U, P, H definitions.
