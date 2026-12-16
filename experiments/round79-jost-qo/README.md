# R79: Bavarian *qo* split prototype, not a translation
**The visible eight-letter split is incompatible with the transcriptions as a general forced rule. The published one-phrase example does not recur, and no German meaning has been recovered.** JoJo_Jost supplied a deliberately incomplete demonstration, not a manuscript decipherment. What fails here is a literal required split, and a narrow pre-specified length bridge, not the general Bavarian possibility.

## Keep the published example in scope
The primary data are [JoJo_Jost, post 58, 9 February 2026](https://voynich.ninja/showthread.php?mode=threaded&pid=79173&tid=5312). The raw public HTML and exact normalized post hashes are in SOURCES.tsv; the body is identified explicitly by pid, not inferred from a summary. It assigns several possible connecting functions to qo (not exclusively an article), considers a length threshold from eight letters after adding qo, and puts a division after the first vowel of the original word. It mentions a possible, unimplemented separate marker. It does not fully specify length units, dialect disambiguation, the rest of the alphabet, and output recovery. In the later explanation the second root is itself a provisional fit. Mixing later proposals or filling undecided symbols would be a different test.

| Local calibration | Source written letters + qo | Joined output, hypothetical raw width | Joined output, basic EVA units | Evidence |
|---|---:|---:|---:|---|
| Mensch | 6 + 2 = 8 | qochchshy, 9 | 6 | Author explicitly splits qoch / chshy |
| krank | 5 + 2 = 7 | qotrachk, 8 | 7 | Author asks if it too should split; some inner letters in the final display are in Verdana, not in EVA type |

The prototype's own demonstration is therefore at least consistent with a *source-letter* trigger at Mensch; it cannot make the raw and glyph readings equivalent. Normalizing the font boundaries in the second form into a confidently spaced manuscript glyph string would be a source error. In the author's expression *krank wert*, the contextual parse has *krank* as a predicative adjective and *wert* as the finite verb; lack of an article does not make *krank* the verb. The explicitly allowed inverse n/m, relocated e, n/m, s/z/sch/ts/ch yields 20 formal strings before lexical constraints, including both illustrative alternatives, not 20 authenticated historical word forms. Nothing here endorses the worked passage as a source edition or its medical content.

## Repeat the prediction without choosing a boundary from the results
Strict P0 lines only; exact lowercase groups; hard graphic interruptions and line breaks remain hard boundaries. For the literal mechanical comparison a nonempty group beginning qo counts as a candidate, not a proven grammatical function. Cold absolute vs threshold-crossing counts, raw/digraph/prefix length variants, o-prefix and matched exact-tail baselines are outside any language claim. IT and VT are related Takahashi lineages; editions are not multiple copies of the manuscript.

| Strict edition | accepted P0 groups / qo groups | unbroken ≥8 raw letters (crossing-only) | unbroken ≥8 greedy EVA units | ≥8 with one unit for qo |
|---|---:|---:|---:|---:|
| ZL3b-n | 28,491 / 4,703 | 459 (420) | 224 | 68 |
| IT2a-n | 33,383 / 5,030 | 473 (436) | 231 | 66 |
| VT0e-n | 33,450 / 5,035 | 473 (436) | 231 | 66 |

The eight fixed faces alone have 21 of 149 (ZL) or 23 of 158 (IT/VT) at ≥8 raw, and even the one-unit prefix versions contain 2 or 4. Sensitivity: making each weak comma a boundary contributes 4,914 qo groups and 468 raw exceptions in ZL; corpus and held counts remain separate in results/. The o-tail foil has 364 distinct exact tails shared with qo in ZL, but this is a pattern of written forms, not a morphological categorization. A separate strict parser reproduced each core raw count.

The locked closed submodel generates possible **source lengths**, not phrases. It allows all decompositions using only printed nonempty correspondences, ignores placement restrictions (over-permissive), and discards rather than fills unknowns. In three editions 2,290/2,421/2,424 of the apparent qo groups enter. With two added written units, 70/72/72 meet the lower-bound cap, and exactly 60 in each are forced to **cross** specifically because their permitted former length lies entirely in 6–7. These are not 180 different appearances: the shared folio+line+form key permits at least 55 occurrences, including four held sites. If qo stands for a different-length source phrase, adds an invisible separator, or the provisional program introduces other mappings, those may escape the conditional result. Details of the one-unit branch and undecided symbols remain reported, not changed to force success.

## Physical check, provenance, and absence of semantic transfer
The first two consensus sites were f87r.13 and f105v.32. Preserve the independent uncertainty: a blind read at f87r.13 saw fewer certain low curves than the four encoded by the three editions; at f105v.32 a weak internal gap at d/e was proposed. These two cannot be used as visually certain counterexamples to every underlying boundary interpretation. In a separately locked post-result check, **all** remaining held consensus sites were f113v.19 and f113v.48. An independent shape-only inspection agrees with each exact lower-curve count and with no strong extra gap. Both are in the *same* Yale photograph, not new blind proofs of a German phrase.

- **[f113v.19](https://collections.library.yale.edu/iiif/2/1006271/full/full/0/default.jpg)**: visible group qokeeody. Under the closed count k | ee | o | d | y is 6–7 source letters; plus literal qo gives 8–9. There is a somewhat wider internal o–d gap, still narrower than external gaps; no confident dividing mark. This case does not require the single retained e assumption.
- **f113v.48** on that same face: qokeeedy with three low e-like arcs and continuous group. Counts 6–7 in the scope fixed here; it uses the retained-e rule. Physical observations and all reservations in VISUAL.tsv. These cannot distinguish artificial marker insertion, optional splitting or plain non-German spelling.

Exact qoch / chshy, joined qochchshy, and the explicitly auxiliary o-article analogue ochchshy occurred **zero times**, even if weak boundaries split. Across strict P0 there were 22,319 / 28,690 / 29,566 two-group positions. With no exact qoch left token, the conditional order baseline also expects 0; zero does not disprove a noun never claimed to be present. The marginal form chshy appears once in ZL (f29v.5, bounded by illustration interruptions) or twice in IT/VT (also f77v.9). The VT at f29v.5 replaces graphic boundaries with dots, but no version supplies the requisite left token. Not a comparison against a location with an independently predicted translated meaning.

The German noun construction is independently real: [BLB Ka1 191v](https://digital.blb-karlsruhe.de/blbhs/content/pageview/2486316), lower third of left column, shows the article plus the noun menſch as the subject under the finite verb, aligned to [BBAW diplomatic edition, PDF3](https://dtm.bbaw.de/ovp-dateien/ovp_xxii_tr.pdf#page=3). The direct actual source is 1383 Rottweil, not a Bavarian localization of the Voynich or proof of o as its article. [Cgm 604 is catalogued](https://www.otto-von-passau.de/msdesc-detail.html?id=O0130608) as middle-Bavarian but an authenticated public photo of the specified corresponding locus was not obtained. The exact historical source text for the demonstration sentence was not independently located; the author's other comments mention using an Ortolf tradition, not the exact witness for this line. **Separately established German forms: yes; recovered parallel meanings in MS 408: 0.**

## Reproduce
No input images, entire author posts, or modified source files are bundled. Three pinned public editions are defined in SOURCES.tsv and checked in the code. PLAN.md was locked before opening this round's Voynich outputs. VISUAL-ADDENDUM.md is explicitly after computation and after the first two photos, before opening the remaining two crops; no original counts or blind votes were replaced.
```sh
python -B recount.py EDITIONS new-results
diff -ru results new-results
python -B independent.py EDITIONS new-results
sha256sum -c SHA256SUMS
sha256sum -c PLAN.sha
sha256sum -c VISUAL-ADDENDUM.sha
```
