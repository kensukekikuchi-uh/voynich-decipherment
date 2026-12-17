# C143-R | Are the two published rooster tables directly comparable?

**No, the full letter strings differ.** A length comparison alone would understate the difference. [Jorge Stolfi, 24 August 2026, #801](https://www.voynich.ninja/thread-4746-post-90141.html) gives a table with two kinds of marker. [8 September 2026, #834](https://voynich.ninja/thread-4746-page-84.html) brackets fifteen candidate spans. These are public comparison texts, not diplomatic manuscript sources.

- Han: the first table labels 72 slots and its numeric columns also sum to 72. Its actual cells concatenate to **75**. One gap ends in three more characters than indicated, equal to the initial title. Deleting only that surplus as a diagnostic gives precisely the September 72 characters. The direct, uncorrected unit edit distance is three.
- EVA: the first table has 53 marked plus 318 intervening letters, **371** in all. All eleven numerical gap lengths agree with the literal cells. September has 361 letters. Unit insertion/deletion/substitution distance is **21**, not merely the length difference of 10. We do not transfer coordinates between them.
- On the hypothesis of a direct comparison with **five times** each Han gap, the reported signed differences agree on four of eleven rows in every version tested. Using nominal Han lengths, the absolute disagreements total seven (maximum one); literal lengths give 20 (maximum 14). The source's intended coefficient, rounding, and revision choices remain unresolved. This is a test of the specified formula, not a finding of miscalculation.

The registered eight-of-fifteen selection test **does not run** (R = [0]), rather than failing on eight markers. No cross-version repair was allowed in that test. The separate [C126](../c126-selection/) September-only enumerations stand.

## Verification

Two implementations independently extracted the two public displays. Each froze inputs before comparing. The primary's first parser stopped at the first Han row because of an ideographic space, before it had assembled a source. We amended whitespace handling and reacquired the same two displays. The six input digests and complete result bytes agree. Original protocol SHA-256: 3d83478173ec79705c59dc95e4f52841e86bc35de34a806aadbebaea030394a7. Independent comparison digest: 50bab524bee16a4c8706483e6fd0655a143d0955e7b5fbb0de48e8f7300c83db.

Offline, Node 20+ from this directory:

    node tables.cjs --toys
    node tables.cjs --aggregates
    node tables.cjs AUGUST.txt SEPTEMBER.txt

Use your own lawfully available UTF-8 extracts. The first file follows the **displayed line labels** of the archived public search rendering: prefix the Han heading containing 72 with L40: and the eleven rows with L41: through L51:, then the letter heading containing 371 with L54: and rows L55: through L65:. For Han give first the gap count and gap text; later rows give the two counts, marker and gap. Keep title repetitions. For letters give optional marker (absent initially), gap count, signed parenthesized difference, gap. Use whitespace between fields. The second file contains the continuous Han sequence on one line, the lowercase bracketed letter string on another. Line labels are input formatting only, not manuscript line numbers. No network requests, saving or text output. The preserved aggregate JSONL records the two row-table commitments, their concatenations and the two September commitments, then H/E/T/R as above. Commitments over tables use compact ASCII JSON plus final LF; over plain strings use UTF-8 without LF.

We verified the primary logic on actual public displays in V8; the offline Node wrapper's arithmetic and toy paths were separately tested with in-memory aggregate data. A fresh external text-file replay has not been run. Inputs, mark coordinates and individual row results are not distributed.
