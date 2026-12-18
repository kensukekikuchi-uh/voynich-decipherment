# C565–C569: paired row retrieval is not the same as finding some correct row

This audit uses the frozen C341–C342 aggregate and the associated historical matching rules, not new source data. A correct hit means a candidate row with the same numbered P identifier in the other version. The forward and reverse queries each use the first eligible window in the source version and need not correspond to the same window in the paper. A true comparison row with no required candidate window is unobserved. Even a unique correspondence is not a decipherment.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c341-real-record-boundary-transfer/expected.jsonl ../c341-real-record-boundary-transfer/replay.cjs | diff - expected.jsonl
```

No original transcription, words, font mappings, or coordinate keys are accessed. Prior method bytes are hashed only, and no predecessor program is executed.

## Some actual numbered positions must improve reciprocally (C565)

The four-word case has 22 H queries, all with some eligible V target window at the same identifier. There are 28 V queries, 22 with an eligible H target window. Therefore the reciprocal study universe is exactly the same 22 identifiers, not 44 independent tests. Let successful ids be counted in each direction before and after permitting one replacement with the fixed word boundaries in the old rule. Before, the counts 18 and 16 imply 12–16 identifiers in both directions. After, 21 and 18 imply 17–18 in both directions. Because the allowed replacement adds only opportunities and adds three H→V ids and two V→H ids, at least one and at most five ids newly succeed reciprocally. A count-only enumeration verifies that both endpoints are compatible with the old margins. This does not reveal those ids or recover any actual letter.

## Some reversed misses concern a different starting window (C566)

In V→H, the 28 source queries divide into six without a corresponding four-word window, three that have one but are length-incompatible even after the allowed common merge, one that is length-compatible but fails the one-replacement limit, and 18 successful rows. H→V succeeds on 21 of the common 22 ids, so at least two of the three V→H length-blocked positions succeed in H→V. On those ids, the H→V matching V window cannot have been the first V window used to form the reverse query: it would then have the same length vector as the H query, which is itself available as a candidate H window. This is directional selection in a fixed query design, not evidence about writing direction. E1 is contained in M1, and because they add no different correct rows or any wrong rows, their **row-level candidate sets per query** coincide here. This does not force the same eligible windows or maps; the same row may be found in more than one way.

## More top-level hits can mean fewer unambiguous correct answers (C567–C569)

Literal sequence matching (L) is contained in exact incidence matching (E), which is contained in the E-or-one-common-merge rule (M). With two-word queries, literal to incidence gains one correct row in each direction, but unique correct answers fall from 36 to 21 (H→V) and from 28 to 18 (V→H). Because method expansion cannot remove a candidate row, 15–16 and 10–11 of the previously unique correct answers respectively must acquire rivals. The uncertainty is whether the newly correct row is itself unique. From E to M no correct row is newly found, while 18 more of the earlier H→V unique successes and 15 of the V→H ones lose that uniqueness. With three words, the merge rule adds an alternative row to exactly three and two of the previously unique correct answers, one rival row each; no correct row is newly recovered.

For two words the same 44 ids are mutually eligible. Marginal unique-success counts imply 20–28 are uniquely correct in both directions under L, 0–18 under E, and 0–3 under M. Therefore expanding from L to E reduces the number uniquely correct in both directions by at least two, and expanding from L to M by at least seventeen, despite the increase in same-row hit counts. The exact mutually successful cases, physical spelling, and correspondence of within-row windows remain unknown.
