# C561–C564: an independent list of guesses is not an independent exact answer

These are finite-design results, with deterministic artificial cases only. No historical document, real word, list of candidate names or external answer is read. Keep the candidate maps, query positions, normalizations and verified identity of the requested item fixed before a purported independent reference is scored.

```sh
sha256sum -c SHA256SUMS
node replay.cjs | diff - expected.jsonl
```

## Unrestricted two-answer lists can conceal every pair (C561)

In a fixed set of queries, let a particular candidate map predict one exact registered answer at each coordinate. An external response may instead be a list containing the true answer. If any of the coordinate's possible two-answer lists is acceptable and there is no upper bound on how many coordinates may be ambiguous, then choose the two predictions of any two maps and place both in the list at each differing coordinate. If they agree, a common singleton suffices. The resulting full response does not distinguish them no matter how many queries are in the fixed design. More candidate suggestions of this kind do not guarantee a unique exact reading. A pre-specified restricted list, which cannot contain both predictions at some coordinates, is a different measurement.

## A bounded quantity of ambiguity can be treated as erasure (C562)

Suppose the plural-valued responses are identifiable and may occur at up to s coordinates, include the true answer, and may include any two competing exact answers. At up to e other coordinates, the singleton response may be wrong. Take any two different map candidates at Hamming distance d in their fixed exact-answer vectors. If both can explain one reported transcript, differences outside listed coordinates must be singleton errors for at least one of the maps, so d≤s+2e. Conversely, if d≤s+2e, conceal up to s of the differing predictions using lists containing both, then divide the remaining disagreement positions into two groups of at most e to construct common singleton responses. Thus the minimum distance over map pairs must be strictly greater than s+2e for guaranteed uniqueness under this exact model. If only a particular set of coordinates is eligible for omission or a list cannot contain both predictions there, the construction need not apply unchanged. Configurations with identical predictions for two distinct maps have distance zero.

## Predetermined sets of acceptable outputs are a separate model (C563)

Sometimes the source independently predefines each candidate's allowed reference outputs—for example, a fixed spelling convention or a fixed admitted category of response. If the model permits every combination of values inside the separate query sets (an assumption about allowed replies, not statistical independence), the distance between the resulting two products of allowed outputs is the number of coordinates whose two allowed sets are disjoint. At a coordinate where they intersect, choose their common element; at each disjoint coordinate any choice differs. Apply the same s+2e threshold to that pairwise support distance for arbitrary known erasures and unknown singleton errors around these product response models. The claimed threshold is not based on one favored label chosen after examining the candidate output.

## Correlated answers need their joint constraints, not just per-query lists (C564)

Coordinate-by-coordinate sets need not describe a source that follows one shared convention across all answers. As an artificial counterexample, one candidate allows only the paired replies 00 or 11 and another only 01 or 10. At each coordinate separately, both appear to allow either bit, but their two allowed joint response sets are disjoint and at distance one. Accepting every combination in the per-query sets would permit a shared answer that is not shared by the actual disjoint joint sets. Preserve the provenance and exact scope of any independently registered co-variation when scoring. None of these calculations identifies an actual author, handwriting, name, or word in the manuscript.
