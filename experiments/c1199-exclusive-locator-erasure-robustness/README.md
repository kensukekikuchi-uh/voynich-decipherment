# C1199–C1204: an exclusive-trigram locator can abstain under missing letters

From the fixed known Latin calibration C1194–C1198, use only its published counts and definitions: `experiments/c1194-chapter-exclusive-trigram-control/README.md` and `expected.jsonl`, SHA-256 `33482b910909e22446c10fa07acb5e03d94db3d9541a1a9c47c715ff88644dc7` and `7b086fa3e065278773d2d55c2b6daef70b5bff17e61de8ef45cc4af33c4e0544`. The exact-own-positive stratum consists of 43 headings; 10 return their own chapter from the already indexed true chapter bodies and 33 already abstain. The 10 returning headings collectively have 17 chapter-exclusive trigram **position incidences**. No original chapter, spelling, position, or old replay is an input.

## C1199–C1200: missing, not replaced, positions

Freeze each heading's spelling and its exclusive-trigram index. An unreadable character deletes all scanned trigrams that cover that position without joining across the gap. It creates no new hit. Every remaining exclusive trigram in these ten targets still points to the same true chapter; only the ability to answer is at issue.

For one deletion, a heading is guaranteed to keep some hit exactly when the earliest and latest exclusive-trigram starts differ by at least three. Otherwise their spans have a common character position whose erasure removes all hits. If the starts are separated by at least three, the extreme trigram spans are disjoint and no one position can erase both.

For up to r deletions, the exact criterion is at least r+1 pairwise disjoint exclusive-trigram spans. The minimum number of positions hitting every interval equals the maximum disjoint-interval count. To see this, repeatedly choose the rightmost position of an interval with earliest right end and remove all intervals containing it. Every interval left starts to the right of that point, so the selected intervals are disjoint. Any all-hit set needs at least one point in each selected interval, and the constructed hitting set uses exactly that many. This criterion uses positional occurrences, not just the number of trigram spellings.

## C1201–C1203: what the aggregate can bound

A heading robust to r deletions needs at least r+1 original positional incidences, while all 10 responding headings need at least one. With only 17 incidences, at most floor((17-10)/r) of the ten can be robust for positive r. In particular at most seven can be guaranteed to survive one deletion: at least three headings have a single original incidence each, and that sole anchor is erasable. There is no lower bound greater than zero for the number of robust headings, using these margins alone.

The source-free replay enumerates the possible distributions of 17 positive counts over ten headings. For a heading with e starts, every packing number from ceil(e/3) to e is possible in abstraction: use that many separated groups of at most three consecutive starts, each group sharing one point. A single point can hit at most three distinct starts, so nothing smaller than ceil(e/3) is possible. The replay combines these realizable within-heading packings and shows every integer from zero through the stated upper bound is attained. The simultaneous robustness curve N(r) must be nonincreasing and sum to at most seven over positive r, because its sum is the sum of each heading’s packing count minus ten. Conversely every such nonnegative integer curve is feasible in abstraction: take the ten packing counts given by its drop sizes, place the prescribed disjoint spans, and add each remaining incidence as one overlapping neighbor in a distinct span group. At most seven additions are needed and at least ten groups exist. These abstract interval layouts are not claimed to realize all original text or archived details. The minimum of three vulnerable headings means a potentially different critical character in each, not a single common erasure event.

## C1204: minimal next statistic

An already authorized, independently frozen positional check would need only the histogram of the maximum number of disjoint spans per heading, separately counting headings with no original exclusive hit. That suffices for every worst-case deletion budget under this rule; it is not a requirement to publish any target word or actual span. The current archive has no such histogram. This is not a claim about a spelling substitution, correlated transcription accuracy, the probability of a real erasure, a held-out edition, or a manuscript glyph.

`node replay.cjs | diff - expected.jsonl`
