# C141-A/M/V | A proposed single-line paragraph on f112v

**The line is real. Treating it as an independent 34-letter paragraph is an additional editorial choice.** All three fixed transcriptions have 47 consecutively numbered P0 rows here. Line 35 (thirteenth from the bottom) contains six words in either split, with 36, 35 and 36 slots respectively in ZL, IT and RF. In both witnesses that encode explicit paragraph boundaries it ends a paragraph and does not start one. RF supplies no such test. No reading or gloss is established.

## Which claims can be compared?

- [Jorge Stolfi, #286, February 2026](https://www.voynich.ninja/printthread.php?page=29&tid=4746) explains the proposed break by a nearly full preceding line, an initial gallows and a possible omitted star. This is a proposal, not a transcript tag.
- [#660, July](https://www.voynich.ninja/archive/index.php/thread-4746-66.html) distinguishes a selected sample from the larger collection. [#854, September, quoted in this public thread](https://www.voynich.ninja/showthread.php?mode=threaded&pid=91331&tid=4746) concerns a restricted search. The restricted set cannot be reconstructed by counting stars.
- [#1033, October](https://voynich.ninja/thread-4746-page-104.html) discusses two different proposed identifications for this line and a shortest length of 34, then 74. We did not recover a common row inclusion ledger across these dates. The count in the separate bee comparison there is not the denominator for this claim.

Using the [C100](../c100-cohort/) explicit paragraph procedure on the same 23 faces (only loci 1–30 on f116r), each of ZL and IT has 283 nonempty P0-containing groups. ZL has no single-row groups, IT one. Neither has a group at or below 34 letters. The two smallest distinct lengths are 74 then 75 for ZL, 44 then 74 for IT. These are lengths in sorted order, not the next physical paragraph. No assumption is made that the claimant used this corpus, transcription or counting unit. This checks a prerequisite, not every possible editorial subdivision.

## Physical check

The [Quire 20 catalogue](https://www.voynich.nu/q20/) provides the 13-star count. Two separate masked AI readings (not two human palaeographers) inspected unmodified full JPEGs once each in different orders. Beforehand they received image identifiers, digests and dimensions, not the target, claim or transcription scores. Folio marks or adjacent leaves might be visible; display scale was not independently controlled. Both readers have seen other leaves. For the target they agreed on:

- 47 lines, 13 main stars, one definite star in the top three lines;
- a short thirteenth line from the bottom and a long fourteenth, using a three-quarter-width cutoff;
- **one definite star somewhere in the three-row band, lines 34–36.** Neither count rose when possible stars were included. This does not locate it specifically on line 35. Our band is not necessarily what the author meant by “near”. No star-to-paragraph function or identity is inferred.

Measured widths on the target from the full span of Atlas word ink boxes on each row were 68.26% and 109.16% of the median (floored at 0.01 percentage point); 47 consecutive row numbers, no nonincreasing adjacent vertical medians. The first implementation measured these; the second reviewed the routine and used the reported ratios, **not** an independent coordinate recount. Both readers' classifications agree. Auxiliary faces were not selected later to repair a failed gate. On f107v they counted 50 versus 51 lines (the transcriptions give 49); f114r also shows a count mismatch between sources. Do not equate visual and transcription row numbers in general.

## Replay

Data credit: [Yale University, Beinecke Rare Book and Manuscript Library, MS 408](https://collections.library.yale.edu/manifests/2002046), [Ryan Allen, Voynich glyph map](https://ryanallen.com/voynich/glyph-map.html) (CC BY 4.0, reduced to aggregate widths and row counts), and the three [fixed transcription sources](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw). No image, crop, box coordinates or manuscript text are included. Image metadata and received image digests are checked separately. For your own permitted extracts, from this directory with the pinned C132 dependency tree, Python 3.12, NumPy and lxml:

    python -I -B stars.py --toys
    python -I -B stars.py --aggregates
    python -I -B stars.py YALE_MANIFEST.json GLYPH_MAP.zip IVTFF_DIR

No network, no file writes and no JPEG input. The last command checks the pinned metadata and transcription and Atlas measures. It **cannot redo subjective readings**. The packaged toy and aggregate logic was run with hash-matched in-memory siblings; the extraction functions ran against pinned inputs separately. Whole command-line replay from a fresh checkout remains untested.

Expected lines (compact ASCII JSON, sorted keys, LF), in canonical face order f107v / f112v / f114r:
1. Each face, OID, width, height and JPEG SHA-256 as listed.
2. a: by edition and face, P0 rows, consecutiveness, selected length, two word counts, unknown slots, initial p/f, literal substring flags for dain, daiin and chedy. b: groups, singleton count, lengths ≤34, lengths 35–73, two shortest distinct lengths, singleton target counts across three faces and f112v.35 start/end/singleton indicators. c: valid boxes, alternate IDs, bad boxes, row count, consecutive indicator, adjacent inversions/ties, two ratios and two box counts. Atlas uses ink bounds (not outer cell rectangles).
3. Both reader decks in canonical order, five registration bits and decision (0 unresolved, 1 band empty, 2 band occupied). Each deck record is byte count and eight judgements: line and star totals, top certain/inclusive, lower band certain/inclusive, short/long. A census judgement may be unknown (−1). Reordering with metadata recovers both original vote hashes.

A and M-a/b were independently reproduced to exact common bytes. A correction to metadata field names in the independent pipeline preceded comparison. The 54 visual values, five registration gates and decision match a separately frozen aggregation. Protocol hashes A/M ed0fbadba116faaf08ba2f7a2cdad60ca767009e135e1f42d3c812d14c7b1250, V d55c10e3e33c6e92822a4d83f0c7795c9a270d7a75610f4506999682fee87a31. Comparison manifests: f2ade0eb7e7860296caff7ae50e4781f6daa1c9ace7516dc7e4b2b88af1e611a (A and M-a/b); b32100a14b0b9ee8f3474e38a9581d32368baf03e99457340aaabf327626973c (static c review); d2bd1f5f76305ee91a9a347003a3acd04bdc668e277f29cb63b2afc77df696ce (V).
