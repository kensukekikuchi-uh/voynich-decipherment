# C643–C646: reading-unit coverage is concentrated near the published examples

This compares the archived C266 herbal-opening inventory with C268's fixed exclusion of faces associated with the published examples. The earlier reports use the same pinned versions, opening-word rule, and partial inventory of written units. Complete segmentation is a shape or coverage condition for that inventory; it is not a transcription proof, pronunciation, correct plant name, or translation. The excluded pages were associated with the author's examples and were not randomly assigned. Some examples were at other locations on their pages, not the eligible opening word. No new text, images or glyph assignments are accessed.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c266-partial-inventory/expected.jsonl ../c266-partial-inventory/replay.cjs ../c268-outside-examples/expected.jsonl ../c268-outside-examples/replay.cjs | diff - expected.jsonl
```

## C643: separate the eight example-associated faces from the remaining counts

All eight excluded herbal faces are eligible in each of the three versions: subtraction reduces the admitted denominator by the full eight, without reducing either the ineligible or missing count. In each edition the eight give exactly three incomplete segmentations, four with one complete division and one with more than one. Thus five of eight, in every edition, admit some complete opening segmentation.

The corresponding positive counts outside these faces are 5/91, 10/120 and 9/118 (ZL, IT, RF). This estimates the exposure difference on the archived chosen pages, not performance of proposed readings on independently authenticated plant labels. Eligibility outside the eight differs between versions.

## C644: separate three editions from three physical witnesses

Within the excluded eight, the marginals of five positives each allow from zero to five positions positive in all three editions, and from four to seven positions positive in at least two. For instance, absent triple overlap, using two positions with the first and second positive, two with first and third, three with second and third, and one with only the first gives five positives per edition. The opposite extreme puts all five on the same positions. The single-division counts similarly allow zero to four positions with one division in each version. To see these extrema are not incompatible with the archived overall positive marginals, four single-division memberships per edition can be placed within its five positive memberships in such configurations. Even these two same-version marginals constrain their joint bounds: when t positions are positive in all three and u have one division in all three, max(0,t−3) ≤ u ≤ min(4,t). Only three individual multiple-division placements are available to break the all-single condition. No actual spelling consensus on the eight is given.

The old outside agreement table compares 90 eligible faces across all three editions, four of which are jointly positive. Adding eight faces eligible in all versions therefore gives a denominator of 98, with **4–9** jointly positive positions as an anonymous marginal bound. Importantly, counting three transcriptions of one position is not counting three manuscripts.

## C645: the positive enrichment cannot disappear merely by mixing the odd and even quire codes

For each edition, allocate the eight excluded admitted positions between the groups with odd and even quire code in all integer ways compatible with the C266 parity-specific eligible, single and multiple division counts and the excluded histogram of (3,4,1). For each allocation, calculate the excluded minus outside positive fraction **within each category in which any exclusions occur**, and keep the larger difference. Minimize that larger difference across the anonymous allocations. This gives an edition-by-edition lower bound on the gap in **at least one** category:

| Edition | Lower bound on the larger within-parity gap |
| --- | ---: |
| ZL | 100/168, about 59.52 percentage points |
| IT | 128/228, about 56.14 percentage points |
| RF | 129/225, about 57.33 percentage points |

The margins permit these endpoints, for example with three excluded positions assigned to odd quire codes, two with one division and none with multiple divisions, in each edition. This is a conditional bound using only the reported counts, not a recovered quire allocation, a causal estimate of why the pages differ, or a uniform claim about both groups. In all three editions the even-quire group is present and must itself show a positive gap; the odd group also necessarily shows enrichment in ZL and RF. The always-positive even-group differences are at least 16.67, 16.11 and 15.91 percentage points, respectively (rounded values). The archived strata are quire-code parity (A=1), not Currier language groupings. These comparisons stratify only by that grouping and do not make the remaining faces a fully independent blind holdout.

## C646: what remains unresolved

The four jointly positive outside positions are not four independently verified readings. The old archived folio diagnostic groups those four into three folio numbers; removing an opposite-face reuse leaves positions on only two other folio numbers. There is no independent label meaning or verified plaintext for any of these positions. All conclusions remain about incidence of the registered written-unit inventory.
