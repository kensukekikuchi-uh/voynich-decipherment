# C979–C984: which position-rule observations are missing?

Use only the archived anonymous reductions in `experiments/c323-positional-proxy/README.md` (SHA-256 `dfe8bbc4fdcf5d26b7d2d267ad39e957e97c3c77b5c0c622043734a0acc95f88`) and `expected.jsonl` (`b8b0775e51a37b072b22ccf45c2f7d1fda4726f2778a9a7a98d19843a206f439`), and `experiments/c327-positional-reliability/README.md` (`bc5c79a7a504ead4bfd459ea815d8b9222694451dcf9e0344fbe2bca563db0e7`) and `expected.jsonl` (`3bba374a1836019e2ad26564716245a366d0b8c7edc4e394ed70ae2a19191e38`). No historical file, recurrence candidates, or observed word is reopened.

## C979: identify the shared requirement before counting missing pairs

The seven frozen position pairs have seven different hypothetical nonfinal characters X and the **same** hypothetical strictly final character Y. The old rule counts violations first, even when the other role is unobserved. A nonfinal Y anywhere in an admitted new witness would therefore contradict all seven pairs. The archived comparison rows have at most one contradiction each among the six tested records, so there is no recorded wrong-position Y in these admitted samples. That does **not** establish that Y occurs in every sample, or that the actual manuscript glyph has that rule.

Across f75r C/F and f68r H/V/U/R together, exactly two of the seven candidate pairs contradict a constraint. Five are not contradicted but all lack required coverage somewhere. C/F, H/V and U each contribute one contradiction; those overlap into two candidates, and which groups share the contradiction is not given. The five surviving status checks with missing exposure count missing opportunities rather than established alternative readings.

## C980: count missing attestations for roles, not missing candidate rows

For a role in a given witness, define its exposure as the number of distinct admitted word types with an occurrence in the required position. At a floor of q, the missing amount is max(0,q minus that exposure). Count Y once per witness, shared across the five surviving pairs. A new word of the right shape can attest several standing roles as well as Y. This unit is a **distinct-word attestation counted for one role and one witness**, not a number of pages, requests, physical edits, or necessarily distinct newly discovered words.

| Already fixed comparison | Additional attestations to reach floor 1 for all five | Additional attestations to reach floor 3 for all five |
|:---|---:|---:|
| f75r C and F | 0 | 0 |
| f68r H and V | 0–2 | 1–25 |
| f68r U | 0–1 | 1–13 |
| f68r R | 1–6 | 3–18 |
| Combined comparison | 1–9 | 5–56 |

The H/V and U batches have five floor-1 passes out of six noncontradicted candidates in their own samples. Thus Y is attested in each H/V/U witness. C325 also counts two distinct V words ending in the shared Y under its stricter stem screen, so V’s broader positional cohort has at least two such types. Of the five globally noncontradicted candidates, at most one can be missing its X exposure in U; in H/V at most one candidate is missing but it could lack X in either or both witnesses. None of the old H/V passes, and none of the U passes, reaches floor 3 on all roles for that batch. In each batch, either a positive but sparse Y blocks that criterion, or each candidate lacks some needed X exposure in that batch. The largest deficit allows one surviving candidate to lack X in U, and one to lack X in both H and V, with each of the four others having one X example in each relevant witness and Y having one in H and U and two in V. The six not contradicted in C/F all already meet the higher floor in both those f75r witnesses.

The bounds follow by enumerating role counts truncated at three, allowing only the stated positional marginals and C325’s direct per-role lower count. It does not rederive or impose the archived artificial rotation expectations. At the lower endpoint for H/V or U, the one missing floor-1 candidate can be the other, globally contradicted candidate, leaving all five eligible at floor 1. At the higher endpoint one of the five is the missing candidate in each batch. The anonymous role-count examples can be realized abstractly without asserting actual shared glyph identities or record positions. No acquired word or actual exposure count is added.

## C981–C984: the most informative next question in R is about the shared role

R has only r2 records, with 20 admitted distinct words in its archived sample. It yields zero contradictions and no fully exposed candidate. If **Y has any final occurrence in R**, zero exposed pairs forces every X to be unobserved in its permitted position in R. Five candidate-specific X attestations would then be needed merely to reach floor 1 for the surviving five. If **Y has no final occurrence in R**, one Y attestation plus zero to five X attestations could reach floor 1. At floor 3 the corresponding R ranges are 15–17 (Y already attested) or 3–18 (Y not attested). This is why checking the single shared Y role before counting five candidate failures would be more diagnostic than treating all five as separate rejections. The archived counts do not identify which R branch is real. A check would need the already frozen identity of Y, which the current anonymous projection does not name, and the same admissible cohort definition. Anything beyond the current projection would need separate authorization; neither a new Y chosen using R nor a new cohort would answer this frozen question.

At floor 1, if R is set aside, at least three and at most all five noncontradicted candidates already have both roles observed in every remaining witness: U can leave at most one candidate incomplete and H/V at most one, whether or not it is the same candidate. At floor 3 leaving R out still does not give any of the five full exposure, because the H/V and U batches themselves each have zero. Setting aside R therefore changes the exposure requirement, not the observed positional rule or its meaning.

These are conditional deficits for a fixed positional proxy. Correct-position exposures do not establish alternation of two forms, a shared sound, a language, or a manuscript reading. The H/V and U conclusions here refer to the respective f68r test batches, not to independent copies of the manuscript or to the f75r training set.

## Replay

`node replay.cjs | diff - expected.jsonl`

The new replay generates anonymous role-count states only. It neither accesses old code nor reads or emits original words, character identities, sections, or candidate label positions.
