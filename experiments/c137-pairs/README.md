# C137-E | Cross-item spelling at the minimum cost of moving transcription boundaries

**Not even one of the eight eligible cross-item character pairs can be assigned the same spelling in isolation at minimum boundary cost.** This holds in all three transcriptions (ZL, IT, RF) and both break conventions. It is a constraint on a stringent one-segment, same-spelling model, not a test of the author's entire hypothesis or a reading.

## Scope
Sources: Jorge Stolfi's [#834, 8 September 2026](https://voynich.ninja/thread-4746-page-84.html) and [#1033, 6 October 2026](https://voynich.ninja/thread-4746-page-104.html). The 72 and 44 Han characters follow C131-X. Markers, locus spans and break conventions follow [C134-B](../c134-boundaries/README.md). The two strings here are the frozen **transcriptions** of the two selected spans, not the two posted Latin-letter strings. Each retained Han character maps to one nonempty consecutive substring of arbitrary length. All other non-marker characters are free at each occurrence. Different characters may share a spelling, and # is matched literally, not filled in. The only equality imposed on any individual test is one pair of characters, one per item. Eight non-marker characters occur exactly once in each item. Columns and rows of the synthetic controls are ordered by their occurrences in the first item.

## Results
E is the size of the symmetric difference between old and new sets of internal boundaries. U is the number of exact word intervals retained. The baseline minimizes E, breaking ties by maximizing U. The following are joint baselines for both items and lower bounds, not statements that eight assignments are simultaneously attainable.

|Case|E baseline|U at baseline|True pairs with no extra edits / 8|Any pairs with no extra edits / 64|Disjoint lower bound on extra E for all eight|Permutations with bound ≤ actual / 40320|
|---|---:|---:|---:|---:|---:|---:|
|ZL C|19|93|0|2|8|30296|
|IT C|14|96|0|2|10|37440|
|RF C|18|94|0|2|8|30320|
|ZL D|16|92|0|7|8|36600|
|IT D|14|96|0|2|10|37440|
|RF D|18|93|0|2|8|30296|

The primary C model splits at both dot and comma (and line breaks); D merges at comma only. Every individual trial among the 64 had at least one possible shared substring if sufficient edits were allowed. Reassigning the eight pairings shows that lack of zero-cost pairs is common, not a rare mismatch. The lower-bound comparison is descriptive; no randomization model or independence across versions is asserted.

## Method
For each selected position and potential spelling, find the cheapest occurrence with an admissible number of pieces on each side, breaking ties on intact words. Its free prefixes and suffixes can use the exact single-gap optimum from C134. Charge cuts strictly inside the selected token as deletions, and missing new cuts at its ends once each inside the parent gap. It counts as intact only if the whole interval is an original word. Intersect the two spelling sets and minimize the sum of the two costs. Let d be extra E and l lost U. For each permutation of the eight pairings, take the maximum sum of d over subsets using each marker-delimited gap in each item at most once. These subsets cannot double-charge a gap, so the sum is a necessary lower bound for joint feasibility. No raw spelling dictionary, word positions or assignment vectors are included.

Run `python3 -I -B joint_pairs.py --toys` or `--aggregates` from this directory. Full replay needs the existing sibling experiment directories referenced by C134, Python 3.10+, and authorized local inputs: `python3 -I -B joint_pairs.py IVTFF_DIR ROOSTER_HAN_FILE BEE_HAN_FILE`. The directory takes the three fixed files specified by C134. The two UTF-8 files are just the Han lines specified in [C131-X](../c131-cross-item/README.md), with optional final newline. Code reads local inputs only. Live source handling used the same anonymized 15-gap integer identity vector, not a stored transcription or original Han text. Both non-author and primary programs agreed on the full two-line file; independent small exhaustive methods tested the optimizer. The packaged helper for file loading has not been tested on a separate filesystem input set.

JSONL line 1: six keys, each [rooster, bee], rows [letters, # count, old words, E, U, selected-mark digest, eligible positions digest]. Line 2: [matrix digest, permutation digest, actual row, count d=0, count d=l=0, impossible count, histogram of d=0 pair counts, analogous d=l=0 histogram, finite permutation count, bound at most actual count, largest finite d]. Matrix entries [d,l], impossible [−1,−1]. Permutation rows [d=0 count, d=l=0 count, impossible count, bound or −1]. SHA-256 uses compact ASCII JSON, sorted keys and a terminal LF.
