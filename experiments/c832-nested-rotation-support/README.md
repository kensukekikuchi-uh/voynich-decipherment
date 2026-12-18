# C832, C834 and C835: an upper bound on support for the old end-only-character proxy

Use only the existing C323–C325 anonymous aggregate and statically audited method. The alphabet characters are placeholders, not known sound values. Training uses types in two renderings of the earlier ordinary-body sample; the held words are distinct types from two renderings of the different star-label leaf, with identical literal types pooled for the rotation comparison. Neither rendering is an independent specimen of the original writing. The separate C833 two-role verification inquiry remains unscored and is not included.

## C832: subtracting two nested expected counts isolates one exact term

The older proxy trained ordered pairs (X,Y). X is restricted to nonfinal positions and Y to final positions for the admitted word types. The floor-five training rule adds a stronger required type count than the floor-one rule, with no change in the exclusion rules. Thus its pair set is nested in the other. Both floors have exactly one possible Y; they necessarily share that same end-only candidate. The old artificial null independently and uniformly rotates each literal held word type over its character positions over its own character positions, using the same rotation whenever a spelling occurs in both renderings. The probability assigned to the same (X,Y) is identical in both floors.

At floor one, six pairs have nonzero expected survival contributions; at floor five, five do. The difference of the two exact totals is therefore the single dropped positive term. It is 9/1280. This is not the probability of a natural-language hypothesis or a significance test.

Let Q be the product of lengths of all different held types containing Y, once per type across the two versions. The observed floor-five survivors show Y never appears internally in those admitted types and cannot occur there more than once per type. Thus the artificial probability of preserving Y at the required last position in every such type is exactly 1/Q. Further restrictions on X can only decrease any one pair's probability. From 9/1280 <= 1/Q it follows that Q <= 142.

In the older whole-stem opportunity gate, C325 shows two distinct types of length at least three ending in this Y in V. If the pooled scope had six types of length at least two containing Y, their product would be at least 3*3*2*2*2*2 = 144, a contradiction. Hence there are at most **five** distinct types of length two or longer containing the shared end-only candidate in this held scope, and at most one additional one-character type. This is support in an editorial word-type cohort. No per-site token, actual glyph identity or language is implied.

## C834: the conditional length patterns if the upper type count is achieved

From the same C325 gate, H has one distinct Y-ending type of length at least three and V has two. Every admitted Y-bearing type ends in Y here; the union has two or three types of length at least three. If there are exactly five Y-bearing types of length at least two, the full sorted length vector therefore has either two or three entries of length at least three and product at most 142. Enumeration gives just these five length patterns:

| Sorted lengths | Product | Overlap of the long Y types in H and V |
|---|---:|---|
| 2, 2, 2, 3, 3 | 72 | H's one long type occurs among V's two |
| 2, 2, 2, 3, 4 | 96 | same condition |
| 2, 2, 2, 3, 5 | 120 | same condition |
| 2, 2, 2, 4, 4 | 128 | same condition |
| 2, 2, 3, 3, 3 | 108 | H's one long type is different from both of V's |

These are candidates under the product and count constraints, not verified compatible reconstructions under every archived marginal. In particular, the upper count of five may not be attained. A type shared by H and V would be a literal spelling identity, not necessarily an independent physical reading or the same labeled location.

The omitted standing candidate must also occur in at least one held type that does not contain Y. Its conditional survival after preserving the Y endings is Q times 9/1280, which is strictly less than one for integer Q<=142. Without a relevant Y-free type there would be no remaining end restriction on that candidate once all Y endings are fixed, and the conditional factor would be one. The term is strictly positive, so any type contributing a loss has both an X position and at least one non-X position within that Y-free type. This does not identify the word, establish an alternating stem, or add any new reading or meaning.

## C835: a joint upper bound for the six old artificial rotation successes

Condition on all the shared Y endings being preserved. Rotations in the remaining Y-free types are unaffected and still independent across types. Within a Y-free word of length L the distinct standing candidates X have disjoint terminal-position options of masses c_X/L. The probability of avoiding **all** their endings there is 1 minus the sum of these masses, at most the product of the separate avoiding probabilities. Multiply across the Y-free words and restore the shared factor 1/Q. The simultaneous survival probability of the six nonzero candidates is at most Q^5 times the product of their six original contributions. One contribution is 9/1280 and the other five have the archived floor-five total S5. Their product is therefore at most (S5/5)^5.

For this bound Q<=142 can be tightened to Q<=141: two different Y-containing types have length at least three, and 142 has no factorization with two factors at least three. Substitution into the bound gives an upper bound below 0.006011 under that precise artificial rotation model, with the exact rational upper bound in the output. The six positive role pairs are not independent tests: they share both the Y-ending event and the underlying word types. Conversely the artificial mechanism was chosen after the original positional counts, and the bound concerns that mechanism only. It is **not** a calibrated p-value for the manuscript, identification of a letter, or evidence of semantic decoding.

## Replay

```bash
sha256sum -c SHA256SUMS
node replay.cjs ../c323-positional-proxy/expected.jsonl ../c323-positional-proxy/replay.cjs | diff - expected.jsonl
```

The replay checks the two stored files; it only hashes the prior program as static evidence, without executing it or reading its underlying texts. The arithmetic and length enumeration were checked with in-memory file, hash and stdout adapters. Independently verified manuscript readings: zero.
