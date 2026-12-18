# C727–C729: a shared long window is not a paired short-window test

This extends C723–C726 with artificial rows that reproduce selected old tables, and a separate audit of already measured three- and four-word numbered-row retrieval. Both H and V are versions of one manuscript. Neither the original records nor their location identities are opened. Matching the same editorial number is the old scoring reference, not original letter truth or semantic alignment.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c341-real-record-boundary-transfer/expected.jsonl ../c565-mutual-row-retrieval/expected.jsonl | diff - expected.jsonl
```

## C727: public four- and ten-word totals cannot locate the short-query success

The old ten-word table has one shared eligible number and two ten-word windows in each edition. At least one exact literal sequence occurs in both. To see whether the old whole tables also settle the status of the shorter first-selected query from that same numbered row, construct two artificial call sets. Give both editions on the nominated row an eleven-word run that agrees on at least its first ten words. In each edition an earlier independent fragment supplies the first four-word query. Make the early fragments equal in one construction, different in total character count in the other. The first short query then either retrieves a partner in both directions or has no eligible match in either. The boundary repairs in the earlier rules cannot change the total character count of a window.

Allocate other synthetic four-word fragments to preserve the old number of queried rows and same-numbered successes. Use widely separated literal lengths between these artificial rows to exclude cross-row rivals. Add duplicate later four-word fragments at an existing correct row to reproduce the directional candidate-window totals without creating another row, changing an initial query or introducing a ten-word window. Both constructions reproduce every frozen n=4 and n=10 aggregate for L, E, S and M in both directions, while the status of the nominated row's short first query is opposite. This is demonstrated using new artificial code and data, not the old original inputs. Neither construction reproduces the rest of C341 at lengths two or three, C342's spelling-edit sensitivity, or the physical records.

## C728: more reciprocal hits on a broader scope need not mean better matched performance

At three words, L, E and S are nested candidate rules. They have no off-diagonal candidate rows and the same number of same-numbered hits in each direction, so their actual nonempty candidate **row** sets are unchanged in this archived experiment. It does not follow that their candidate windows are the same. The same-numbered hits are 28 H→V and 23 V→H among the common 31, giving 20–23 reciprocal same-numbered hits with no off-diagonal rival there.

Four-word mutual eligibility is a subset of three-word mutual eligibility because a run admitting four words also admits three. There are 22 mutually eligible four-word rows. Restricting the three-word hits to just those 22 gives 19–22 H→V, 14–22 V→H and 11–22 reciprocal. The 17–18 reciprocal four-word E1 successes on that set can therefore be below, equal to or above three's reciprocal count, based on these anonymous margins. The raw eligible-denominator performance at each length is not a test holding the same rows fixed. At least six of H's three-word hits and one of V's are outside the common four-word set, but those outside hits need not align with one another.

## C729: assess a staged lookup without counting the same row twice

The union of reciprocal same-numbered three-word L and four-word E1 successes is bounded by 20–31 distinct numbered rows over the broader 31. Keeping the three-word successes alongside the four-word ones adds at least two numbered matches over the longer rule alone. There are no wrong-number counterparts in either archive arm before combining. These are compatible count bounds, not the aggregate of an executed joint search. The single ten-word eligible row is already eligible in both shorter scopes, but the two shorter success outcomes there are unknown. Treating the ten-word two-direction result as two fresh samples, or assuming the first four-word query is a prefix of the long match, would overstate the evidence.
