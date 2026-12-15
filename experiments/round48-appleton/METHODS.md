# 48 · Appleton: separating a printed anchor, a positional tendency and a loss threshold

**The worked example fails at its stated source.** None of the five printed words is on the indicated fourth line of f2r in the editions below. This is not a disagreement over how a word should be translated. A different reference, B.1 f7v.2, really does locate its specified word, twice. Its proposed function remains unverified.

## Source and scope

[Robin W. Appleton, December 2025, Gilding the Truth, Appendix B and D.2](https://www.academia.edu/145362795/Gilding_the_Truth_Voynichese_is_not_Language_A_Hermetic_Alchemical_Translation_and_Structural_Decryption_of_the_Voynich_Manuscript_Quire_1), public HTML text layer. References are 1-based Python splitlines of the plain notranslate div, including empty lines. The text SHA is given in PLAN.md and checked by common.py. No material from the distinct Academia 145362840 is merged. B.2.1 (1283) describes corpus-wide training: later leaves here are **outside the quoted examples, not author-unseen**. B.1, the B.2 illustration, B.3's canonical order and the worked B.4 example need not mean the same thing. We tested separately stated constraints and do not require B.4 to be a full B.3 cycle.

Four transcriptions plus the interlinear compilation are listed with SHA-256 in SOURCES.json; [editorial background](https://www.voynich.nu/transcr.html). IT/VT share Takahashi lineage; RF is not independent of ZL; parallel records in LSI are separate witnesses, not successive text. Group counts on splitting uncertain commas: ZL 39,026, IT 37,919, VT 37,886, RF 38,525, LSI 122,172 including parallel records. The public extract does not identify and supply the particular file behind the stated approximate 170,000 tokens. The Eva- 1.5 LSI header is format metadata, not evidence of identity. No reconstruction of a hidden edition from similar sizes. Here both <-> and <~> introduce a hard break when tokenizing. LSI !/% are treated as alignment or missing-data marks, not voted observations. Uniform comma joining is reported separately.

## What can and cannot be found

* B.1 (1144–1232): nine labels, 17 label/reference pairs on 16 distinct faces. The [Yale manifest](https://collections.library.yale.edu/manifests/2002046) has canvases 24 and 25 labelled 11v (1006097) and 13r (1006098), no 12r; that one pair is untestable. Of the other 16, if the numbers indicate lines, only one matches in each edition and both uniform comma conventions. Allowing every comma local choice does not raise the count. Reading the numbers as exact counts instead gives zero. Ignoring the numbers, 5/16 pairs have a word anywhere on the cited face in ZL or RF, 6/16 in IT, VT or LSI. These are sensitivity readings of the references, not proof that B.1's numbers must denote lines.
* B.4 (1389–1391, corroborated by the five steps 1403–1435): **f2r.4** explicitly specifies the line and the sequence `qokeedy shol daiin chedy chol`. See [Yale 1006078](https://collections.library.yale.edu/iiif/2/1006078/350,388,1830,692/full/0/default.jpg) and PEER.md. Split ZL `{c'o}aiidy | chtod.dy | cphy.dals | chokaiin.d`; RF `soaiidy | chtoddy | cphy.dals | chotaiin.d`; IT starts `chaindy` and VT omits the picture breaks. Vertical bars denote artwork. All versions, including each of the three LSI records for this line, lack an explicit q, share none of the five exact words, and end with d. LSI witness F has first group shaiidy as independently proposed from the image. Joining commas or erasing spaces does not produce the claimed sequence.
* Even granting arbitrary intervening words **anywhere on f2r**, permitting any local commas and one arbitrary word per non-simple group, the best prefix length of the five is 4 in ZL and 0 in IT/VT/RF. On the whole manuscript, preserving face and file order but permitting panel, picture or line crossings, the contiguous sequence is absent in the four non-LSI releases, even removing all gaps in the raw groups. No single LSI record realizes it, even as a subsequence. Arbitrary gaps but exact tokens on one face elsewhere give 6 qualifying faces in ZL/RF and 7 in IT/VT; any order gives 20 each. Do not move the example there. The wildcard sensitivity is deliberately weak: 132/203 ZL faces can then fit the order.
* B.3 (1313–1363) identifies these typical labels in order: (1) daiin or dain, (2) chedy, (3) shol or cfhol, (4) olchedy, (5) qokeedy, (6) qokain, (7) chol. Presence of all seven anywhere on the same face, regardless of order, occurs in 4/203 ZL, 5/201 IT and VT each, 3/203 RF (comma joined: 6,5,5,4). In the indicated order, even allowing arbitrary gaps and local comma choices, **zero** in all four. This result is weak on its own: on the four ZL split faces with all seven labels there are only 84, 296, 147 and 151 attainable orders out of 5,040 per face (f106r, f76r, f82v, f84r respectively). If every uncertain group could stand for any one of the phases, 98 ZL faces admit the sequence. B.2.1's 87% is **not** tested here: the eligible-cycle denominator, full synonym assignments, local peak threshold, image overrides and omissions cannot be reconstructed from these examples (1291, 1365–1383).

phases.json includes witnesses, all denominators, controls replacing the specified row and reversing the sequence, a planted seven-phase carrier and 320 exhaustive-variant toy comparisons.

## The promising positional observation has a simpler alternative

B.3 calls the first phase an opening formula, not necessarily the first word of every line. We operationalized line and paragraph starts as separate tests. The closing phase is explicitly associated with both ends. Numbered faces from f17 onward, ZL split, completely lower-case P0 rows of length ≥2: 2,671 of 3,520 rows, 23,450 words. Condition on the multiset of each line, independently shuffling within it. The hit probability at one edge of row i is m_i/n_i. Multiply the integer polynomials (n_i−m_i)+m_i x, divide by the product of n_i; no normal approximation. Paragraph tests restrict to lines explicitly marked initial or final. Directional cutoff .05/4, applied to enrichment only; the four tests are not independent.

| slot | hits / occurrences on eligible rows | expected | upper tail |
|---|---:|---:|---:|
| daiin or dain, line start | 126/608 | 77.991 | 9.39×10⁻⁹ |
| same, paragraph start | 2/49 | 5.393 | .978 |
| chol, line end | 4/230 | 29.118 | >.99999 |
| same, paragraph end | 2/37 | 5.878 | .989 |

For the 4 endings, see f17v.11, f47v.6, f112v.33, f112v.41. The reverse lower tail 7.14×10⁻¹⁰ is descriptive only. IT split has the same direction for both line tests (163/842 expected 106.49 and 5/295 expected 37.46). See positions.json for paragraph markers, counts, witnesses, exact distributions and other editions. The controls include 108 comparisons to brute force.

**Supplemental after that result**, see DIAGNOSTIC.md and LOCK2. If only words starting in d exchange places with other d words on the same line, the 126 openings instead compare with 135.2 expected (81 lines whose outcome can vary; upper tail .987). Also matching EVA length gives 128.75 (17 variable lines, .946). The evidence does not isolate this particular pair of words as a distinctive formula. For chol, matching final l gives 13.225 expected (27 variable), also matching length gives 5.583 (just 3 variable). Sparse conditional alternatives limit inference. No assignment of function or reading direction follows.

## Appendix D.2 as a conditional bound only

The public HTML layer (1584–1626) omits the displayed equation. We use the literal same-pair plug-in interpretation of loss as adjacent word MI minus adjacent class MI, in bits. This is our diagnostic, not a reproduction of a known estimator. For N>0 pairs with joint counts n_ij and marginals r_i and c_j, omit zero terms and put

    R = N^N × ∏ n_ij^n_ij / (∏ r_i^r_i × ∏ c_j^c_j).
    I = log₂(R)/N.  Class MI ≤ min(H(left classes),H(right classes)) ≤ log₂ K.

Consequently R⁴ > 2ᴺ K^(4N) suffices to force loss above 0.25 bit for **any** coding of these same observations with at most K outputs on each side. We compare integers exactly, including the threshold-adjacent K values; the smallest K not excluded is not a feasible code certificate. No estimate of a population quantity, unseen labels or different pair selection.

* Same leaves but all consecutive simple word pairs within a P0 row, never across a picture or uncertainty. A clean pair on a partly uncertain row is eligible, unlike the complete-row test. N=25,781, distinct 21,531, singleton pairs 19,558. MI=5.449173480114039, forcing K≥37 at this cutoff. Thus even K=10 cannot meet it. The seven phases plus a catchall give 0.007474 bit; this catchall is not an actual interpretation.
* Restricting BOTH endpoints to the nine named words leaves only 223 pairs. Recomputing word MI on those same 223 gives .662109 and phase MI .636980, a loss of just .025129 bit. Changing the denominator alone changes this outcome. The nine separate labels are a bijective relabelling on that subset.
* The sparse-table problem is severe: **every** one of 199 within-row shuffles and every one of 199 global word shuffles yields even higher raw MI (medians 5.6211 and 5.6123; implied bounds 41–43). The shuffle diagnostic uses floating logs; observed bounds use the integer test. A threshold crossed even on disordered data does not diagnose language or successful decipherment. information.json contains count spectra, all shuffle outcomes, same-pair losses and toys. Independent within-phase variant choices retain all MI in the seven labels; a perfectly echoed variant loses information. Invertible renaming changes neither.

## Reproduction

Python 3.12.16, lxml 6.1.1, Pillow 13.0.0. In a writable copy of this directory, use the original public bytes (SOURCES.json plus the f7v supplemental photograph, DIAGNOSTIC.md). Do not execute downloaded code. Set VM_ROOT to the input root with ZL3b-n.txt, calendar/{IT2a-n.txt,RF1b-er.txt,yale-manifest.json} and structure/VT0e-n.txt. Set VM_ASC to a directory containing the public article as 48app.htm, VM_LSI to the LSI text file and VOY_MARG_DATA to the image root with 1006078.jpg and m19imgs/f7v.jpg. Dynamic HTML may change bytes. A changed digest calls for a separate version, not bypassing the source lock.

    sha256sum -c LOCK LOCK2
    for f in phases positions information matched; do python3 -B "$f.py" || exit 1; done
    sha256sum -c SHA256SUMS

Only local JSON outputs are written. PEER.md records what the other readers and arithmetic check could establish. No laboratory, medical or semantic instruction is inferred.
