# C92-P | Paired residuals for the largest remaining C86 gap

**GITP+ remains unresolved.** The strengthened all-assignment lower bound rose from 3,567,770,908 to 3,605,727,703 cost units. The within-transcription baseline D was 3,843,222,520. The shortfall is 237,494,817 units (about 0.202735 bit per position), not evidence for the existence of a winning assignment. This pilot leaves the C86 count unchanged: 51 blocked, 21 unresolved.

## Scope and rule
- Select only the largest unresolved GITP+ gap after C86. G is the external German reference, IT the transcription, P the registered tokenization, + the forward order. The test subset U consists of 2,807 previously unseen word occurrences in the evaluation half, at least two units long and in the training alphabet. There are 17,875 positions including word ends. Neither a language family nor a translation is being tested.
- Retain every non-erasing map of the 32 units into 26 letters, allowing many units to share a letter. For a fixed map the optimal context-independent probabilities within a letter are proportional to the global occurrence counts w in U itself. This favors the external model. Costs are in 1/65536 bit. The direct training baseline rounds each position up; lower bounds round log terms down using integer intervals.
- For a history, fix the assigned letters of its distinct history variables and at most one C86 extra variable. Let W(s) be their total global weight already assigned to letter s. Pair the remaining observed followers in descending local frequency, breaking ties by rank, with a final singleton if necessary. For each group minimize its sum of letter costs plus the alias cost of follower i, log2((W(s) + weight of that group's members assigned s)/w(i)), weighted by local count. Other free groups can only increase those denominators of the alias probabilities. There is no charge to a zero-count follower. Ends of words contribute once. All occupied letters plus the two best unoccupied letters suffice because a group uses at most two distinct images.
- At each assignment take the larger of the original raw bound and this new raw bound. Add only the nonnegative *raw difference* to the already redistributed C86 factors. Never replace the redistributed factors by a maximum against the new raw scores. The zero-sum shifts over shared faces then remain valid. Apply the same alternating eight sweeps of ternary, binary, unary min-marginal redistribution; stop if the summed minima strictly exceed D.

## Checks
Of 73,561,696 factor entries across 1,871 histories, 12,184,319 entries in 1,195 histories increased. The initial warm sum was 3,573,817,978. The subsequent changes reflect both the new information and more sweeps; there was no matched sweep-only comparison. The position stage covers 1,098 pairs and 834 singletons. Synthetic checks included 4,972 complete mappings and 2,348 independently evaluated little-factor cells, with exact direct ratio bounds.

- Registered specification: f3c5dabc720426849cb83bc17c97b8f13b0177ce844a2014df4217c350af351f.
- Primary manifests (entry, old replay, result): 448943d3bc97ce045fd8379f676b9da0ccac8263f7508fd6267e804e1538234d, 661482a2abdfab61eb34195ebcc13fdd7609fe3a2138432d6e8168cfc40b0711, 34a5e7cec04189292b03a91beb2c22948dea19256279fdf8fc597997995f4c8e.
- A second implementation reproduced the shared eight-field receipt, old result and new result byte for byte. This checks arithmetic, not external validity of the shared design. Comparison SHA-256: a0e8c0a7ffaf998b07e4277c90702f4e95d5045333ba268eef21dc57a550167b. The new increment stream, unsigned 64-bit little-endian in registered factor order with the last axis fastest, has SHA-256 4808a36dab23da3e17771cd80483f0fdb557cf28aab28de96791028dfec92cd8.

## Offline replay
Use the [fixed transcription release](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw): place ZL3b-n.txt (partition labels only) at the root of INPUTS and IT2a-n.txt in its structure/ subdirectory. Use the pinned [TextGrid TEI](https://textgridlab.org/1.0/tgcrud-public/rest/textgrid%3A4gssq.0/data) for [Simplicissimus](https://hdl.handle.net/21.11113/4gssq.0). Authorized copies only. The script checks the source bytes and all prior receipts. Use Python 3.12 with NumPy 2.3.5 and assertions on. Allow about 2 GiB free working memory. Bash in this directory; reads only.

```bash
set -o pipefail
sha256sum -c SHA256SUMS
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B residual92.py "$INPUTS" "$TEXTGRID_TEI" | cmp - expected.jsonl
```

The three lines are synthetic and position checks, old cost and old bound trace, then the new result. Final fields: increased entries, total and maximum increment, affected histories, increment digest, pre-sweep sum, post-face sums per sweep, final bound, D, signed gap, and proof flag. The staged research computation used RAM and explicit phase handshakes. This local-input version replaces the handshakes with their exact commitments. Its syntax, receipt hashes, monotonicity and arithmetic were checked separately, not a fresh full local-file execution.
