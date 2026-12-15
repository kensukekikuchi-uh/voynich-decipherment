# Reproduce

Use Python 3.12 (tested 3.12.16), NumPy (2.3.5). No network required after obtaining public transcription files. The working directory is this folder; VM_ROOT defaults to its parent. Put the two exact files here:

* `$VM_ROOT/ZL3b-n.txt`, [ZL3b](https://www.voynich.nu/data/ZL3b-n.txt), SHA256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc
* `$VM_ROOT/structure/IT2a-n.txt`, [IT2a](https://www.voynich.nu/data/IT2a-n.txt), SHA256 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5

The copies of the transcriptions are not redistributed here. [Index and notes](https://www.voynich.nu/transcr.html). Recheck the digests after downloading. If the origin serves new versions rather than these editions, they are new inputs and this test stops by design.

```
sha256sum -c SHA256SUMS
python3 -B test.py --train
python3 -B test.py --check
python3 -B proof.py --check
```

Omitting --check writes results.json and proof.json, respectively. --check compares an exact regenerated string; do not run Python with -O. The training printout counts [r:n] branches separately, not as separate label successes. Tables and lexical inclusion rules are in PLAN.md, READERS.md, REGISTER.md. Counts use **locally fixed** IVTFF locus IDs, not string occurrence searches. A proposed word only succeeds when all digits are compatible. No translation by partial digraph or modernized name. Counts under 9! preserve the chart shape classes and letter classes; they are not general upper bounds over arbitrary mappings.

Independent files:
* `test.py`: each digit mapping has one bit among 362880; a single word's position masks are intersected. OR within one caption across register terms before adding one to that key's score, so multiple compatible terms never multiply the score. Identity key is bit zero and independently checked by a direct digit comparison. The 9! mask engine is also checked on a small synthetic set against a scalar reference. `results.json` contains separate controls, caption filters, counts, maxima and the frequency distribution.
* `proof.py`: no import of the mask engine, separate IVTFF parser. Each potential comparison gives a partial, injective map on digit classes. At each label the union of such maps is represented with signed coefficients by inclusion-exclusion. For a key P, multiply over labels the factors (1 + x I_label(P)), where the indicator says whether at least one word fits. A merged partial injection on m digits has exactly (9−m)! completions. Summing the product over all full keys gives the binomial moments M_i = sum over j≥i of binom(j,i) × N_j. Invert from largest i down to recover all N_j, the numbers of keys admitting exactly j positions. For primary, M = [362880,11460,126,1], so N = [351545,11211,123,1]. The program checks all 18 distributions only after this separate computation. It does not re-audit the editorial transcription of Table 1 or the shape classification.
* `proof.json`: row IDs in one_or_more_regs index words that *some* assignment could match at that row considered alone. They are neither identifications nor recommendations of rival readings. `results.json` reports the first maximum in lexical order automatically to help verify maxima, not as a candidate key.
* `register.py`: optional, to compare a fresh extraction against register.json; see REGISTER.md.
* `media.py`: optional. Pillow and pdftoppm (Poppler) also required. Run `python3 -B media.py path/to/NSA-report.pdf` against the [full D’Imperio report](https://www.nsa.gov/portals/75/documents/about/cryptologic-heritage/historical-figures-publications/publications/pre-modern/voynich_manuscript.pdf?ver=2019-08-09-093405-303). It regenerates both blinded images in memory and checks PNG digests, which can differ with a different renderer or compression library. [Yale original f100r](https://collections.library.yale.edu/iiif/2/1006248/full/!2400,1500/0/default.jpg) as viewed here had SHA256 67280d7f10b4f3373e9722376c662595cc93123cbd6eebae26a075001737ad3c. This was used for visual location, not automated scoring.
* The first freeze was PLAN.sha256 (protocol, readers, register and its helper); the chart and the calibration page had already been seen. TEST.sha256 was written before the first training-only printout and before scoring the other pages. proof.py is post hoc arithmetic verification, not new training. Neither the timing nor an unpublished holdout is guaranteed by a cryptographic digest. The physical comparison is not blind to prior study of the whole corpus by these agents.

