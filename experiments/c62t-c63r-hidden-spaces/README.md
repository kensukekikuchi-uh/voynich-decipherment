# C62-T / C63-R | Separator roles without the key

**The reference from a German novel recovered many words of a known cipher in the right order. It still missed the required number of distinct separator symbols.** Adding a separate test for predicting unseen sequences in MS 408 did not yield a stable external advantage. These are two experiments, not a proposed reading.

## C62: ordered agreement, not full decipherment

We did not give the fitting algorithm the 27 published separator roles or German text from other pages of the same work. Every third page starting at page 2 was used to fit mappings; every third starting at page 3 was reserved. The remaining pages were not used as German language material. A and B encode the normalized German of those training and reserved pages for positive controls, with one name or multiple names per letter or separator. C uses the historical cipher itself.

Model the first portion of each outside text in runs of eight words, with spaces as an additional output letter. Keep up to 96 frequent input symbols. Fit a many-to-one assignment on training runs using adjacent counts, an alias penalty, 64 deterministic starts and 48 sweeps. No global optimum is claimed. Predict at least two non-space letters between two predicted separators, dropping pieces with unmapped inputs. NEW additionally excludes exact sequences of input symbols already observed between predicted separators in training. Compare by the longest common subsequence of words **within the corresponding line**. Counts are divided by the number predicted, not by all words of the historical plaintext.

* Real C, external G: 1,518/2,636 in order (57.59%); NEW 706/1,592 (44.35%). With M these were 307/2,636 (11.65%) and 72/1,592 (4.52%).
* Both inferred 19/27 reference separator types. All 19 proposed types were in that inventory; their corresponding occurrences accounted for 3,640 of 4,326. This is **not** a verified label at each historical position. The fixed 75% type threshold required 21, and was not relaxed. Thus G passed only its two synthetic controls (25/27 and 73/77 exact symbol assignments); M passed none of the three.
* The two sequence criteria require at least 1,500 and 600 predictions with at least 30% and 10% in order respectively. For each, require an inclusive upper fraction <= 1/1,000 under the exact product of within-page cyclic shifts and a positive margin after leaving out any page. Small rotation fractions alone did not suffice. Require at least 75% precision and recall on separator types and occurrences, and 80% symbol accuracy on artificial controls.

## C63: a separate predictive cost check

The real C fits overlap C62, but this time no plaintext file or labels are needed. Use entirely new runs of length >=16 made of selected input symbols (U), and their first occurrences (W); Z includes all covered held runs. These are fixed selections, not a compressor for the whole manuscript. A run model predicts a next letter or end from up to three letters of left context (Q3), then predicts an input alias by its add-one-smoothed training frequency within that letter. D predicts the original input unit from its own training context. Round each negative log cost upward to units of 1/65536 bit. Include the end position. Q1 is also recorded, not used for selection.

All four external synthetic controls selected their own reference, recovering 27/27 or 78/78 names. The historical C favored G over M (6.041 vs 7.516 bits per position over 615 new runs, 21,408 positions); D needed only 5.004 bits. Thus even an actual historical cipher can favor D.

MS uses P0 input with the odd B sections as training and even as reserved. Retain the transcribed divider as an ordinary symbol (N) or remove it after tokenization (O); compare run order and its complete reversal. Across 36 input conditions the external winner was M in 28, G in 4, and neither in 4. A win requires both U and W to have >=100 runs and to lead by >=0.05 bit per position on both. The retained divider was mapped to a space in 36/36 fits; this does not authenticate a word boundary. No external winner beat D by the required 0.02 on both, so no joint condition passed (12 settings, two possible references each). A joint result would also require agreement of the three versions, matching at least 10 and 80% of shared assignments for each pair. A negative result cannot identify, or disprove, a language.

## Sources

* M: [Promptuarium medicinae](https://www.uni-giessen.de/de/fbz/fb05/germanistik/absprache/sprachverwendung/gloning/ch/1483pm.htm), Magdeburg, 1483; Middle Low German. Use the Giessen-hosted transcription associated with the Seidensticker edition (1990) for personal, scholarly, noncommercial work only, keeping its header intact. HTML wrappers differ; the reader checks the complete preformatted block **including** the notice, then the lines and their original labels. There are 11,342 lines and 65,051 word positions on leaves 1–72. M is not Macer.
* G: [Grimmelshausen, Simplicissimus](https://hdl.handle.net/21.11113/4gssq.0), 1669, via the Borcherdt edition of 1921. [TextGrid TEI](https://textgridlab.org/1.0/tgcrud-public/rest/textgrid%3A4gssq.0/data); [record](https://textgridrep.de/browse/4gss0.0) under CC BY 4.0, TEI referring to CC BY 3.0. Count 751 paragraphs across six books, 190,608 word positions. Neither the edition nor the language is treated as contemporary with the manuscript.

Use normalized letter sequences and keep unusable words as null positions. The split is M leaves 1–36 / 37–54 / 55–72 and G books I–III / IV–V / VI. The three blocks have 32,187 / 16,504 / 16,360 and 92,845 / 59,483 / 38,280 positions. G's final block includes two null positions. Both readers pin the entire sequence per block and do not use the second and third blocks to select the reference model.


* [Three MS 408 transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw): arrange ZL3b-n.txt, structure/IT2a-n.txt and calendar/RF1b-er.txt under INPUTS. The three files are different readings of one manuscript. The P0 selection retains unambiguous lowercase words. R uses individual letters, G groups the specified compound symbols, and P additionally groups the listed recurrent suffix-like strings. Each is evaluated in the given and reversed order of units within a run; neither direction is asserted to be historical.

Use Stockholm University's [Copiale project](https://www.su.se/english/research/research-catalogue/research-projects/d/decipherment-of-historical-manuscripts/the-copiale-cipher): [cipher](https://www.su.se/download/18.4347052c19c47d1ff802df4/1771944422949/copiale-transcription%20%281%29.txt) and [deciphered German](https://www.su.se/download/18.4347052c19c47d1ff802df0/1771943955387/copiale-deciphered.txt). Input byte lengths and digests are checked by the script. The separator convention is informed by the key figures in [Knight, Megyesi & Schaefer (2011)](https://aclanthology.org/W11-1202.pdf) and the positional checks in C53–C54. A role label does not disambiguate a symbol at every occurrence.


## Verification

Run from this directory with legally obtained local copies of the specified inputs kept outside the repository. No downloads, editing of inputs or raw data exports by the supplied programs. CPython 3.12.16, NumPy 2.3.5 on Linux. These are standalone offline replays; the input, estimate and assessment were originally sealed separately and the estimates regenerated before scoring. Both original studies have been exposed to this material in earlier investigations. The held sets are not new historical sources.

Expected replay files are plain JSON (one JSON value per line; sorted keys, ASCII escapes, no optional spaces, terminal LF). For a split trial, join the two **disjoint** test dictionaries by key, not by averaging their rows. The following helper reconstitutes the expected stdout without source data. Use Bash (not sh) for the process substitutions below.

```bash
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
expected () {
  python3 -I -B - "$1" <<'PY'
import json,sys
from pathlib import Path
stem='summary'+sys.argv[1]+'-'
def get(s):
    return json.loads(Path(stem+s+'.json').read_bytes())
def emit(x):
    print(json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':')))
emit(get('input'))
if sys.argv[1]!='64': emit(get('fit'))
a,b=get('test1'),get('test2')
assert not a.keys() & b.keys()
emit(a|b)
if sys.argv[1]!='64': emit(get('criteria'))
PY
}
sha256sum -c SHA256SUMS
python3 -I -B replay62.py "$COPIALE" "$GERMAN" "$PROMPTUARIUM_HTML" "$TEXTGRID_TEI" | cmp summary62.jsonl -
python3 -I -B replay63.py "$INPUTS" "$PROMPTUARIUM_HTML" "$TEXTGRID_TEI" "$COPIALE" | cmp <(expected 63) -
```

C62 lines: input checks; fit score and outputs with key, history, ALL and NEW prediction digests; test [exact synthetic assignments or null, type counts, occurrence counts, [ALL, NEW], decision]. Counts give intersection, predicted and reference sizes. Ordered rows give predictions, in-order matches, inclusive upper numerator and denominator, minimum deletion margin numerator and denominator, rotation and distribution digests, decision. **Preserve arbitrary-length integers.** C63 lines: input; objective, output count and assignment/history digests; test per reference+target [Q1, Q3, digest, exact synthetic runs or null] for Z/U/W; controls and criteria. No plaintext, keys or original transcriptions are included.

* C62: 7485 bytes, SHA-256 642236403229145edb6dc7f108f62f54e6f303fd0b621273b2c45ab480164992
  * Input, fit, assessment manifests: fe10f01bb555070d9dcbdc8904d3a54b947d10257b2351e1f4a764b7d835bb37, 845364a9d5dfe667eb2f0cc4f36f200b3b055f886c1626d3103f2dfcd6d634a9, 4cf7faee0a8d7c68bc7f932b91123111c0c99017562b7e0148fe50e97443d22c.
* C63: 78289 bytes, SHA-256 2e83b0fb0c72c8e8c3f01c90928803f4e9b79365ecbf4ce75dd10e49e6fc1b99
  * Input, fit, assessment manifests: c785065849bf4e381f837b885aeedeb952254bdf2c381570a83799df7470e21b, 009de86da18db0e51eba51c794aefb2b39d0cb7d339a5deb22ccd9f04015647e, aa685c519a4f31864d791050e4202f7da95a79f1896aeabf4716c4f30c42491c.
* Independent comparisons matched all six C62 branches, the 82 C63 fit histories and 123 score branches including self. Audit-manifest SHA-256: 27853fec72c9416680ba7462d2a0c53db3e71b02f09811fc4aa339ba630f0cc5 and b860f330a8c6a620d8c09e21821ad14946f5c9c102b11f4395e5324a350518b5.
