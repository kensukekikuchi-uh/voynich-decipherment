# C426–C431: does a leading form identify a boundary elsewhere?

Some two-character forms recur initially, but the evidence does not establish a reading or a common boundary rule. One held-panel comparison fails to show the trained initial tendency. The same trained form is more often initial than expected under a simple rotation control in a different historical field, yet a first-letter-conditioned check is underpowered. In a limited editorial boundary check both cues miss most known cuts.

Use the held historical files [f75r](https://voynich.nu/q13/f075r_tr.txt), [f68r1](https://www.voynich.nu/q09/f068r1_tr.txt), [f68r2](https://www.voynich.nu/q09/f068r2_tr.txt), and [f68r3](https://www.voynich.nu/q09/f068r3_tr.txt), with `node replay.cjs F75R F68R1 F68R2 F68R3`. The replay verifies normalized whole-file digests, makes no network or file changes, and prints anonymous counts only. Historical labels such as S and X designate transcription fields, not identifications of figures. Strict literal and within-word synchronization-padding-removal arms remain separate.

## A fixed f75r cue does not resolve the observed alternative cuts (C426)

The C418 padding sensitivity contains two intervals with identical joined letters and different editorial cuts. The cue originally selected on lower-numbered f75r P forms — or just its first symbol — would predict a cut immediately before an internal occurrence, without wrapping. The train-side interval has two contested gaps and the held-side interval one. Neither rule predicts any of these. This is **lack of a cue opportunity**, not an adjudication of an originally correct boundary. The strict arm has no qualifying interval.

## One historical S field to the other (C427–C428)

In f68r1 and f68r2 S, use complete same-number H/V identical one-word forms of at least four characters. Select a motif only in one panel's training types for first/last position, then omit those literal types from the other panel's test. The test requires 15 novel types and five with an opportunity under independent artificial cyclic rotation. The family factor is fixed at four.

Only the r2-to-r1 initial branch is testable in each padding arm. Of 19 strict target types, six have an opportunity but **none** begins with the cue (expected 205/252 under rotation; upper tail one). The six actual occurrences are internal linear adjacencies, not wrap-arounds. If using only genuine adjacent pairs, expected initial count is 793/840 and opportunities remain six; this follow-up is descriptive, not another significance test. Other directions or edges lack the required held types or cue opportunities. The two fields come from one physical folio, not independent historical replications.

## A different field and a different folio (C429–C430)

Freeze the initial motif learned from strict r2 S and test the conservative H/V-agreeing f75r P pool after excluding previously seen S forms. The smaller f68r3 X pool is separate. On strict f75r there are 54 target types and 15 opportunities, of which eight begin with the cue. The expected count is 149/56 under artificial independent cyclic rotation, with exact upper tail 60242009/32659200000 (fixed factor two yields 60242009/16329600000). No opportunity depends on wrap. The X pool is below the word-count gate, not a scored negative.

Conditioning after discovery on each word's observed first character raises the f75r expectation to seven, with **only two** variable-probability types (five required). Therefore the compound-specific conditional test is unscorable. The appearance of the two-character form near the same edge across fields does not establish a shared sound, meaning or origin.

## Boundary recovery in already agreeing f75r text (C431)

On f75r rows numbered above 23, keep conservatively aligned H/V fragments and consecutive agreeing complete words of at least four characters. Apply two different exclusion lists: for A, every lower-numbered f75r training type from either notation arm; for B, every previously encountered S type in either r1 or r2 from either arm, including the r1-held types. A rejected slot or a fragment boundary breaks a string. Check all internal character gaps against the shared editorial cut, and predict a cut just before the cue or its leading symbol. These are the strict results using the full two-character cues:

| Fixed source of cue | Predicted cuts | Agreed cuts found | Agreed cuts available |
| --- | ---: | ---: | ---: |
| Lower portion of f75r P | 5 | 5 | 11 |
| f68r2 S | 6 | 2 | 35 |

Under bang removal the corresponding counts are 5/5 out of 12 and 3/7 out of 42. The leading-symbol-only baseline finds the same numbers of cuts, with five and nine predictions respectively in the strict arm. The target type exclusions differ by cue, so these raw fractions are not a head-to-head performance comparison. The displayed confusions use all interior gaps, with missing two-character lookahead counted as no positive prediction; the replay also records lookahead eligibility. These are exploratory checks on a small set of already agreeing editorial boundary labels. They do not verify original page orientation, word meaning, or any character's value. No cue identity, raw words, placements or maps are released.

## Compare both cues on one evaluation pool (C432)

For a descriptive follow-up, exclude the union of the two exclusion lists defined above so the two cues face exactly the same accepted chunks. For each cue width, test both individual rules and their fixed union and intersection. Count all gaps and report separately the common denominator with enough forward lookahead for either two-character check. Treat actual shared editorial dots as reference labels, not unknown original page positions.

On the strict common pool there are 11 shared cuts. With the full two-character cues, the f75r-derived cue hits five with no false positive; the r2-derived cue hits none and proposes four false cuts. Their union still hits five, now with four false cuts. Their intersection proposes none. The padding arm has 12 reference cuts and the same five hits, no added hit from the r2-derived cue, and four false cuts for the union. The leading-symbol-only combination also contributes no additional correct cut. These counts answer whether the two cues offer complementary coverage in these finite records, not whether they should be applied as a decoding algorithm.
