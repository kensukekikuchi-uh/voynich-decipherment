# C880–C884: how much tiling ambiguity could the same fourteen writing units produce?

The premises are the fixed writing-unit inventory and anonymous f75r L shape/exposure constraints used in C875–C879. This is a bound **if** the words can all be tiled with no skipped letters and no tile crossing a token boundary. We count tilings for a prescribed orientation per word; choosing an orientation is not another tiling under this statistic. No actual exact parse, direction, character identity or meaning is reported.

## C880: at most two ambiguous words, or four total tiling choices

C291's unit grammar forces the coverage of h and of each i-run, leaves the other singleton-capable characters fixed, and allows alternate tilings only inside e-runs. Here every word has at most one doubled glyph type and no higher repetition, so a word is ambiguous exactly when there is an adjacent ee run, in which case it has two tilings. There are three doubled-type L words in the entire six-entry cohort: one among training and two held.

Under full coverage the four outside-training occurrences all have one glyph type. It must be doubled in at least one held word: otherwise it would appear once in each of the four held words, contrary to the two higher-map words sharing no glyph. If that new type is e, the training doubled word cannot be an ee case. If it is not e, at least one of the two held doubled words cannot be an ee case. Hence at most two ambiguous words and at most four complete tiling choices with a fixed orientation in each. The artificial e-novel example attains four choices; no actual label's segmentation was inspected.

## C881: the training-reversible condition narrows the two phrase structures differently

If all four training words tile in both directions and all eight words tile forward, C877 forces the only new type to be i. The doubled training type must be s: its single h requires s on both sides, and the other three training words are all-distinct.

- For the 9/8 length split, i occurs twice per held entry. The two high-map words are disjoint, so both high occurrences are in its doubled word. The low pair shares exactly one type: putting one i in each low word would also require n in both, so its two i occurrences must lie within the one doubled low word. Its doubled type is therefore i as well. Thus no word has an ee alternative and the total forward tiling count is one, **if** all pass.
- For the 7/10 split, i occurs once in the high phrase and three times in the low phrase. The low words must split those as one and two, since no word admits three of one type. Both low words must contain n too, so their overlap is exactly two (i and n). There can be at most one doubled e, in the low word with just one i. Thus full forward tilings number at most two. Toy fixtures attain both one and two.

## C882: the two-way penalty if the second forward tiling exists

Under the same training-reversible plus all-forward condition, two forward tilings are possible only in the 7/10 split with ee in the single-i low word. This word cannot tile backward, since that would require a second n although its doubled type is e. The other low word has two i occurrences, and the high word with i is all-distinct; neither can tile backward either. Thus at least three held words fail backward whenever the second forward tiling exists in this narrow case. In that case ee must occur in the low phrase's four-letter word. Otherwise its four-letter word doubles i and has one n and one other glyph; the six-letter word would have one i, one n, a double e and two singleton glyphs. Exactly i and n are shared. The two singleton glyphs exclusive to the longer word would give a factor of two instead of the recorded six. One artificial model attains three; the remaining fourth could also fail under other margins. All these conclusions use the old writing units as literal strings, not sounds or a transliteration of natural-language words.

## C883–C884: conditional failure locations and attainable endpoints

If all eight words tile forward and exactly one fails in reverse, the sole unseen type must be singleton-capable and the reverse failure must be among the training words. If the unseen type is i, the two held phrases already force at least one reverse failure each, independently of how the training words behave. If the unseen type is singleton-capable, h and i are both in the training inventory. Only one training word has a doubled type and could carry either h or i reversibly, and that word cannot carry both reversibly. Thus at least one training word fails. Synthetic profiles attain the one-failure case both with the first training word as the failure and with one of the other three as the failure.

In the high-seven/low-ten branch of C882, a total of two forward tilings is compatible with either three or four held reverse failures: the fourth held word may also carry an already exposed h and fail. The fixtures independently show both totals, rather than inferring actual failures from a mathematical lower bound.

## Static replay

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c290-biological-word-coverage/replay.cjs ../c750-l-label-shapes-and-overlap/expected.jsonl ../c862-withheld-phrase-profile/expected.jsonl ../c875-fourteen-unit-direction-bound/expected.jsonl > observed.jsonl
cmp observed.jsonl expected.jsonl
```

The prior C290 program is used only for its hash-pinned fixed inventory, not executed. The other inputs are the prior anonymous constraints. Dynamic programming is run only on explicitly artificial strings constructed from count-profile templates. Neither source words or glyph addresses nor the generated strings are emitted.
