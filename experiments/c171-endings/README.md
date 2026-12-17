# C171-C | How much of a proposed spelling transfers between two published families?

The end of a proposed Italian form can be recovered for **4 of 8** rows in one table by looking up the end of the input in the other table. In the reverse direction it is **5 of 10**. The first figure is the best possible if the eight target endings can be reassigned arbitrarily. It does **not** identify the beginning of the proposed word or independently validate a reading of the manuscript.

## Evidence and scope

Source: Léon Fernando Vlegels, [Handoff Document](https://github.com/leonvlegels/Voynich/blob/main/Handoff.md), sessions 1–11, 2026, *Major paradigms*. Only its two named tables, not a live manuscript transcription, an author's program, corpus, dictionary, or unattested forms. The rows and proposed divisions had already been seen; treat this as a consistency check of examples selected for presentation. Reused appearances are not independent tests. A separate single-examiner trial about a line is **not** included here.

* Q: eight entries in the qok paradigm. Remove qok on the input side; on the proposed Italian side remove acc or occhi, recording which class it was. The latter class comes from the **answer**, never from a classifier.
* T: ten entries in the stare paradigm. Remove respectively ot or qot on the input side and st or ost on the proposed Italian side.
* Spaces within a proposed Italian ending do not count. Apart from one-space normalization for the input hash there is no character insertion, vowel adjustment or similarity threshold.
* For each source-family input ending, tabulate every proposed output ending exactly as above. Predict the sorted distinct output set for each input ending in the other family. Target output is for scoring only.

| Direction | At least one candidate | Correct ending | Sum of displayed frequencies, correct / all |
|---|---:|---:|---:|
| T to Q | 5/8 | 4/8 | 903/1,549 |
| Q to T | 6/10 | 5/10 | 620/1,035 |

Every nonempty list is a singleton. For the T to Q direction, the correct beginning supplied by an oracle restores 4/8. Always choosing the first beginning restores 2/8, always choosing the other also restores 2/8. Offering **both** restores 4/8 but proposes ten forms for five positions; none of the four hits is a unique choice.

## Conditional checks

Reassign the eight proposed Q endings by row ID, keeping each receiving position and its frequency in place. Count how many positions' predicted sets contain the assigned ending. Enumerate all permutations including the original, and check the full histograms by a second, subset-based assignment DP. Restrictions on exchange are equalities of attributes of the original rows, not fitted labels.

| Exchange only if same ... | Assignments | At least 4 hits | Smallest attainable inclusive upper fraction |
|---|---:|---:|---:|
| unrestricted | 40,320 | 24 | 24/40,320 |
| proposed beginning class | 1,440 | 24 | 24/1,440 |
| proposed ending length | 8 | 1 | 1/8 |
| both preceding attributes | 2 | 1 | 1/2 |
| input ending length | 24 | 2 | 2/24 |
| input and proposed ending lengths | 4 | 1 | 1/4 |

The unrestricted histogram also shows **exactly four** matchable input/output row pairs in the entire 8 by 8 grid: its first moment sums to 20,160 and each grid cell occurs 7! times. All four are present in the reported order. This does not establish productivity on any new word. The prespecified joint diagnostic required upper fractions at most 1/20 in the unrestricted and the beginning-class-plus-output-length checks. The second comparison has just two permutations. **It cannot reach that threshold**, even for an optimal assignment. A failed joint flag here is not evidence against the language. No exchangeability claim, adjustment for example selection, or historical significance level is made.

## Replay and checks

Node 22 or later, from this directory, offline and read-only:

    node endings.cjs --toys
    node endings.cjs --aggregates
    node endings.cjs /path/to/lawfully-held-rendered-handoff.txt

The last mode expects a local text rendering including the document title, byline and session label plus the two tables through the next heading, with vertical-bar-separated columns and the displayed frequency multiplier. It does not fetch or store that text. Missing fields or changed digests stop the check. The first two modes test synthetic examples and the checked-in numerical record; they do not re-read or authenticate the source.

The two independent extractions used the same visible source. The first independent parser did not identify the rows and its limited retry did not capture the auxiliary section. On a later approved reading of the tables alone the independent parser succeeded. Input hashes and frequency sums matched the original run. The common score recomputed from those tables matched the original run with the two auxiliary checks removed, byte for byte. Those auxiliary checks are **not** validated here. The two-direction prediction digest in this extract comes from the later independent run; the original four-way digest included additional predictions and is not compared or treated as interchangeable. The supplied reduced replay code omits the auxiliary cases. The common score SHA-256 is `f99bd8a4299161a9281cd5669599706af4e821e8aed4db74f8987d7dbe89994c`.

`expected.jsonl` is compact ASCII JSON, one LF per record. Line 1: Q/T hashes of [input, integer displayed frequency, proposed output] rows, two frequency totals and hash of the [T to Q, Q to T] candidate lists. Line 2: two direction summaries, four beginning choices (oracle, acc, occhi, both), six assignment summaries in table order, joint flag. A direction summary lists total rows, covered, number of candidates, ambiguous, correct, correct with a unique candidate, then frequency sums for total, covered, correct and correct-with-unique. Each assignment summary lists count, histogram 0 through 8, maximum, number at maximum, inclusive upper count, threshold indicator.
