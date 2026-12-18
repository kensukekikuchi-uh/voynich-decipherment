# C1061–C1066: a one-character ordinal cannot cover all 28 admitted star positions even if the witness and slot vary

| Pinned archival unit | README.md SHA-256 | expected.jsonl SHA-256 | replay.cjs SHA-256 (static only) |
| --- | --- | --- | --- |
| `experiments/c501-site-disagreement-and-consensus/` | `1b81a70dcbca73826cab1bdbf828abc4f8fcfd490d5b1e889cc3f4afee3b0d04` | `3fb00f31f62d4bca857ed33aaa1e5b1d299770ad6e896562a4a7dc3b4d15a492` | `d82ec110faefc8d1048a4d35678a6cf07cdbb0239e5b2ee5fdadaad2d0dc2cfa` |
| `experiments/c287-seven-star-label/` | `e6f070a495c9572878dd556d06559a20a753fc6eb21c461fc3416fe1d3b91b0f` | `31266ac4a4cf40fb66cd6b0d89038ae9ae4d543cba6926ddd6be6db55d2d7057` | `82136283995492ed25a53dedc5ada92ef80e09cd123dc4c97c356cecd5920bac` |
| `experiments/c323-positional-proxy/` | `dfe8bbc4fdcf5d26b7d2d267ad39e957e97c3c77b5c0c622043734a0acc95f88` | `b8b0775e51a37b072b22ccf45c2f7d1fda4726f2778a9a7a98d19843a206f439` | `23eb10adfdb09552c08ac1d4c05167503068fb8ffb351a6a2657af5486f4e60c` |
| `experiments/c327-positional-reliability/` | `bc5c79a7a504ead4bfd459ea815d8b9222694451dcf9e0344fbe2bca563db0e7` | `3bba374a1836019e2ad26564716245a366d0b8c7edc4e394ed70ae2a19191e38` | `a1f42cb8b18f29fa7e0da8f967fb683ac3de0f52523872e8f119c725c21c59d9` |

C1019–C1028 concerned one version's 26 admitted labels and one character of the terminal word. Widen the test to allow an arbitrary position and version per registered r1 location. Distinct local ranks still need different single lowercase ASCII code values. The model does not require the same code to restart or continue on any other panel. Having a code interpreted with additional cues, multiple characters or a different alphabet is outside it.

## C1061–C1062: the enlarged eligible set exceeds the alphabet

C285–C288 and C501–C506 pin the same set of admissible r1 S records. C501 gives exactly one registered position with no admitted record, three with exactly one, one with exactly two, and 24 with all three available versions. Thus **28 of 29** registered positions have at least one pure complete label in H, U or V. If the selector may choose any character position of any of those admitted labelled recordings, it can still emit at most 26 different ASCII values. Its one-to-one ordinal code therefore needs **at least two exceptions among the 28 admitted positions**, even under that more permissive rule. The remaining position is unscored, not a third observed failure. The assignment providing the maximum coverage and the exact use of ordinal values are not observed.

## C1063: using H or V only and selecting the last character gives a stronger bound

H and V each admit 26 labels. They overlap at the 24 triple-admitted positions, plus possibly the sole two-version position if it is H/V. Their union therefore has either 27 or 28 positions. The fixed C323 method and the C287 method have the same r1 canonical pin, S-record admission and complete ASCII label gate. C323 splits the complete admitted labels at dots, so their terminal words belong to the corresponding held cohorts. The seven distinct standing candidate letters without contradiction at C323's floor one never end a held H or V word. This includes the one candidate that lacks exposure, because positional contradictions were checked first. The H/V selector therefore has no more than 19 distinct last-character values even when allowed to switch versions for each position. It needs at least eight exceptions if 27 sites are admitted or at least nine if 28 are admitted.

If an H/V-only procedure is required to cover all 28 locations eligible in any witness, counting an inaccessible H/V slot as a failure of that procedure, it needs at least nine total exceptions. This is a coverage requirement, not an observation on the missing H/V reading. If U can be used only where H and V are both inadmissible, it adds one position or none, respectively. It can add at most one new value per added position. It cannot eliminate the eight-or-nine lower bound for that fallback rule. Actual character identities and per-site admissible choices need not be opened.

## C1064–C1065: using U freely helps the theoretical ceiling, but not enough

C327 checks the **same floor-five family of seven standing choices and one common sitting choice** as C323. The methods pin the same canonical r1 input and admit the same complete S labels before splitting them at dots. Exactly one of the seven has a positional contradiction in pooled H/V, and exactly one in U. The identity of those contradicted candidates need not be the same. At least five of seven therefore have no contradiction across all three, leaving at most 21 distinct last-character values. Thus unrestricted use of any H/U/V terminal needs at least seven exceptions among all 28 admitted positions. If the same candidate is removed in H/V and U, six remain without contradiction and the bound rises to eight. The old combined count includes more witnesses and the f75r comparison, so it does not decide which case holds here.

All noncontradicted pairs share the same sitting candidate; its character is absent **before** word endings across H/U/V. If the chosen character must be nonfinal **within the terminal word**, the alphabet falls to at most 25 even when the specific nonfinal position and witness can vary, forcing at least three exceptions among 28. This does not apply to the end of an earlier word in a multiword label, or to a rule that may sometimes choose the final character of that terminal word.

## C1066: limits

These are capacity limits on the frozen ASCII transcriptions and distinct local ranks, not an identification of a physical numeral or a verified example of a mistake. They do not rank the historical renderings, infer a rank from a shape, or determine whether any number is written. Ineligible forms and the unscored position remain outside the observed cohort. Other panels, unknown physical registration and the independently missing semantic answers are untouched.

`node replay.cjs | diff - expected.jsonl`

The new replay uses only anonymous occupancy summaries and anonymous candidate count structures. We inspected older code statically for the canon and admissibility checks, without running it or reopening any data.
