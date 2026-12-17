# C139-J | The joint cost of eight cross-item spelling equalities

**A 12-letter cap is impossible in all three transcriptions. The smallest feasible cap is 40, versus 8 from gap lengths alone.** This is the largest width allowed per non-marker Han character anywhere in the two items; it does not say that any shared character itself needs 40 letters. The 40-letter result holds in both break conventions. These are exact properties of a fixed model, not a semantic interpretation, a historical practice, or a result about every possible way to match the two texts.

## Fixed material and model
Use the same two posted Han examples, marker layouts, transcription spans, and eight shared non-marker characters as [C137-E](../c137-pairs/README.md), from [J. Stolfi #834](https://voynich.ninja/thread-4746-page-84.html) and [#1033](https://voynich.ninja/thread-4746-page-104.html). Each of the eight characters occurs exactly once in each example. Require all eight pairs to have equal literal spellings at the same time. Other non-marker positions are occurrence-specific; arbitrary aliases are allowed. Markers remain fixed, one segment each. Use every letter exactly once in order and every Han position once, no empty spans. # only equals itself. This is a deliberately stringent diagnostic. C131-X used the posted letter strings, not this set of transcriptions.

E counts all insertions and removals of internal boundaries, U counts wholly unchanged word intervals. Minimize E, then maximize U at that cost, then minimize maximum non-marker width. Separately minimize maximum width first, then E, then maximize U. In all six cases the two optima in these three quantities coincide.

|Transcription and breaks|Unconstrained baseline E|Extra E lower bound from C137|Exact additional E|Joint E|Joint U|Least width|
|---|---:|---:|---:|---:|---:|---:|
|ZL C|19|8|34|53|69|40|
|IT C|14|10|34|48|70|40|
|RF C|18|8|30|48|71|40|
|ZL D|16|8|34|50|66|40|
|IT D|14|10|34|48|70|40|
|RF D|18|8|32|50|69|40|

These costs concern both items together. In primary C, dots, commas, and line breaks separate words. D only drops comma breaks. The least-width result is separate from any reading of the script or assumption of a true word length.

## Method
For each linked character, enumerate the complete set of paired equal-substring intervals satisfying its two local capacity constraints. Adjacent linked positions in one marker gap impose an additional free-span subproblem. For fixed endpoints this is a shortest path over the exact number of remaining non-marker segments. Charge deletions strictly inside each segment and count each missing new right boundary once. Markers charge their own internal deletions and both end cuts. The whole-word reward is given only for an exact original interval.

Filter unsupported interval pairs without removing a legal solution. Process the shared characters in an order selected for computational cost, retaining all past endpoints still needed by future adjacent pairs. These endpoints suffice because gap constraints factor over neighbors and the unlinked positions between. Dynamic programming minimizes the lexicographic triple (E, −U, largest width); smaller partial triples never become worse under addition of a common suffix and taking the maximum width. Only strictly excessive E is pruned against an incumbent. A recovered witness is checked against all eight literal equalities and both original sets of boundaries. Binary search with an exact feasibility solver finds the least width, including a check of impossibility immediately below it. The 12-cap question does not rely on search failure or a time limit.

## Replay
Use Python 3.10+ with this directory as working directory: `python3 -I -B joint_width.py --toys` tests 1200 small instances against explicit segmentation (234 feasible); `--aggregates` checks the signed numerical rows. Full replay: `python3 -I -B joint_width.py IVTFF_DIR ROOSTER_HAN_FILE BEE_HAN_FILE`, with the sibling experiment directories and authorized local inputs as for C137. No network writes or data downloads. The research runs used an in-memory identity index checked against the same source digests, not persistent original texts. The separate packaged filesystem adapter is not a fresh end-user replay.

The two JSON lines contain six-key dictionaries. Before scoring each row is [E and U at baseline, smallest cap for lengths alone, eight candidate counts, digest of candidate sets]. Each score is [best E, corresponding U, smallest width attaining both, smallest feasible width, E and U at that width, E and U under cap 12], with −1 indicating impossibility. Hashes use compact ASCII JSON with sorted keys and terminal LF. An independent implementation reproduced both lines exactly. No witness strings, mappings or individual locations are included.
