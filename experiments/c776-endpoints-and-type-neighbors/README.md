# C776–C780: preserving endpoints and counting a literal type only once

Use the C343–C344 comparisons of the historical f75r short labels with its strict body pool, plus C757's confirmed common length of five. An eligible body record is a (numbered P row, normalized word) observed in both editions at that number. It has already been deduplicated within a numbered row. This is not a different plant identification or a new observation of the original letters.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c343-label-specificity-controls/expected.jsonl ../c343-label-specificity-controls/replay.cjs ../c757-small-common-label-permutations/expected.jsonl | diff - expected.jsonl
```

## C776–C777: preserving the first and last symbols is already restrictive

All four separate labels are five characters long and face the same 59 eligible strict word records. Under a model that keeps the original first and last symbols while modifying only the three fixed interior positions, the old aggregate provides any candidate body word for only one of the labels. The other three, including at least two of the later B labels, have no such candidate. The one matched endpoint pair is therefore distinct from each of the other labels' endpoint pairs; the latter could share or differ among themselves. The archive does not identify which label the recorded pair belongs to.

The qualifying endpoint pair occurs in 12 body records, each with an exact copy at some other numbered P row. Such a copy also has the same endpoints, so these 12 records can represent at most six distinct normalized spellings. This is not a count of different physical lines. None of the 12 is a literal match or changes only one literal position relative to the target label. Holding the endpoints fixed, every candidate differs at two or three of the three interior positions. Those are opportunities for a hypothetical internal change, not an observed reading. The other three labels cannot fit this endpoint-preserving comparison regardless of how their interiors are rewritten.

## C778: separate the ordinary P control from distances to a label

On collapsing the four uses of the same 59 controls, 51 records have some one-character neighbor at a different numbered P row. Of 16 singleton records with no exact copy at another row, 12 have a one-character neighbor. Of 43 repeated records, 39 have one. The endpoint subset of 12 are all repeated and all have a one-character neighbor somewhere in the same 59-record pool; that neighbor need not preserve the endpoints. Their one-character neighbors are a body-to-body comparison, not the distances from the endpoint-compatible label. Outside the endpoint subset, 39 of 47 records have a neighbor. Among the 31 repeated outside records, 27 have one and four do not.

## C779–C780: collapsing repeated spellings changes the rate's unit

Say a literal type is positive if at least one of its old occurrences has a one-letter neighbor in a different numbered row. This definition preserves the old cross-row condition. If a repeated type has such a neighbor, one witness at one neighbor row suffices for all occurrences of the type except at that very row. Each type occurs at most once per row in the archive's normalized unit, so a positive repeated type can have at most one negative record. A repeated type with no eligible neighbor has at least two negative records.

There are consequently at most two fully negative repeated types among the four negative repeated records. With no such type the four negatives require at least four positive outside repeated types; with one there must still be another outside positive type; with two the outside needs the two negative types and one positive type. Add at least one endpoint-compatible repeated type and the 16 singleton types. The corresponding minimum total type counts are 21, 19 and 20. There can be at most six distinct repeated types inside the endpoint subset and at most fifteen outside, for at most 37 total types. Four singleton types are negative under the row restriction.

With these bounds, the fraction of literal types having a cross-row neighbor lies between 14/20 and 33/37. These are conservative bounds, not a measured type-level rate or a claim that either endpoint is realized by the source. Dropping the different-row requirement could change the singleton statuses, so the same upper bound would not follow. The archive still does not provide independent meaning, real letter changes, or evidence that the endpoints identify the name.
