# C295–C297: test disagreements, not just agreements

**The two f75r transcriptions give a clean, locally anchored test at just four positions where the middle word actually changes.** The fixed fourteen-unit inventory divides both versions at one, only H at one, and neither at two. In a separate comparison of f68 star labels, none of the eligible record pairs differs in division alone. This does **not** validate the spaces: only four pairs included a multiword spelling, and their letters already differed. No meaning or pronunciation was tested.

## f75r: match the neighbours without using the middle word (C295-P)

Use the earlier [single-page f75r historical file](https://voynich.nu/q13/f075r_tr.txt), C290's interior word rule, and the same [published writing-unit inventory](https://stephenbax.net/wp-content/uploads/2014/01/Voynich-a-provisional-partial-decoding-BAX.pdf). There are 46 numbered P records in H and C each. Look only at the first physical line of each record. Require three consecutive clean lowercase words, each with a literal dot on both sides. Ignore dots inside brace comments, replace each balanced comment by a nonword sentinel, and skip unbalanced lines. Do not bridge a missing word or join a continuation. Within the same numeric locus, the ordered pair of flanking words must occur exactly once among valid triples in each witness. The two words in the middle may be equal or different. Matching strings and metadata do not prove the drawn words correspond; these are local textual anchors.

| Middle word | Both divide | H only | C only | Neither | Comparisons |
| --- | ---: | ---: | ---: | ---: | ---: |
| Same spelling | 5 | 0 | 0 | 15 | 20 |
| Different spelling | 1 | 1 | 0 | 2 | 4 |

Agreement of the rule on the 20 identical centers is forced: its only input is the writing. The test of robustness to changed writing has denominator **four**, not 24. These are matched triples, not independent manuscripts.

## f68: hold each star-label position fixed (C296-B, C297-D)

Use the same discrete [r1](https://www.voynich.nu/q09/f068r1_tr.txt), [r2](https://www.voynich.nu/q09/f068r2_tr.txt) and [r3](https://www.voynich.nu/q09/f068r3_tr.txt) sources as C287, with three panels on one physical folio. Select S on r1/r2 and the ten individual-star X positions on r3; exclude both the seven-star group and the curve. H, R, U and V are historical witness identifiers, not four independent observations of meaning. C287 label admission is unchanged: remove simple nonnested brace comments, trim, require final equals and lowercase whole words separated by single dots. This **complete label** rule is different from the strict **interior word** rule for f75r.

Compare every unordered usable witness pair **at the same position**. A means identical including dots; B means different dotted spellings but identical letters after deleting dots; C means different letters even after deleting dots. Sites and pairs are separately counted. A site with only one usable record can have a multiword record but no comparison.

| Panel | Numbered positions | With >=2 usable | With any multiword record | With a multiword comparison | A / B / C pairs |
| --- | ---: | ---: | ---: | ---: | --- |
| r1 | 29 | 25 | 1 | 0 | 63 / 0 / 10 |
| r2 | 24 | 18 | 2 | 0 | 78 / 0 / 30 |
| r3 | 10 | 7 | 4 | 2 | 10 / 0 / 9 |
| Whole sheet | 63 | 50 | 7 | 2 | 151 / 0 / 49 |

Seven positions have a multiword record, but only two also have a usable comparator. Across the 200 witness pairs just four pairs include a multiword record, and all four differ in their letters as well. **No pair** has matching letters and one different cut in each spelling. Hence the pre-specified comparison of a one-letter boundary shift versus a longer shift has **no testable examples**, not a measured rate of zero. No new positions were added after scoring.

## Offline verification

With Node.js 18+, Bash and sha256sum:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
node replay.cjs "$DIR/f075r_tr.txt" "$DIR/f068r1_tr.txt" "$DIR/f068r2_tr.txt" "$DIR/f068r3_tr.txt" | diff - expected.jsonl
```

The inputs are separately hashed, using the C290 row digest, the C266 inventory digest and the three C287 canonical S/X digests. C295 arrays are [both, H only, C only, neither]. For C296, sites = [numbered, >=2 usable, any B, any multiword, >=2 usable including a multiword]; pairs = [usable pairs, A, B, C]; dottedPairs = [A, B, C] among pairs containing a multiword. For C297, moves = [eligible pairs, shift one, shift two or more, eligible sites]. Independent comparison functions agreed with the primary on all aggregate cells for the same held inputs; the wrapper was exercised through in-memory filesystem/hash/stdout adapters, not a launched shell. No label forms, running manuscript words or images are distributed.
