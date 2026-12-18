# C285-B/C286-Q/C287-R/C288-U: which word is actually by the seven-star group?

**The candidate can be located at legacy locus f68r3.X.1, not the neighbouring label X.2. One of the three historical transcription records there matches the current catalogue's five-character candidate exactly. The other two give a different final character.** In the matching record, the candidate is not repeated on the sheet, but neither is any of the other 52 admitted star labels. Non-repetition therefore does not distinguish this candidate. Its pronunciation and meaning remain unknown.

## Freeze the location before comparing strings

[Stephen Bax (2014), printed pp. 19–21](https://stephenbax.net/wp-content/uploads/2014/01/Voynich-a-provisional-partial-decoding-BAX.pdf#page=19), describes a seven-star group on the left of f68r and a word to its right. He does not give a numbered subpanel. His interpretation makes an additional choice: the word would refer to the *parent constellation*, not necessarily to the star cluster itself. He cites an earlier interpretation by René Zandbergen.

A different reader, not supplied the proposed name, cluster or target subpanel, first recorded the features of all three recto panels from [Zandbergen's Q09 catalogue](https://www.voynich.nu/q09/index.html). One panel, f68r3, has the described group at upper left and a curve connecting it to a central moon. Its twelve labels include ten for individual stars, one for the group, and a different one for the curve. The two other panels have 29 and 24 star labels respectively. This resolves the subpanel ambiguity in the question; it is not an independent authentication of the constellation. In particular, Bax drew on earlier work by this same cataloguer.

The site's [separate legacy f68r3 text](https://www.voynich.nu/q09/f068r3_tr.txt) explicitly assigns X.1 to the group and X.2 to the curve. We used that positional information, not which of two spellings looked more like a proposed word. The file's own annotation tentatively glosses the label as the cluster's name, while Bax considers the parent constellation. These are competing interpretations of a referent, not translations confirmed by two scholars.

## What agrees at X.1, and what else has the same spelling?

For an explicit comparison, freeze the five private-use code points in the Q09 catalogue's sentence discussing the potential crib. Each is in the range U+E061–U+E07A. Subtract U+E000 from each to form a candidate ASCII rendering and pin its digest. This conversion is a testable property of the selected string, not a universal interpretation of private-use characters. All three historical X.1 entries are usable. H and U give the same five-character form, differing from the candidate only in the last letter. V agrees with all five. A difference between editions need not indicate two different original glyphs. H, U, V and R are the files' witness codes; no independence or modern edition identity is assumed.

The comparison set, fixed before scoring, comprises S records on [f68r1](https://www.voynich.nu/q09/f068r1_tr.txt) and [f68r2](https://www.voynich.nu/q09/f068r2_tr.txt) and the ten individual-star X records on f68r3, excluding both X.1 and X.2. The table gives **admissible labels / all comparison records**. No admissible comparison label exactly equalled the candidate in any cell.

| Legacy code | f68r1 | f68r2 | f68r3 other stars | Target X.1 agrees? |
|---|---:|---:|---:|---|
| H | 26/29 | 20/24 | 9/10 | No (last character) |
| U | 25/29 | 19/24 | 6/10 | No (last character) |
| V | 26/29 | 19/24 | 7/10 | Yes |
| R | Not present | 20/24 | Not present | No target record |

Thus the V comparison is zero matching labels among **52 admitted of 63** other positions. Nothing is inferred for its 11 unadmitted positions, other folios, the original ink shapes, or other plausible words for a star group or constellation. These three panels belong to the same physical folio. The result does not make the candidate a verified word for Taurus, the Pleiades, or the planets, or establish a sound value for its ending.

## A comparison for the rarity claim

After seeing zero other whole-label matches, we added a comparison in V, the agreeing record. Among the 53 admitted labels (target and 52 others), **all 53 have different whole spellings**. All 52 other labels are singletons in this pool. Restricting the comparison to the eight other single-word labels of exactly five ASCII letters, **all eight** are also singletons. This is a post-hoc base-rate check, not a p-value or an independent holdout. Once-only occurrence on this sheet offers no preference for the proposed meaning over the other labels.

## Offline verification

Use the three discrete historical files linked above, not a whole-manuscript concatenation. In a UTF-8 file TARGET copy only the five private-use characters in the author's Q09 prose sentence about the candidate near the seven stars. The replay validates the expected digest of its candidate ASCII rendering. It separately validates a canonical digest for the relevant historical S or X numbered records on each panel, preserving every admitted whole label, position, and witness. Unsupported or malformed labels are represented by a fixed nonword placeholder for that check.

Drop simple nonnested brace comments, trim outer whitespace, require a final equals terminator and otherwise only lowercase ASCII words separated by single periods. A multiword label can be admitted, but only a whole-label match counts. Do not delete other markup or infer an uncertain letter. The terminal marker is not part of the word. A record with no complete usable spelling is missing, not a mismatch in the manuscript.

From this directory with Node.js 18+, Bash and sha256sum:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
node replay.cjs "$TARGET" "$DIR/f068r1_tr.txt" "$DIR/f068r2_tr.txt" "$DIR/f068r3_tr.txt" | diff - expected.jsonl
```

Within each panel and witness, a triple records [all other star-label records, usable, exactly matching]. At X.1 the two fields are [usable, matches]. The V base-rate pairs are [number of other labels in the stated class, number occurring exactly once among all admitted V labels]; the final field counts distinct whole-label forms. Both primary replay and separately authored comparison code were tested on the same complete, indexed source text held by the lead; this is not a second underlying manuscript. This wrapper was exercised through in-memory file/hash/stdout adapters, not a separately launched shell. No label strings, full transcripts, figures or proposed translation table are reproduced.
