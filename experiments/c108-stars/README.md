# C108-A/B | Do marginal stars always accompany a visible break?

**Not established.** The two readers agreed on the number of main stars on all six faces (89 total, plus one companion or uncertain mark). They did **not** agree as closely on how the text looks beside the stars. The required contrast failed: five faces met the continuation-like criterion, but no face met the separate control criterion. This is not a test of paragraph semantics or of a translation.

## Why these six?

[Quire 20 catalogue, René Zandbergen](https://www.voynich.nu/q20/) and [the earlier tally](../c103-stars/README.md) suggested a contrast among a face with equal star and approximate paragraph counts, a companion, faces with more stars, and the final partial sample. The six faces were purposefully selected, not sampled at random. Here we use the **entire photographed face** for each, including all of f116r. No transfer of these counts to the first 30 P0 loci or to a proposed 330-entry segmentation is implied.

## Two initial readings in separate contexts

Each reader saw six unaltered original-resolution JPEGs, not the catalogue, proposed totals, transcriptions, text coordinates, or the other reader's votes. Orders A/B were 3,4,2,5,6,1 and 2,5,6,3,1,4 using the table below. One reading per face was fixed before going to the next face. Printed numbers and fragments of facing leaves remained visible. Both readers were AI instances of the same model, not human examiners or independent witnesses to the manuscript. Visual scale after display was not measured. The checks concern totals, not whether they selected identical individual marks.

The columns are P/R/N/U and a separate A. Only stars of the main leaf count. Ignore tails and small knots at their ends. P means a first line of a block, a clearly short preceding line (under about three quarters of nearby normal width), or an obvious break of at least 1.5 typical spacings. R means normal vertical spacing and a preceding line at least about three quarters wide. N means clearly no adjacent line; U means uncertain placement or a borderline reading. A is an ambiguous or companion star, outside the main total. Neither P nor R resolves whether a new entry actually begins: a full line can also end a paragraph.

| Face | Reader A: P/R/N/U + A | Reader B: P/R/N/U + A | Main, both |
|---|---|---|---:|
| f114v | 7/3/0/2 + 0 | 7/3/0/2 + 0 | 12 |
| f106r | 11/1/0/3 + 1 | 8/3/0/4 + 1 | 15 |
| f108v | 2/10/0/4 + 0 | 2/8/0/6 + 0 | 16 |
| f111r | 4/11/0/2 + 0 | 4/11/0/2 + 0 | 17 |
| f111v | 0/11/0/8 + 0 | 0/13/0/6 + 0 | 19 |
| f116r | 5/2/0/3 + 0 | 5/3/0/2 + 0 | 10 |

The registered criterion required two or more faces each with at least two R on **both** readings and main totals within one, **plus a different control face with both P ≥ 5 and R ≤ 1 on each reading**. The two counts were five and zero. Even f114v, with 12/12 in the catalogue comparison, received 3 R on each reading. Both sets of main counts add to 89, not two independent samples of 89. P/R/N/U agreed as a vector on just two faces, and each reader placed 22 main marks in U. We do not choose a new cutoff using these results.

## Source checks and reproduction

Source: Yale University, Beinecke Rare Book and Manuscript Library, MS 408, [catalogue](https://collections.library.yale.edu/catalog/2002046), [IIIF manifest](https://collections.library.yale.edu/manifests/2002046), [reuse policy](https://www.library.yale.edu/policies/reuse). Metadata keyed from Ryan Allen's [Voynich Glyph Map](https://ryanallen.com/voynich/glyph-map.html) (CC BY 4.0; selected and rearranged here), [archive](https://ryanallen.com/voynich/glyph-map/glyph-map.zip). Metadata licensing is not taken as a grant for the photographs. No images, crops, text, pixel coordinates, or star-level records are included.

An independent metadata check found one row and one matching canvas, painting body and ImageService2 per face, with matching dimensions. It does not rule out other exposures elsewhere. Both readers matched each received JPEG to the pinned byte digest, JPEG format and dimensions before inspection. In aggregate.json, sha256 lists manifest, archive and pages.tsv. first_readings rows give face, OID, pixel width/height, JPEG byte count, SHA-256, and the two five-count vectors. The pinned JPEG addresses have the form `https://collections.library.yale.edu/iiif/2/{OID}/full/full/0/default.jpg`. The private commitments are the rule, the two decks and reader A's votes/method, then reader B's votes/method. The independent counter's hash is separate. A different implementation confirmed all 6 × 13 per-face checks, totals and decision. The only synthetic check correction before reading the votes was an expected count of jointly positive R faces in the test data.

From this folder run `python3 -I -B score.py` (standard library only, local aggregate inputs, no writes or downloads). This repeats the arithmetic, **not** the visual judgments. The totals are complete faces, equal main counts, equal four-count vectors, both R positive, both R ≥ 2, equal counts including A, qualifying candidate faces, qualifying controls. A new visual study should withhold this file and these totals from the readers.
