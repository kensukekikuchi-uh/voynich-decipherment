# C937–C941: a shared rank boundary is not a shared distance on the page

The sole input is the existing catalogue description already reviewed in `experiments/c272-explicit-herb-labels/README.md`, SHA-256 `f65c2e5b1ee3370c3b6b96d4bd7dac415a6f20d91fe7b97ab7bd1fde497aa933`. It describes two distinct f95r panels, each with two paragraphs entirely above its own plant drawing, with 11 and 9 total lines, respectively. The old test concerned an opening word and editorially marked plant labels. Here the two line counts are fixed and the paragraph split is **not** observed. No original image, typography measurement, content, or plant identification is used.

## C937: exact normalized rank alignment is impossible with equal line slots

Model each panel as uniform adjacent line slots, and the paragraph split as one of its internal cuts. The two normalized cuts are k/11 and j/9 for k=1,...,10 and j=1,...,8. Of the 80 pairs, none agrees: a shared internal value would require 11 to divide k because 11 and 9 are coprime. Replacing j by 9-j covers reflected rank order; it also gives zero agreements. In ordinary order the smallest difference is 1/99, at (k,j)=(5,4) or (6,5). These results exclude only exact normalized rank alignment of equal line slots.

## C938: how little coordinate variation can defeat that negative

If the normalized physical cuts can independently depart from the uniform ranks by separate tolerances e1 and e2, the model rules out exact physical equality for every possible pair exactly when e1+e2 < 1/99. At e1+e2 = 1/99, the model allows at least one of the closest pairs to meet. No such tolerances were measured, and the catalogue does not tell us which cut pair is present. Allowing variable blank spaces, extra gaps between paragraphs, or nonuniform page geometry would be a different model.

## C939: express the sensitivity as a within-panel row-height ratio

In a simple slot-height model, each panel has positive row heights bounded by a within-panel maximum/minimum ratio rho >= 1, and the full height is just the sum of its row heights. A cut after k of n slots has ratio of leading to trailing height between k/((n-k)rho) and krho/(n-k). Both endpoints are attainable by making all the leading slots one height and all the trailing slots the other; intermediate ratios are available continuously. Normalizing total height preserves the equality question since leading/trailing odds and normalized height have a one-to-one relationship.

For any pair compare the two nominal odds, and divide the larger by the smaller. Both panels may vary: equality of normalized physical height is possible for that pair if and only if the nominal odds ratio is at most rho squared. The smallest such odds ratio among the 80 pairs is 25/24, at (5,4) or (6,5). To see the lower bound, write the integer cross-products as S=k(9-j) and T=j(11-k); the ratio is 1+|S-T|/min(S,T). The difference is at least 1, and for fixed k the smaller cross-product is maximized, even over real j, at their intersection j=9k/11. The common value there is 9k(11-k)/11 <= 99/4 < 25, so min(S,T) <= 24 for integer j. Thus **rho = sqrt(25/24), about 1.02062**, already suffices for some unknown pair. If one panel stays internally uniform, allowing the other a ratio of 25/24 suffices. Equal normalized physical height therefore is not ruled out merely by line-count arithmetic. These are geometric model allowances, not measurements of the writing.

## C940–C941: distinguish sensitivity to a count from an actual check

As a calculation only, amend one of the given line counts by plus or minus one and leave the other fixed. Of those four alternatives, only changing 11 to 12 would permit equal internal uniform ranks, at (4/12,3/9) or (8/12,6/9). No archival correction of the actual line counts is proposed.

An independent physical check would need shared, predeclared rules for the vertical text frame and for the paragraph boundary, recorded separately on each panel without seeing a proposed reading. It would compare normalized boundary intervals, leaving unclear boundaries unscored. With an agreed tolerance, only interval pairs separated by more than that tolerance rule out alignment in this specific sense. Overlap permits the hypothesis but does not establish scribal reuse, semantic linkage, or shared content. There is no such physical check in these archives.

## Replay

`node replay.cjs | diff - expected.jsonl`

The replay enumerates anonymous splits and uses exact integer fractions to choose the minimum. It uses no files or underlying language, and no manuscript reading is implied.
