# C94-A | Charging previously relaxed followers

**The largest unclosed C86 gap, GITP+, is excluded on U.** Even after optimizing a fixed table and context-independent alias rates with access to the test words, the external model costs at least 3,891,999,061 units against the direct comparator's 3,843,222,520. The guaranteed excess is 48,776,541 units, about **0.04164 bit per position**. This raises the count of exclusions from 51 to 52 out of 72. The other 20 are untouched here. No key, language, meaning or minimum cost is inferred.

## Scope and rule
- Select only the largest unresolved GITP+ gap after C86. G is the external German reference, IT the transcription, P the registered tokenization, + the forward order. The test subset U consists of 2,807 previously unseen word occurrences in the evaluation half, at least two units long and in the training alphabet. There are 17,875 positions including word ends. Neither a language family nor a translation is being tested.
- Retain every non-erasing map of the 32 units into 26 letters, allowing many units to share a letter. For a fixed map the optimal context-independent probabilities within a letter are proportional to the global occurrence counts w in U itself. This favors the external model. Costs are in 1/65536 bit. The direct training baseline rounds each position up; lower bounds round log terms down using integer intervals.
- For a history, fix the assigned letters of its distinct history variables and at most one C86 extra variable. Let W(s) be their total global weight already assigned to letter s. Pair the remaining observed followers in descending local frequency, breaking ties by rank, with a final singleton if necessary. For each group minimize its sum of letter costs plus the alias cost of follower i, log2((W(s) + weight of that group's members assigned s)/w(i)), weighted by local count. Other free groups can only increase those denominators of the alias probabilities. There is no charge to a zero-count follower. Ends of words contribute once. All occupied letters plus the two best unoccupied letters suffice because a group uses at most two distinct images.
- At each assignment take the larger of the original raw bound and this new raw bound. Add only the nonnegative *raw difference* to the already redistributed C86 factors. Never replace the redistributed factors by a maximum against the new raw scores. The zero-sum shifts over shared faces then remain valid. C92 replayed both eight-sweep phases, ending at 3,605,727,703. Retain the resulting shifts and add only the following certified nonnegative residuals.

## Why simultaneous charges are safe

Let V be the distinct history variables and F the old factor scope, either V or V with a single additional variable. For each assignment of F let B be the paired raw cost, A the larger of B and the earlier raw bound, and a=A−B. In a group P of one or two residual followers let E be its minimized joint cost. For member i let m_i be its minimum when treated alone with F fixed. E is at least the sum of those single minima because sharing an output letter can only increase the alias cost.

- For any image z of i compute l_i at V rather than F: its local count times the sum of the floored letter cost at z and the floored log ratio of (mass at z from V plus the global weight of i) to the global weight of i. This is a lower bound on i's own term.
- For its partner t use m_t, or zero for a singleton. The extra charge is max(0, l_i − max over extensions F of [a + E − m_t]). It depends on V and i only.
- If exactly one charge fires, true cost in P is at least l_i + m_t. If both fire, the sum of charges is at most l_i + l_t − 2a − E. This follows from E ≥ m_i + m_t and using the actual F in place of the maximizing extension to bound each charge from above. Either way a group with active charges pays for E, all its charges, and at least one a. Uncharged groups pay at least E. If no charge fires, retain the already valid A. This proves validity after adding the charges to A, including when several groups fire. Each subsequent redistribution has zero net effect at every full assignment.

## Selection and checks

Pool by sorted scope V plus i. Prioritize already present scopes, then ascending arity, descending total local count, then lexicographic order. Take whole scopes if they fit both a 43,869,696 new-cell budget and a 131,609,088 cell generation budget. Add into the first existing factor on each scope after restoring the correct axis order, or append one new factor per new scope. Do not delete duplicates. The frozen choice covered 1,209 of 3,030 follower instances in 693 of 1,840 possible scopes, introduced 150 factors with 2,433,600 cells and generated 131,200,134 charges. Of these, 102,535,565 were positive.

The initial sum after addition was 3,620,174,514. One sweep through shared faces of degree 3, 2 and 1 yielded 3,684,967,652, 3,832,954,681 and 3,891,999,061 respectively. Stop at the end of the first sweep strictly above D, with a ceiling of eight. This is not an estimate of the improvement attributable solely to the new rule. The exercise targeted one already observed gap.

A separate implementation agreed byte for byte on the common entry, prior replay and assessment including all four bounds and the charge stream digest. It initially stopped on an incorrect phase acknowledgment, then reproduced the entry before continuing. Main synthetic checks included 2,782 complete assignments and 270 instances in which two charges fired.

Protocol, main entry/replay/assessment manifests, independent comparison file (SHA-256):
```
8ba2cf421c74a6b851f62e0bf2cef174a64d6e6c23190bb6de9eedd2da04c39d
c0b7a6cad59f42d06e5eb6a019e40935e525e12ee2531d4f6a56dc235acb247f
1809071d5faf8a014bf19e32c1ae15833831822dae383fc2edd5f403eaa6ff19
2da32582686705108321f447ebc69f4c6409e94bc9c65193071ecb99d66ca005
21fb3f367a366bc1dd77aa67597ad1b84c092791614872a02cc54bf686356d2a
```

## Offline replay
Use the [fixed transcription release](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw): place ZL3b-n.txt (partition labels only) at the root of INPUTS and IT2a-n.txt in its structure/ subdirectory. Use the pinned [TextGrid TEI](https://textgridlab.org/1.0/tgcrud-public/rest/textgrid%3A4gssq.0/data) for [Simplicissimus](https://hdl.handle.net/21.11113/4gssq.0). Authorized copies only. The script checks the source bytes and all prior receipts. Use Python 3.12 with NumPy 2.3.5 and assertions on. Allow at least 2 GiB free working memory. Bash in this directory; reads only.

```bash
set -o pipefail
sha256sum -c SHA256SUMS
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B residual94.py "$INPUTS" "$TEXTGRID_TEI" | cmp - expected.jsonl
```

The three lines are synthetic and position checks, three digests of prior commitments, then the new result. Final fields: positive charges, total and maximum increment, affected follower instances, increment digest, pre-sweep sum, post-face sums per sweep, final bound, D, signed gap, and proof flag. The staged research computation used RAM and explicit phase handshakes. This local-input version replaces the handshakes with their exact commitments. Its syntax, receipt hashes, monotonicity and arithmetic were checked separately, not a fresh full local-file execution.
