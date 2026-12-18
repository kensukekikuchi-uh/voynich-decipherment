# C1034–C1038: one exceptional registered leaf cannot shield all 11 literal-recurrence failures

An exact label-to-prose recurrence model could allow some local exceptions: any frozen comparison touching an exempt source or target registration need not match. The paired archive contains enough information to test how many exemptions this specific model would need. It cannot tell which labels or illustrations actually correspond.

Use fixed `experiments/c243-herbal-label-anchors/{README.md,expected.jsonl}` only. The file SHA-256 values are `41b44ef4c6660c24191b827eb014bdbf0ffe0f570c59973885185800041e39ce` and `4f01f3aad3ff6580511668b9bd855e234fbbd7b835587b00533cfd61cdacb0b0`, respectively. This audit did not fetch or consult any original data or run the old replay.

## C1034: maintain both comparison classes

C244 tested all admitted plant-label (Lf) words in each small panel against the pure P0 words of a large proposed herbal face. This was deliberately more permissive than finding a particular plant's label on a small drawing. Nine distinct target registrations are associated with four panels in the same registered leaf-number group; the panel degrees are 2, 5, 1, 1. All nine have at least one admitted source and target word in each edition and record zero exact overlap. C246 separately tested one particular pure plant-label word on each of two other small leaf groups, against the same tenth target group. Both are eligible in all three editions, have target sizes 50, 61 and 52 by edition, and give no occurrence. The registration, direction and absence of target overlaps between the two classes follow from the archived nine rows and two direct tests, not from matching word counts.

This gives the same 11 failing registered comparisons **in each edition**, not 33 independent failures. A broad source inventory is not statistically interchangeable with one pinned label. In the two direct tests the target prose inventory is reused; the two source labels' equality to each other was not measured. The model below simply stipulates an exact recurrence requirement for every nonexempt frozen comparison. If it does not apply to a class, the combined conclusion does not apply. The two classes' overlap with any semantic truth is unknown.

## C1035: registered leaf-number groups

Exemptions correspond to a vertex cover of the failing edges. The two disjoint components are a single source group with nine different targets, and two other source groups sharing one target. One exemption covers at most nine edges and leaves at least two failures. To cover all 11 the only pair of exemptions consists of the nine-target component's source group and the two-source component's target group. The sharp minimum numbers of failures left at budgets 0, 1 and 2 are **11, 2 and 0**. This is a test on the registered grouping, not a finding that two physical leaves are wrong or that they could be fixed.

## C1036–C1037: changing the exemption unit or side

If exemptions apply only to a registered panel instead of a whole leaf group, the broad edges split into four components, with degrees 2, 5, 1 and 1; the two direct edges remain a fifth component. At budgets from zero through five the sharp uncovered counts are **11, 6, 4, 2, 1, 0**. Covering all requires five exemptions. There are four minimum sets because either endpoint may cover each of the two isolated one-edge components. If at most one failure is allowed in **each** class, two leaf groups or four panels still need exemption. This per-class condition is different from leaving any two failures overall.

The one-sided minimum for complete cover, with exemptions only on sources, is three leaf groups or six panels. On targets it is ten at either granularity. These comparisons ignore whether a word-level repair could make any of the exempt edges pass. The counts are for this exact recurrence requirement and registered graph only.

## C1038: what remains unknown

No label-word meaning, identity of a botanical referent, glyph, edit, or new physical registration is inferred. Omitted labels, variants, inflection, different word classes and other semantic readings do not have to satisfy the frozen literal condition. A separate, independently grounded incompatible trait could in principle eliminate a referent candidate, but the necessary record has not been examined and no such assumption enters the graph.

## Replay

`node replay.cjs | diff - expected.jsonl`

The replay checks the fixed anonymous margins and enumerates exemption sets for the anonymous registration graph. It does not look up any registered address, word, image, publication, or original manuscript.
