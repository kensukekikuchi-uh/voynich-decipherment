# f33v and f78v — regular pronunciation vs. recovery of language

**Result.** One can reconstruct appreciable portions of the two published *pronunciations* by applying a small, declared part of the phonetic chart. With the chart fixed on 93 other botanical faces, its outputs did not predict the tested Ottoman Turkish surface forms or spelling better than vowel-/consonant-preserving wrong keys. In an independently measured three-word example, two initials have the predicted short legs but the other is not distinctly extended on the predefined metric. There is no validated reading here.

## What had been seen, and what was scored

See PLAN.md and IMAGE_ADDENDUM.md, hashes in LOCK and IMAGE_LOCK. The [2022 paper](https://dergipark.anas.az/index.php/turkology/article/download/1625/1573/1788) gives the chart on printed p.95 (PDF p.3), two **coauthored** raw readings and subsequent interpretations on printed pp.97–100. Rows 1–3 and other material were open; 4–11 were withheld from construction of this particular implementation but appear in that very paper. The manuscript and paper informed the authors themselves. Row matching tests only whether the published alignment is reproducible by a reduced chart. It is **not** an independent decipherment holdout.

- Source: [Yale MS 408 f33v](https://collections.library.yale.edu/iiif/2/1006139/full/full/0/default.jpg). Exact dot-delimited IVTFF P0 groups; angle-marked illustration breaks split words, commas, ambiguous groups and unmapped syllables are not guessed. Minimum 3 input units after joining ch as one. ZL = ZL3b-n, IT = IT2a-n. Agreement = multiset intersection on the **same line**, not necessarily proof of the same stroke. These are variant transcriptions, not independent data. Multiple hits do not permit reuse of the same output characters.
- Match declared equivalents (e.g. A/E/Ə share a class), all permitted ii/ee readings and printed slash choices; score maximum ordered nonoverlapping substring matches in each author's line, ignoring printed spaces and hyphens. Thus a match can straddle a printed boundary. No added dictionary synonyms. Some unmatched cues can be legitimate alternate graphic readings. The matrix and all 8! permuted totals are in readings.json. With ZL, 47/76 groups enter. ATA: 37/47 (unconstrained 37), MBA: 30/47 (unconstrained 32). Respective shuffled means 6.875 and 6.375; original alignment unique best for each (one of 40,320). Agreement subset: 36/45, 28/45. IT alone 42/52, 31/52. This is a strong alignment control, **not** a chance estimate for having discovered the alphabet.
- Two tangible differences: [row 4](https://collections.library.yale.edu/iiif/2/1006139/1450,978,267,104/full/0/default.jpg) has a small rounded form after a tall sign; ZL qokar predicts DOLAR and matches both, IT qokor yields DOLOR. [Row 6](https://collections.library.yale.edu/iiif/2/1006139/786,1095,205,108/full/0/default.jpg) has an open-bottom loop; ZL dar predicts SAR and matches MBA, IT dor predicts SOR and matches ATA. The corresponding snippets are visible in the p.98 chart. **No forced choice or retuning** from either image.

## Does the reduced chart generalize?

Vocabulary and trigram counts use [UD Ottoman Turkish DUDU](https://universaldependencies.org/treebanks/ota_dudu/index.html), a later/mixed-period Latin transcription, not an asserted identification of the manuscript's dialect. Of 13,522 training integer-ID entries, 12,800 alphabetic forms (5,166 reduced types) enter. Use distinct start and end, add 0.1 per possible non-start symbol, equal weight per source type, per-type mean over letters plus end. Primary fixed version takes every possible ee→G and ii→Ğ; letters not sharing G/Ğ remain distinct, including Ç vs C. DUDU has no literal modern ğ, so the Latin scholarly ġ is additionally tested as ğ rather than folded to g. The latter convention was a **post-inspection sensitivity**, not an added win condition. Recheck with ii, ee always separate. Under each scoring rule 1,999 paired key permutations (seed 33478) separately reassign the same four vowel and twelve consonant output classes. Comparisons are descriptive and unadjusted. Exact and sampled counts: language.json.

| Test | Input coverage | exact types found in train | mean bits log₂ per symbol | wrong-key mean | fraction ≥, including chart |
|---|---:|---:|---:|---:|---:|
| Supplied f33v rows 4–11 | 47/76 | 2/40 | −4.919 | −5.609 | .0365 |
| All herbal P0 f1–56 except f33–40, ZL | 4,226/7,699 | 10/1,196 | −5.751 | −5.697 | .569 |
| Same transfer, also found in IT | 4,018/6,427 | 10/1,102 | −5.763 | −5.692 | .5885 |
| Positive: actual DUDU test forms surviving inverse chart | 3,138/9,471 | 562/1,266 | −2.920 | −5.286 | .0005 |

For the 93-face transfer set the ten matches account for 115 tokens; type recall p=.615, token recall p=.334. The alternate double-letter and ġ readings also fail to separate it from wrong keys on mean log-score (p=.5005–.642 on ZL). The represented DUDU test is **selected**, not a random linguistic sample: a controlled check that this scoring method detects its own target language from an exact inverse on the usable subset. The comparison is not a proof about all possible Turkic orthographies or about extensive rules omitted by the partial chart.

## f78v — where the two readings are meant to differ

The [author's response pp.172–73](https://turkicresearch.com/files/articles/123e8b31-772a-40b6-af1e-5f50f534e914.pdf) prints three samples. Surrounding forms on [Yale f78v](https://collections.library.yale.edu/iiif/2/1006215/full/full/0/default.jpg) locate, in print order, [line 19](https://collections.library.yale.edu/iiif/2/1006215/965,1398,425,112/full/0/default.jpg), [line 29](https://collections.library.yale.edu/iiif/2/1006215/973,2724,500,132/full/0/default.jpg) and [line 16](https://collections.library.yale.edu/iiif/2/1006215/1610,1220,831,138/full/0/default.jpg). Line 19 is followed by ol, line 29 by otchey; line 16 has okey immediately before the sample and qokdy after it. Both ZL and IT yield three isolated lchedy here (line 16 word index differs because of uncertain boundaries). Over all P0, ZL gives 104 such tokens, IT 114, no literal xchedy; 96 distinct line+form pairs intersect. These counts **do not test the proposed X frequency by themselves**, because the hypothesis specifically says EVA misses graphic distinctions. Other initial signs, comma-framed candidates, and longer suffixes are tabulated in endpoints.json.

A second reader measured the two apparent lower arm endpoints on ten anonymously shuffled crops. See READER.md. The denominator was the subsequent c's height in source pixels, [Ryan Allen's glyph map](https://ryanallen.com/voynich/) (CC BY 4.0) except one manual case, and slope from neighboring c/e box bottoms. The numerical thresholds are ours, not the author's. Values in the table are raw, slope-adjusted, and range with alternative endpoints, both slopes and ±2 px differential displacement. This is uncertainty propagation, **not** statistical confidence.

| ID | claim | gap / height | adjusted | range |
|---|---|---:|---:|---:|
| E, .19 | similar | 1/20 | .082 | 0–.182 |
| D, .29 | extended | 7/26 | .293 | .115–.370 |
| C, .16 | similar | 5/21 | .215 | .119–.333 |

Both claimed similar cases stay within ≤.35. The claimed extended case does not get near ≥.70 under the considered endpoints; the left hairline is faint, so this is *not* verification that the underlying letters were the same. Four unlabelled comparators on other Q13 faces (B, F, I, J) are robustly extended numerically; three more are sensitive to the endpoint or tilt. There is no third-party truth for assigning any sound to them. They come from a cached subset of the same quire, not seven independent texts. No numerical estimate of global X frequency is claimed. Other interpretations of the thin line remain possible.

## Reproduce

Use the exact files/URLs and SHA-256 in sources.json (no raw photo, paper or full corpus is redistributed). Local defaults are examples. Set ZL, IT as file paths, VM_INK for glyph.zip and its raw/ photographs, TRDIR for the 2022 paper named asgarov.pdf, DUDU train and test and f33v.jpg, TRPAPERS for m13ata3.pdf. Image originals must match the recorded bytes. Run from this folder with Python 3.12, Pillow 13.0, PyMuPDF 1.26.6, NumPy 2.3.5. The common.py CLI records the **default** paths in sources.json; verify.py can validate paths after relocation.

    sha256sum -c LOCK && sha256sum -c IMAGE_LOCK
    python -B verify.py
    python -B packet.py
    python -B ends.py
    python -B reading.py
    OPENBLAS_NUM_THREADS=1 python -B language.py

These compare regenerated files against fixed results; packet.py additionally writes the masked anonymous panels to TRDIR/blind. Exact PNG hashes can depend on the Pillow font renderer. There is no inference from lack of a test result in an unrepresented dialect. The narrow lexical proposal about lunar shapes is evaluated separately.
