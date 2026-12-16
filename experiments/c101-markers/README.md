# C101 | A public text matching three of the draft's totals

**Result.** The main [Chinese Wikisource text](https://zh.wikisource.org/wiki/%E7%A5%9E%E8%BE%B2%E6%9C%AC%E8%8D%89%E7%B6%93) has 359 candidate entries, 398 occurrences of 主 and 338 of 主治 under the extraction below. This reproduces all three figures reported in [J. Stolfi's draft](https://www.ic.unicamp.br/~stolfi/EXPORT/projects/papers/voynich/2026-02-10-sps-is-sbj.pdf), §§3–4. A specific longest entry also reproduces the two lengths observed in C98, depending only on whether its three-character heading is included. This is a much closer numerical comparator than C100's J0. It does not establish that this text is the author's source or that it represents the manuscript.

## A. What can be reproduced

Wikisource revision 2490492 ([revision link](https://zh.wikisource.org/w/index.php?title=%E7%A5%9E%E8%BE%B2%E6%9C%AC%E8%8D%89%E7%B6%93&oldid=2490492)), as retrieved anonymously from the canonical page, returned 140,636 bytes with SHA-256 805fde74c3ab298bda2bd9d5ffa11f36a14b8110be103fb7991e7dee698d20d5. That historical link is a locator, not a promise of identical HTML. A version ID plus content and heading digests are checked to allow changes in page chrome. No Wikisource article text is distributed. Credit: Chinese Wikisource contributors (page footer CC BY-SA 4.0; [terms](https://foundation.wikimedia.org/wiki/ToU)); the ancient work, digital edition, and our analysis are separate. The page's underlying print source was not independently established.

Read the principal parser output's direct h2 sections and direct paragraphs. Keep those with a direct bold label and no text immediately before the first child except whitespace, using the exact equality checks in the script. There are 117, 120 and 122 in the three sections. Twelve other paragraphs are excluded. W1 retains the whole paragraph and W0 omits the first bold label. Extract only the designated Han ranges; do not convert scripts or remove presumed notes. Counts of adjacent characters are after punctuation removal.

| Quantity | W1 | W0 |
|---|---:|---:|
| Entries | 359 | 359 |
| Total retained characters | 13,267 | 12,459 |
| Entries with 主 | 358 | 358 |
| Entries with 主治 | 319 | 319 |
| Characters in the published example | 92 | 89 |
| 主 / 主治 in that example | 7 / 5 | 7 / 5 |

The example is uniquely longest either way. W1 matches the prose length; W0 matches Fig. 7's length and counts. The prose's six 主治 are not reproduced in either extraction. Even W1 has a mean of 36.9554 characters (36.96 to two decimals), not exactly the reported 36.97. Neither the header effect nor the three matching totals demonstrate byte identity, editorial history or a translation.

## B. Combine with the previously established paragraph capacities

Investigate a much stricter proposition than approximate correspondence: every occurrence of a given marker must leave a separate occurrence of an allowed spelling within its assigned paragraph. Permit incidental extra matches, 29 arbitrary missing entries, any order, and any complete partition of each retained face into 1–7-line paragraphs, 330 in total. No demand is placed on any of the other characters. Use the already computed C100-C maxima; no new manuscript scoring. See [C100](../c100-cohort/README.md) for precisely what can be cut, and what remains fixed.

For t = 1,2,3,9, the required number of paragraphs with t or more markers is at least max(0, number of such entries − 29). Compare to the separate maximum at each threshold. Take the largest positive deficit, never a sum. Under Z (every 主) at least 329 paragraphs need a marker; under T (every 主治) at least 290 do. The other registered thresholds have zero requirements after the 29 omissions.

| Spelling test, P0 left alternative, unconstrained page counts | ZL | IT | RF |
|---|---:|---:|---:|
| Literal daiin: maximum marked paragraphs | 258 | 248 | 257 |
| Also dair and laiin: maximum marked paragraphs | 321 | 321 | 322 |
| Same three, giving every uncertain block unlimited credit | 326 | 324 | 324 |

Thus even with three spellings, **at least 8, 8 and 7 exceptions**, respectively, are needed for Z. Even the optimistic uncertainty treatment does not eliminate the shortfall. Z has a positive lower bound in all 36 branches under both page policies. For T, by contrast, three spellings leave no count deficit. This alone cannot establish an alignment or show that a single segmentation achieves every necessary feature. Literal daiin alone still falls short by at least 32/42/33 for T in the primary line setting. These are structural tests, not a claim about Chinese vocabulary or the meaning of the manuscript. A different text, segment definition, omitted-entry count, phonetic system or translation process can change the conclusion.

## Offline check

Use Python 3.12 with lxml 6.1.1 from this directory and supply the authorized HTML in WS_HTML. C100's numerical receipt is at commit 9a52dd921c407b7ef31b6d099b6a318d2307a011, experiments/c100-cohort/expected.jsonl; only the final line is used.

```bash
set -o pipefail
sha256sum -c SHA256SUMS
python3 -I -B markers.py "$WS_HTML" ../c100-cohort/expected.jsonl | cmp - expected.jsonl
```

Outputs are compact sorted-key ASCII JSON with LF. SHA-256 commitments are checked internally. Lines 1–2 use C100 A3's input and marker-profile schema, now for the W0/W1 extraction. Line 3 keys Z/T lead to the four demands and branch results; each branch holds the N and P policies, each with four shortages and their maximum. The aggregate inputs were checked using independent implementations. The primary parser first stopped on a non-element comment before obtaining any text profile. A synthetic comment reproduced the failure; the corrected parser ignores non-elements when locating parser-output containers. Reacquisition was byte-identical. Independent results matched the corrected run, including both profile digests and the downstream arithmetic. The offline version was checked for syntax, artificial tests, exact serialized commitments and recombination, not a separate new full local extraction.
