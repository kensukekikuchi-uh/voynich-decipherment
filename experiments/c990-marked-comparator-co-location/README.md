# C990–C998: co-located records do not provide a second clean confirmation

Use only the static C311–C313, C315/C316 and C321 reductions. C315 already scores one V-marked/H-clean fit on r1 and one on r2. These are local agreements between records at all the unmarked slots of V, not identifications of the original uncertain letter. This follow-up asks what the anonymous comparison graph can show about additional eligible records at the same sites. It does not reopen images, position identities, or strings.

## Archived pins

- `experiments/c308-records-and-alignment/README.md` SHA-256 `80a0d1fd9dd0643f49ab027ab1b65842a43accf6b4d1bb24031dc6e283025376`; `expected.jsonl` SHA-256 `8b9b1e53875f9d7bdf4ddc76efa8dd384739984c93b57d18cd2a780ea480659e`.
- `experiments/c319-one-slot-and-provenance/README.md` SHA-256 `25ad18116c6eb8871d982a702efada4e46a67617d3424c2463951fc6aec3a196`; `expected.jsonl` SHA-256 `fa0e640ec8b5a29b5f2774a0b4e0a8e0a99af9dead8d18a04fedf9378e81f4b5`.

## C990–C991: a determined role for U on r1

The fixed scope is 63 individual-star positions, excluding the separate group and curve. Under C315's gate an eligible mixed site has at least one single-word marked record with one uncertain slot and at least one admitted clean single-word record. Its eligible comparisons connect every eligible marked record to every eligible clean one. This concerns the eligibility counts, before testing the known letter positions; C321 reports that all 14 eligible pairs also have equal lengths. A record not represented at a comparison may be absent or simply ineligible under the old filter.

The r1 panel has no R and admits at most H, U and V. Any mixed site therefore contributes at most two pairs. C315 gives three mixed sites and six pairs, so all three sites contain eligible records from all three versions. At the r1 fitting V-marked/H-clean site, U cannot be clean: there is no V-marked/U-clean pair anywhere under the frozen gate. **U is therefore also marked at that particular r1 fit.** The induced U-marked/H-clean comparison is among the three U-to-H comparisons that fail the one-slot test, and its length is equal. At least one ordinary letter of U, outside its own marked slot, consequently disagrees with H at the aligned position. This does not require U's marked slot to coincide with V's, and it does not identify which of the three records is closer to the manuscript.

## C992: what remains unresolved on r2

Here R can also be eligible. The anonymous enumeration uses three mixed sites and seven pairs on r2, one mixed site with one pair on r3, all C321 directed margins, and the presence of one V-to-H fitting comparison on each of r1 and r2. At a mixed site the witness roles can be marked, clean, or unrepresented. The anonymous role multisets across the three panels have 26 distinct compatible arrangements under these constraints; these are not observations, frequencies, or recovered position assignments.

At the r2 fitting comparison, it is consistent with these margins to admit two, three, or four records. In the notation "marked codes > clean codes", the six remaining role patterns for that particular fit are RUV>H, RV>H, UV>H, UV>HR, V>H, and V>HR. The set does not decide whether R or U is present there. It also does not infer anything about unadmitted spellings or the physical label implied by the number.

## C993–C994: the only possible additional clean role does not corroborate

The possible third clean version at the r2 fit is R, not U. The only archived V-marked/R-clean pair disagrees at one or more of V’s unmarked positions. Therefore if R is co-located as clean at the r2 fitting V-to-H comparison, it supplies an equal-length **disagreement**, not a second clean corroboration. On r1 the additional eligible role is known to be marked, and is itself nonfitting when its own mark is ignored. This specifies mechanisms behind the earlier observation of just one compatible clean witness at each fit. It does not establish bilateral disagreement outside both marks at once, a spelling preference, or a physical letter.

The newly inferred role and disagreement are facts about the fixed admitted records combined with the old aggregate constraints. No new manuscript region was scored. An independent check of the actual mark alignment and physical letters, if available under separately approved scope, would address a different question.

## C995–C998: the same question at the eight f75r fitting anchors

For the separately registered f75r P anchors, a key consists of the numbered record and its two ordered flanking words, unique in each admitted version. The earlier comparison counted 32 marked-to-clean pairs at 11 keys. Twenty-two actual-slot fits came from eight keys, all with the same clean donor F. Their directions were H>F eight times, V>F eight times, and C>F six times. Any one direction can occur at most once at a key. Hence **both H and V are marked and fit F at every one of those eight keys**, and at exactly six of them C is marked and fits F too. At those six, all four versions are represented and F is the **only** eligible clean record, not just the only one that happens to agree.

The remaining two fit keys also force an eligible C record, now **clean**. C312 gives nine keys with any equal-length comparison and eight fitting keys, so just one of the three nonfitting keys can contain any equal-length pair. Yet there are three equal-length CH comparisons in the entire archive, none in the six fit keys where H and C are both marked. A single nonfitting key can supply at most one CH comparison. Therefore the other two CH pairs must occur at the two remaining fitting keys. Since H is already marked there, C is clean.

The resulting CV comparisons at those keys are also equal-length and do not fit, because every fitting pair uses F as its clean side. H and V each fit F outside their own mark, but fail against clean C; C and F therefore disagree in at least one known position outside the mark of each comparison. Those positions need not be the same. Thus **all eight** fitting keys admit four records: six have three marked plus sole clean F, and two have marked H/V plus clean C/F with C and F giving incompatible comparisons.

There are consequently 26 eligible pairs at the eight fitting keys: 22 fits and the four CH/CV nonfits at the two keys with clean C. The three nonfitting keys contain the other six pairs. Their equal-length CH and HV comparisons are together at the sole such key; the other four pairs are unequal-length CF once, FH twice, and FV once. The replay tests these implications on the full anonymous role/equal-length restrictions; it does not assign the remaining shapes to actual locations.

The f75 result and the f68 result distinguish *repeated fitting comparisons* from repeated independent clean confirmations. Neither establishes where a physical mark belongs, whether two editors actually marked the same offset, or a correct symbol or word.

## Replay

`node replay.cjs | diff - expected.jsonl`

The source-free replay enumerates anonymous witness-role multisets and residual role/length constraints, not numbered positions, words, or actual spellings.
