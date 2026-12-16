# C81-B: offline replication of positional ceilings

**Finding.** Both implementations agree on all eight count rows. Atlas address ceilings: W 1,017 pairs / 13 Q; T 111 groups / 9 Q. At the size tier, T has 87 groups but only 6 Q, below its floor. At the interior tier both miss their floors. These are positional ceilings, not physical admission. This note is not a CLI.

## Verify two existing inputs

Hash original bytes, not normalized text. Stop on mismatch.

| Public source | Required bytes and SHA-256 |
|---|---|
| [ZL3b-n transcription, pinned revision](https://raw.githubusercontent.com/tobrien6/voynich-manuscript-research/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw/ZL3b-n.txt) | 411,671; `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| [Ryan Allen's Voynich Glyph Map archive](https://ryanallen.com/voynich/glyph-map/glyph-map.zip) | 87,500,918; `d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e` |

Read only the unique `glyph-map/words.tsv` member as UTF-8 TSV (optional BOM). Its raw SHA-256 is `453a8dbde48c09d4df5f1a3d3a78a323c4957d709dbf56a315402f831f615024` (29,236 IDs; no duplicates). Use `word_id`, `page`, `reading`, `image`, `ink_x0`, `ink_y0`, `ink_x1`, `ink_y1`. Do not filter by trust labels.

## Reconstruct W and T

1. Read P0 loci (one selector character before P0) in source order, with uppercase Q and integer B from the folio header. Reject duplicate loci. Odd B is T; even B is Y. Split at `<->` and `<~>`, remove other tags without inserting separators, and split sections on periods or whitespace. Number all nonempty groups across the locus from 1, forming IDs `face.locus.wN`. Pure words contain only lowercase ASCII letters. Impure groups break runs; legacy runs can continue across figure cuts.
2. Greedily take `ckh, cth, cph, cfh, ch, sh` before single letters. Insert `@0` between words in each run. Rank up to 96 odd-B tokens by descending frequency, ties by first appearance, starting at rank 0. U consists of Y runs of at least 16 tokens (including boundaries), all tokens ranked, and no identical encoded T run. Keep original zero-based Y indices before filtering.
3. For W, take U runs of at least four words. Keep both ends and reverse the interior. Reject unchanged sequences and reversals found in T. Compute m as the positive original-minus-reversed four-gram multiplicity, padding each sequence with three identical begin symbols and a different end symbol, both outside the ranks. The opposite subtraction gives the same total. Legacy W rows, in Y order: [index, Q, m, boundary rank, original ranks, reversed ranks].
4. Verify the legacy W totals and digest in counts.json before using boxes. The legacy C75 hash covers [opaque pin, U count, U-row digest, maximum U word count, [odd count, even count]]. Each parity count tallies U runs with at least two zero-based interior word indices of that parity. U rows are [index, Q, per-word rank arrays without boundaries], in Y order. Use the fixed opaque pin `83ab568dcd68de38e59395eaedaf6aaaead215d6abb7d06630eeaa5a62ec5722`; no upstream replay is needed.

## Apply four nested ceilings

| Tier | Eligibility |
|---|---|
| Transcription | W: reject runs crossing a marked figure cut. Label word instances by zero-based run position even if spellings match. Cancel identical directed adjacencies between the original and reversal; keep the two changed edge lists. T: group same-section adjacent pure words by face and exact ordered whole-word pair. Require two distinct loci, counting the group once. |
| Atlas address | Require a unique ID, matching page and full reading, nonempty image, nonnegative integer bounds and nonreversed axes. W: all endpoint words from both edge lists share an image, with left x strictly increasing on original edges only. T: both occurrences share an image and each pair is left-to-right by left x. Their mean box-center y values differ by at least 45 native pixels (absolute difference between the two sums of four y bounds ≥180). |
| Size | For every required word of transcription-character length L: L ≥3, width 15L–45L, height 22–175 pixels, inclusive. |
| Interior | Exclude the first and last group of each figure-delimited section, counting impure groups when finding section endpoints. |

At each T tier, take the first admissible pair of distinct-locus occurrences in lexicographic order of their source encounter indices. Count pairs/groups, faces, (Q,B) paper proxies and Q quire proxies separately. The floors are W ≥100 pairs and ≥12 Q, T ≥30 groups and ≥8 Q. The metadata do not establish physical paper identity.

## Match each implementation's signatures

Hash the ordered row array as compact JSON with ASCII escapes (sort object keys, preserve arrays), followed by one LF. Keep W in Y order. Sort required endpoints by run position and edge lists lexicographically without reversing or sorting the contents of an edge.

| Rows | Structure profile | Text profile |
|---|---|---|
| W | [index, Q, B, face, qualified locus, original changed edges, reversed changed edges]. At address and narrower tiers append a single list of [word ID, image] pairs. | [index, face, Q, B, list of required word IDs, original changed edges, reversed changed edges] at every tier. |
| T | [Q, B, face, first ID pair, second ID pair]; append the image except at transcription tier. Sort rows by face and the two word spellings. | [null, face, Q, B, flat list of four word IDs]. Keep first-encounter order of each face/word-pair key. |

Structure uses Latin-1 string whitespace and all headers, recognizes numeric r/v faces and fRos, and permits dotted locus suffixes. Text uses byte whitespace, previously encountered headers, numeric r/v faces and dot-free locus suffixes. Structure allows a non-word delimiter after metadata; Text requires whitespace, a closing angle bracket or line end. Structure strips literal spaces from readings and requires positive box extents. Text strips all six ASCII whitespace characters, rejects blank image names and allows zero extents at address tier. See counts.json for profile-specific digests. Different hashes do not prove different positions; no actual candidate rows were compared.

## Historical stop and limits

Structure's first attempt stopped before Atlas member validation under a 64,000,000-byte cap. The original response was not retained, so its exact cause is unknown. The authorized resumption raised the cap to 87,500,919 bytes without changing input pins or positional rules; the legacy replay was checked again before Atlas. This note used no new acquisition or experiment.

Both implementations used the same inputs. Neither checked photographs, physical lines, unmarked cuts, true ink gaps or image-based controls. Physical admission, the contour hypothesis, any scoring relationship and a manuscript reading remain unverified.
