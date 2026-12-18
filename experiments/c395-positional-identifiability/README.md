# C395–C397: when does a four-word position test have enough evidence?

The strict historical H/V test did not have eligible alternatives against which to test position discrimination. A separate known-position test in one fixed Latin edition shows that the same invariant can identify a known source position when the transformation exactly preserves it. One artificial changed letter can make that correct position unassessable. These are different experiments; none supplies a plaintext reading of the manuscript.

## Inputs

Run `node replay.cjs F75R F68R1 F68R2 F68R3 MACER_JSON`. Use the four held historical files [f75r](https://voynich.nu/q13/f075r_tr.txt), [f68r1](https://www.voynich.nu/q09/f068r1_tr.txt), [f68r2](https://www.voynich.nu/q09/f068r2_tr.txt), [f68r3](https://www.voynich.nu/q09/f068r3_tr.txt), and the [fixed Macer edition JSON](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer_complete.json). The historical inputs are pinned as whole normalized text files: discard one initial UTF-8 BOM, normalize CRLF to LF, and hash the physical lines with a final LF. The edition is pinned by its exact bytes. Use the same normalized 77 chapter bodies after the first-word removal as the existing C385 study. The program has no network or write behavior. The archive contains only code, aggregate results, and digests.

## A known editorial location, but no discrimination test (C395)

In each of the two H/V versions, find eight inner-dot slots within a single P physical fragment: the first and last two readable words are the outer key. Do not inspect the four center spellings, lengths, or readability to choose the key. A key must occur once in each version of the **same numbered P row**, over all its fragments, and the same fragment ordinal must contain both. If several qualify, retain the first H key and use its paired location in both directions. This is alignment by editorial location, not independent ink or writer intent. No change to key or alignment when the center is unreadable.

Three held f68 sections have no bilateral H/V P comparison. On f75r both versions have 46 numbered P records, six reciprocal and same-ordinal outer keys, and three numbered rows with a fixed key. At the fixed positions two centers are jointly readable and have the same ordered four lengths. Neither has another P number with those lengths, in either direction. Removing documented editorial padding `!` in the centers and candidate slots only makes one additional center comparable, so one anchored row has at least one alternative at another P number in each direction. The two directions reuse the same anchored row; they are not two independent cases. The preregistered minimum was ten distinct comparable P numbers per direction. Hence no claimed literal-versus-injective comparison; a missing alternative is not a successful recovery.

## Genuine location within one edition (C396)

The known positions here are all 13,670 contiguous four-word spans of the Latin edition, never crossing a chapter boundary. A hypothetical injection on the alphabet, with arbitrary letter order within each token, preserves the multiset of four-slot per-letter multiplicity vectors. It also preserves slot lengths. Compare each known position against all in-chapter candidates from the entire edition under a fixed geometry; count identical spellings at different locations as separate candidates. Gaps of 1 to 3 include contiguous positions; each distinct four-position path is a separate candidate. The four categories in `uniqueSameOtherBoth` are no alternative, alternatives only in the same chapter, alternatives only in other chapters, and alternatives of both kinds.

| Candidate universe | Candidates | Known positions unique by lengths alone | Known positions unique by full multiplicity-vector multiset |
| --- | ---: | ---: | ---: |
| Four consecutive words | 13,670 | 2,368 | 13,451 |
| Successive token distances from 1 to 3 | 362,853 | 135 | 13,301 |

All genuine positions are included by construction, and their uniqueness requires no translation or learned training rules. This measures distinctiveness **conditional on an exact reference and exact transformation**. It is not independent witness comparison, historical alignment, or evidence that the manuscript used this transform. In particular, C389 finding no corresponding position in this reference does not imply no possible manuscript plaintext.

## One controlled letter change (C397)

For every real position above, choose every character occurrence in its four words and replace it with each of the other 25 ASCII letters. At the known true location only, test whether the four local multiplicity shapes still match; this is required before calculating the C390 minimum distance. If they match, then test the four-slot multiplicity-vector multiset. When local shape survives but the latter fails, minimum distance is exactly one: the planted edit supplies an upper bound, and exact compatibility fails. This is a uniform artificial sensitivity test, not a reference transcription error model.

Of 7,979,150 planted alternatives, 2,906,496 renditions (36.4%) make the true location locally unassessable. Of the rest, 1,170,992 retain an exact common map and 3,901,662 have minimum one. These are outcomes at the true position, not false-alternative rates or prevalences of historical misspellings.
