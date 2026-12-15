# R45 • Which part of a proposed unit reading is actually supported?

**The three local qokeey tokens exist. Their alleged external identification as a measuring unit was not recovered.** A public calculation puts 201 of 340 occurrences on “astronomical” pages. All 201 come from a different metadata class: text pages with stars in the margin. The script counts no lines at all in the actual astronomy class. Separately, 6 of its 16 identical consecutive pairs only become identical after a transcription sign is erased. And the historical plant chapter invoked as a match does not supply the specific unit in the checked texts, although the same unit is legible in named neighboring controls. None of this proves a replacement translation.

Scope: [Workwrite-Niidome, GitHub snapshot c11c641](https://github.com/Workwrite-Niidome/voynich-manuscript-analysis/tree/c11c64137ff319d4fe30ef69970e8ec616fcd2c4), not any later edit. The [older dictionary](https://github.com/Workwrite-Niidome/voynich-manuscript-analysis/blob/c11c64137ff319d4fe30ef69970e8ec616fcd2c4/DEFINITIVE_DICTIONARY_AND_TRANSLATION.md#L430-L448) labels a specific dosage match, with qokeey assigned a drachma in its own rendering. This is **not** a direct quotation of that unit from Dioscorides. [Paper v3, lines 137–149](https://github.com/Workwrite-Niidome/voynich-manuscript-analysis/blob/c11c64137ff319d4fe30ef69970e8ec616fcd2c4/FINAL_PAPER_v3.md#L137-L149) already notes failure of specific unit ratios. It retains a weaker standard-unit hypothesis, relying in part on the section and doubling evidence. The repository README itself disclaims full decipherment. No conclusion here depends on assigning any value to a medical quantity.

## 1. Local input and author-chosen transfer passage

* [f3r](https://collections.library.yale.edu/catalog/2002046?child_oid=1006080), IVTFF .13 word 1 and .14 word 4, and [f90r1](https://collections.library.yale.edu/catalog/2002046?child_oid=1006235) .8 word 6 are qokeey in all four analyzed files with comma split or join. The entire second passage of ten groups matches at locus .8 and the eighth P0 row, which coincide. The published [cross-validation file](https://github.com/Workwrite-Niidome/voynich-manuscript-analysis/blob/c11c64137ff319d4fe30ef69970e8ec616fcd2c4/analysis/validation/cross_validation_translation.md#L710-L718) selects that line itself. It was not a hidden answer or eligible for the unmodified corpus counter below.
* The first four groups of .13 all begin qo in RF and comma-joined ZL. ZL splits the second as uncertain qot,shey and IT has qot.shey. At .14 position 2 the older printed example has qoair; RF-e has qo@152;air; RF-er, ZL and IT have qodair. This demonstrates the deletion mechanism even on a row whose last word really does match. Exact f3r line matches out of 20: RF-e using publication cleaning 18 (not .10,.11; no displaced exact row for either); keeping signs, split/join RF-e 13/14, RF-er 13/14, ZL 10/12, IT 5/5.
* See alignment.json for all positions, raw readings and formula. READINGS.md records separate visual checks of both local positions. RF-e and RF-er are related forms of a reference edition built using ZL and GC ([source, table 8 and note 27](https://www.voynich.nu/transcr.html)); this is not four independent witnesses. RF-e is extended EVA. Commas indicate possible spaces, not license to choose the favorable reading at each word.

## 2. Section mismatch

I reimplemented only the [archived filter and adjacent-pair logic](https://github.com/Workwrite-Niidome/voynich-manuscript-analysis/blob/c11c64137ff319d4fe30ef69970e8ec616fcd2c4/archive/scripts/validate_qo2.py#L12-L32) without executing its programs. The bytes of the package's RF1b-e.txt are the reference file in SOURCES.json. Counts below are calculated, not copied from the verdict string at L136. Original page pattern requires the dot immediately after digits and optional r/v, so a panel like f68r3 is dropped. The sensitivity changes only that pattern, allowing f followed by digits and r/v and optional trailing digits, or fRos. Original tokenization splits on dot, comma, whitespace and the explicit image break, drops high-ASCII and curly-braced forms. All retained rows are eligible. Pairs are overlapping neighbors in a row, with no intentional crossing to the next row. An image break is treated as a delimiter rather than an adjacency veto, per the script.

| setting | lines | tokens | qokeey | distinct hit faces | same-form pairs |
|---|---:|---:|---:|---:|---:|
| original | 4197 | 31796 | 340 | 66 | 16 |
| panels included | 5385 | 38456 | 366 | 82 | 16 |

[IVTFF v2.0.2 p.20](https://www.voynich.nu/software/ivtt/IVTFF_format.pdf#page=20) defines $I=S as *Marginal stars only*, A as astronomical excluding zodiac, Z as zodiac, C as cosmological. S is not a celestial chart category. All 201 S hits belong to 11,542 positions (14 pairs): 195 on $Q=T (quire 20), six on f58v. [f103r](https://collections.library.yale.edu/catalog/2002046?child_oid=1006254) with 30, the highest S count, physically has separate marginal stars and rows of prose. The actual A denominator is zero under the original filter. With panels included A has 3/857 at f68r3.1 #33, f68r3.9 #2 ([image](https://collections.library.yale.edu/catalog/2002046?child_oid=1006196)), and f68v2.2 #4. Z has 1/1267, C 2/2218. A different inference, that the star-marked paragraphs themselves discuss a celestial topic, would require new evidence; neither is their medical content established here.

With the author's B+P grouping for recipes, occurrences per token against the complement give (109/7737)/(231/24059)=1.47 under the original filter and (120/9024)/(246/29432)=1.59 including panels. The other file/tokenization checks range from 1.53 to 1.61. None reproduces the older claim of 367 and sevenfold enrichment using these denominators; a different source, definition or denominator is not ruled out. A separate analyst, without being told the reported totals, reproduced both main filters (READINGS.md).

## 3. Why the “most doubled” group changes

[IVTFF p.24](https://www.voynich.nu/software/ivtt/IVTFF_format.pdf#page=24) reserves @ plus three digits and semicolon for an encoded sign, not a comment; braces denote a ligature. At all 72 occurrences of qokee@152;y across 70 rows in the broad split file, RF-er has qokeedy at the same ordinal and the same number of groups. Seventy of those 72 occurrences fall into the narrower filter. Below change **only** @152;, before the other erasures. X is an opaque separate sign. Mapping it to d is a sensitivity, not a decoding key nor a reconstruction of every RF-er editorial choice. Retaining a sign also restores nine narrow-filter positions otherwise emptied by deletion.

| treatment, narrow filter | tokens | qokeey / qokeedy | doubled qokeey / qokeedy | either → either |
|---|---:|---:|---:|---:|
| erase | 31796 | 340 / 218 | 16 / 12 | 43 |
| preserve as X | 31805 | 270 / 217 (+70 qokeeXy) | 10 / 12 | 31 (X outside these two) |
| d sensitivity | 31805 | 270 / 287 | 10 / 19 | 43 |

The original 16 pairs consist of 10 literal RF-e qokeey repeats, f75r.38 with the extra sign on **both** members, and five mixed pairs at f105r.3, f108v.6/.35/.49 and f111r.31. See audit.json for split starts, both readings and all six pairs. Counting only identical qok… forms of length ≤10, preserving the one sign removes qokeey's lead. In four direct split comparisons the same order holds for qokeey vs qokeedy pairs: ZL 12/18, IT 12/18, RF-e 10/12, RF-er 11/19. **The pooled family still clusters**: 43 either-to-either pairs and 28→29 same-spelling pairs within the two forms under erase→d. This is a narrower result than disproving the proposed family or assigning meaning to repetition.

The image test was designed *after* the discrepancy was located. The plate includes both members of all six affected pairs and 12 hash-selected controls on these same four pages, not a cherry-picked success set. Each of three AI readers classified the preceding mark as expected at 10/12 affected positions; controls 12/12,12/12,11/12. Two multi-row crops did not separate their targets reliably. Those are failures or abstentions, not corrected after inspection. A sign with a visibly distinct form is not normally absent from the page; its sound, status as a separate grapheme and function are unresolved. See EXT-DESIGN.md and READINGS.md. Crop coordinates use [Ryan Allen's CC BY 4.0 glyph map](https://ryanallen.com/voynich/); photographs Beinecke Rare Book and Manuscript Library, Yale University, MS 408. forms.png consists of cropped and enlarged Yale photographs in randomized order.

## 4. Does the named external chapter supply that lexical anchor?

The dictionary aligns f3r with madder (Book III.160) and a separate [illustration file](https://github.com/Workwrite-Niidome/voynich-manuscript-analysis/blob/c11c64137ff319d4fe30ef69970e8ec616fcd2c4/analysis/illustration/dioscorides_mapping.md#L17-L18) uses III.143 instead. These need not conflict: **the heading moves between editions**. Match the name, not just the number.

| named chapter | Greek, Wellmann vol. II (1906) | Spanish, Laguna (1555) | English, Osbaldeston/Wood (2000) |
|---|---|---|---|
| Anthyllis, control | III.136, p.145 δραχμῶν | III.147, p.360 dramas | III.153, no literal unit |
| Peony, contrast | III.140 pp.149–150 absent | III.151 p.364 absent | III.157 absent |
| Madder | **III.143 pp.152–153 absent** | **III.154 pp.366–367 absent** | **III.160 p.532 absent** |
| Anagyris, control | III.150 p.158 δραχμῆς | III.161 p.370 drama | III.167, no literal unit |

* [Greek print p.152](https://archive.org/download/BIUSante_65865x02/BIUSante_65865x02.pdf#page=180) and [Harvard First1KGreek text](https://github.com/OpenGreekAndLatin/First1KGreek/blob/master/data/tlg0656/tlg001/tlg0656.tlg001.1st1K-grc1.xml). Remove notes separately, retain tails and paragraph boundaries. Neither specified stem occurs in §143 body or notes; no distinct abbreviation apparent in the body in print. The nearest positives on either side are §136 and §150, each at distance seven (lower number primary by tie rule). §147 is Alcaea and there is no §160 in this volume. The title page is MCMVI and TEI volume 2 imprint 1906, despite the collection-level CTS short label 1907–1914.
* [1555 Antwerp impression, scan p.381](https://tile.loc.gov/storage-services/service/gdc/gdcwdl/wd/l_/10/63/2/wdl_10632/wdl_10632.pdf#page=381). Named headings located before each target body, separated from italic commentary. A second reader reproduced both negatives and both positives; no abbreviated variant of the requested unit apparent in the target. This is a historical translation of the same work, not an independent source of Voynich vocabulary.
* [English p.532](https://web.english.upenn.edu/~cavitch/pdf-library/Dioscorides_De_materia_medica.pdf#page=561). Its III.147 is Onosma, not peony. No literal drachm/dram stem anywhere in **III.140–170**, including both positive chapters where this rendering instead uses forms of “teaspoonful”. This edition therefore cannot by itself furnish a discriminating negative. It does verify that III.160 can refer to madder. No evidence identifies the exact witness consulted by the proposer.

Failure to substantiate that one comparison is **not** evidence that an unidentified MS408 herb, passage, or another recension could not mention a unit. A secure alignment would require independently linked objects and word roles or an ordered paired text with unseen terms predicted before inspection. Here the public study selected the lines, the true external wording is unknown and the claimed sense is not independently obtained. No reversible translation follows.

## Reproduction

SOURCES.json lists URLs, bytes and SHA-256 for 20 files. The archive's eight selected member hashes and permanent links are in claims.json. Fetch only data, never execute downloaded programs. Inputs are not duplicated in this folder. Map each prefix to a directory via environment variables: R = VM_ROOT (the project data directory), D = VOY_MARG_DATA, C = VM_ASC, O = VM_OLD, A = VM_INK. Populate matching paths below each. Use an expendable copy of the package with Python 3.11+, lxml, Pillow, DejaVu Sans and Poppler pdftotext. Image bytes can vary with library versions; the original fixed plate is supplied. The words in plate calls and the printed source checks are recorded observations, not automatically generated readings.

    sha256sum -c SHA256SUMS
    python3 -B verify.py
    python3 -B patterns.py
    python3 -B aperture.py
    python3 -B audit.py
    python3 -B comparators.py
    sha256sum -c SHA256SUMS

The initial plan, subsequent chapter, translation and image locks have separate hashes. The locks document order and decisions, not an external timestamp or prior blindness to the paper's own numbers. Earlier inspections and caveats are specified there. The associated analyses are about lexical evidence only; no medical use of the passages is intended.

