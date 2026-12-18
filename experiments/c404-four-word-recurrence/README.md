# C404, C406–C407: one-word variants of four-word passages

Among the eligible f75r passages, no pair differing in just one whole word was shared by both historical transcription records. A separate known Latin edition supplies detected variants, but the same detector often reports none when restricted to much smaller groups of windows. This is an opportunity check, not a test for whether f75r contains language or a claim about its function.

## Historical f75r (C404)

Run `node replay.cjs F75R MACER_JSON` with the [fixed historical f75r text](https://voynich.nu/q13/f075r_tr.txt) and [fixed Macer edition](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer_complete.json). The program checks the historical 385-line input and the digest of its canonical H/V records; it verifies the Macer file by exact-byte digest. It makes no network or file writes. Only canonical H/V P records with the same numbered row use this analysis. Keep four consecutive literal lowercase words wholly within one physical fragment with all four dot-bounded; do not skip an unreadable word, editorial comment, changed fragment boundary, or unknown marker to create adjacency. A separate sensitivity arm treats `!` as synchronization padding and removes it only inside otherwise eligible words.

A repeat pair is four identical words in corresponding positions. A variant pair is three identical words in corresponding positions and a different whole word at the fourth position. Compare window locations in each record version separately. Keep overlapping same-row windows, disjoint same-row windows, and distinct P numbers in separate arms. For distinct numbers, absolute numerical distance is 1–3 or at least 4; it is **not** distance on the original paper.

| Eligible four-word windows | H | V |
| --- | ---: | ---: |
| Strict | 61 | 80 |
| Bang-padding sensitivity | 96 | 115 |

The strict arm has no exact four-word or variant pair in either version. The sensitivity arm has no exact pair; V contains one variant in 1,186 eligible pairs at P number distance 1–3, where H has none in 840 pairs. The H positions with the same editorial P numbers, ordered fragments and dot-cell starts are eligible but differ at two or more word slots. This does not establish a physical alignment on the page. The observed variant is therefore not shared, rather than withheld because the other record was unreadable. No between-version concordance or far/near gradient is claimed. These are two editorial versions of one historical leaf, not independent drawings or firsthand attestations.

## What the same detector finds in one known Latin edition (C406)

Use 77 chapter bodies of the pinned edition after the fixed formatting normalization and first-token exclusion. The 13,670 contiguous four-word windows give 1,525,966 unordered nonoverlapping within-chapter pairs. There is **one exact repeat** and **36 pairs of window positions differing in one word**, in 12 chapters. These comprise 36 unordered pairs of four-word types and 34 shared-three-word templates with a fixed varying slot. A four-word position pair is counted even when the literal types coincide elsewhere. This known text is a positive detector calibration, not an independently comparable frequency sample.

## Detector opportunity for smaller consecutive groups (C407)

For each allowed K, count all positions of a group of K consecutive window starts within one chapter; within such a group the paired windows still have to be nonoverlapping. K is the number of possible **window starts**, not the number of words. The four capacities are selected solely from the number of eligible starts in the historical H/V arms, not to reproduce their layouts or normalizations.

| K | Known Latin groups | With at least one one-word variant | With at least one four-word repeat |
| --- | ---: | ---: | ---: |
| 61 | 9,186 | 183 | 22 |
| 80 | 7,871 | 310 | 41 |
| 96 | 6,855 | 403 | 57 |
| 115 | 5,743 | 498 | 76 |

Groups overlap and are not independent trials. These are complete counts conditional on one fixed edition and normalization. Neither comparison yields a p value, an inference about absence of manuscript formulae, nor a decipherment.
