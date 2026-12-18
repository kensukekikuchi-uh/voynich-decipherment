# C999–C1007: same repeated character does not locate the same doubled run

C362's older anonymous form summary records 22 one-mark fits across eight f75r P anchors; all use the same anonymous repeated character and have an exact run of length two in the clean F word. After removing the editorial mark from the marked words, the 22 fits yield four distinct pairs of a shorter form and its clean longer F form. Three pair types occur across C, H and V; one occurs in two of those codes. C995–C998 independently pinned the admission pattern: H and V are marked fits to F at all eight anchors, C is also a marked fit at six, and the other two contain clean C that disagrees with each marked record at some known position. Neither audit reads the original ink or chooses a true spelling.

Pinned input: `experiments/c366-transcription-rule-transfer/README.md` SHA-256 `83a3d9ed699eadf930fe9ba604105c7771bec375a9c19470a1200e9d6ab26742` and `expected.jsonl` `95c6ec593ff85a88860a4445440a396ef677e760870d58edb4b6dc731907f0f3`; `experiments/c990-marked-comparator-co-location/README.md` SHA-256 `3184ca5f9c5c72f09305d040533cd7e824d759c7d238a585021850568910fa84` and `expected.jsonl` `7dbf17bfbaccfdab0430ad91eddda8fcdb756e1088c9fb0101a12a642c1eba92`.

## C999–C1000: distinguish letter identity, run and offset

Fix one clean F word and the common completion character x. If deleting x at position i and at a later position j yields the same shorter ordered form, then every character from i through j in the longer word is the same x. Indeed, from i onward until j, equality of the two shortened words equates adjacent positions in the longer word. Conversely any two deletions within one contiguous x-run yield the same shorter form. In these fits every selected run is an exact double. Two distinct shorter forms for the same F word therefore correspond to two distinct exact doubled runs, not the two offsets of one run. If t different observed pair types share their F longer form, that form needs at least t doubled runs of the one character with separators, and at least 3t-1 characters in total.

This is about the old recorded, normalized words. The alignment filler is not evidence of one physically missing glyph. Matching shortened forms among editors localizes at most the run, not the chosen offset within its two equal slots.

## C1001: two cheap checks that would genuinely change the decision

The aggregate does not say how many different F long forms the four pair types use, or which version is missing from the one two-code type. Nevertheless:

- If there are four different F long forms, then all fitting records at the same anchor give the same short form after removing the mark. Each type then has H and V because every fitting anchor has both. The two-code type must therefore omit C and occur at one or both of the two anchors with clean C, not any of the six anchors with marked C fit.
- If the two-code type instead omits H or V, the other of H/V fits with that type at some anchor, while the omitted code still fits F there using another type. At least one such H/V pair must then mark different exact doubled runs of the same character in the same recorded F word. That word has at least five characters, and there can be at most three distinct F long forms among the four pair types.

An anonymous count of distinct F long forms or the omitted version for the two-code pair type could rule out some of these possibilities. Neither projection is in the input used here.

## C1002–C1003: exact anonymous role-pattern bounds

The replay takes the five possible partitions of four pair types into equal-long-form groups. In the all-singleton grouping there are four different long forms, while only one possible two-character long form contains the fixed character’s exact double run; that grouping therefore has some long form of length at least three. At each anchor each fitting code chooses a pair type from the same long-form group; across the six triples and two pairs it retains only assignments meeting the archived code support masks. A difference between H and V in an anchor counts as one differing H/V context in this construction. The number of such contexts is bounded as follows, without weighting the abstract completions:

| Pair types per distinct long form | Lower bound on the longest F form’s length | If the two-code type omits C | If it omits H or V |
|:---|---:|---:|---:|
| 4 | 11 | 0–8 | 1–8 |
| 3,1 | 8 | 0–7 | 1–7 |
| 2,2 | 5 | 0–8 | 1–7 |
| 2,1,1 | 5 | 0–6 | 1–5 |
| 1,1,1,1 | 3 | 0 | impossible |

These are sharp endpoints in the stated anonymous support model. Considering disagreement between any fitting codes, rather than just H/V, can widen the upper counts in the [2,2] and [2,1,1] cases when H or V is the missing code; the replay keeps that distinction. A longer word could contain other double runs that are not observed in the old pair types. No actual type allocation, offsets, historical writing forms, sound or corrected mark is recovered.

## C1004–C1007: an exact conditional cross-check for the other normalization experiment

C366's training comparison also uses f75r H/V but does not simply reuse the eight C362 anchors. It includes owned continuation fragments and reasons about flanks after removing padding, which can change whether a flank pair is unique. It reports 111 equal-length center comparisons, of which 105 are identical, and seven unequal character positions in their alignments. It follows that five of the six nonidentical pairs have exactly one character mismatch, one has exactly two, and none has three or more.

Suppose an old fitting anchor is independently shown to join that later training set with the same numbered locus, anchored occurrence and both padding-stripped center forms. The two old short forms come from deleting x in the same longer F word at positions i and j. Their Hamming distance is the number of changes between adjacent characters in the segment from i through j: outside that segment the shortened words are aligned, and inside it one side is shifted by one. If the two x positions are in different runs, the path leaves x and returns to x, so the distance is at least two. In the unique available distance-two case it leaves x just once and returns just once, so the two exact double runs must be adjacent x-runs separated by a homogeneous run of one other character. This is about the extracted, normalized representation, not an assertion about actual marks or handwriting.

Therefore **among the old anchors that actually join**, at most one can have H and V shortening different x-runs. If k old anchors join, at least max(0,k-1) have H and V producing the same short form. If all eight join, at least seven share the run; if the earlier two-code type additionally omits H or V, the alternative-run anchor then exists, so it must be exactly one and must be the unique distance-two pair. None of the join conditions is demonstrated by the two anonymous archives.

A minimal next anonymous check is whether that one distance-two training key joins a C362 fitting anchor with both same normalized center forms. If it does, it proves the joined H/V different-run case under this model. If it does not, any other joined keys share their respective H/V short forms; unjoined keys stay unresolved. It is not necessary to reveal or re-read a manuscript word to state the new implication, and no join or physical letter was actually observed.

## Replay

`node replay.cjs | diff - expected.jsonl`

The replay uses only the counts and anonymous groups above, plus an artificial small-word check of the deletion and Hamming identity, with no file input, word text, or older replay.
