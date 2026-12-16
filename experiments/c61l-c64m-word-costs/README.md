# C61-L / C64-M | What a short code can and cannot rule out

**An external reference never predicted the held manuscript better than the internal baseline.** For the single-letter, injective case under Q1, even searching every assignment cannot close the gap. For more general many-to-one assignments the first bound did not decide the question. Neither result identifies a language or a translation.

## Reading the comparison

1. C61 fits a mapping on the odd B sections of three readings of MS 408. Even B sections are reserved. R, G and P are three choices of units, + and - reverse within-word order relative to one another. Take the 48 most frequent training units at most. The mapping emits one of 26 letters per unit; aliases can share a letter. A deterministic search with 64 starts and 48 sweeps uses adjacent counts and an alias penalty, not the evaluation text. It is not an exact optimizer. The two German fits already used in C58 are not independent observations.
2. Use the outside source to predict the next letter or end given three preceding letters (Q3). Split its mass between aliases in proportion to training count plus one. D predicts the input units from the same manuscript's training section, with a reserved out-of-set symbol. Use the identical context lengths and smoothing, count the end position and round each negative log cost up separately in units of 1/65536 bit. This is an ideal cost conditional on the supplied test positions, not a transferable file compressor. Z is every held occurrence entirely in the selected inventory. U retains only length >= 2 and input spellings absent from training. W keeps one U occurrence per type.
3. On U and W require >= 100 items and the same winner by >= 0.05 bit/position over every other outside source. Record separately whether it also beats D by >= 0.02 on both. Require agreement of all three editions and stable assignments across each pair (>=10 equal and >=80% of shared inputs), plus passed controls. All eight one- or two-name artificial cases selected the correct reference, and wholly recovered at least 2,173/2,199 = 98.8% of W types by proportion. On Copiale with the published separator inventory supplied, the German novel G won against the other outside sources but lost to D by 0.079/0.089 bits on U/W. An external loss alone cannot reject even a real cipher.
4. For the manuscript, M led on 9 conditions, I on 4, G on 1; 4 had no margin winner. The best external Q3 still cost 2.405 to 3.283 bits/position more than D across all 18 inputs and both sets. None of the six joint conditions passed. These are results for fitted mappings, not a proof for all mappings.

## Separate Q1 bound

C64 does **not** replace the Q3 test. It asks what a perfect search could do under a shorter, one-unit history, without using the fits. For each input row, any allocation of a letter's probability to aliases with total share at most one is allowed. The k largest resulting nonterminal probabilities cannot sum to more than the k largest reference letter masses. Sort positive successor counts c and reference masses q separately. Pool adjacent blocks while their count/mass ratios increase, then assign p_i = c_i times block mass divided by block count. Prefix capacities hold; c_i/p_i decreases only at a tight capacity, a certificate of the relaxed maximum log likelihood. Round the resulting costs **down**, charge exact terminal cost and minimize over the preceding letter in each row. This lower bound A is below D for all 72 manuscript/reference pairs on U and W. That is **inconclusive**, not evidence for a mapping.

For an injective map also fix the diagonal, pair the remaining counts and masses by descending order, and require distinct predecessor assignments across rows. Check the minimum by an integer primal and dual assignment certificate. This relaxed lower bound J is above D on both U and W in all 24 R/reference pairs, by at least 77,451,574 and 51,477,254 integer cost units respectively. G/P have >26 units, so no injective map is applicable. Small exhaustive checks and the known synthetic mappings were used to check bound direction. The learned Q1 lengths and D also agree with these bounds and definitions.

## Sources

* M: [Promptuarium medicinae](https://www.uni-giessen.de/de/fbz/fb05/germanistik/absprache/sprachverwendung/gloning/ch/1483pm.htm), Magdeburg, 1483; Middle Low German. Use the Giessen-hosted transcription associated with the Seidensticker edition (1990) for personal, scholarly, noncommercial work only, keeping its header intact. HTML wrappers differ; the reader checks the complete preformatted block **including** the notice, then the lines and their original labels. There are 11,342 lines and 65,051 word positions on leaves 1–72. M is not Macer.
* G: [Grimmelshausen, Simplicissimus](https://hdl.handle.net/21.11113/4gssq.0), 1669, via the Borcherdt edition of 1921. [TextGrid TEI](https://textgridlab.org/1.0/tgcrud-public/rest/textgrid%3A4gssq.0/data); [record](https://textgridrep.de/browse/4gss0.0) under CC BY 4.0, TEI referring to CC BY 3.0. Count 751 paragraphs across six books, 190,608 word positions. Neither the edition nor the language is treated as contemporary with the manuscript.

Use normalized letter sequences and keep unusable words as null positions. The split is M leaves 1–36 / 37–54 / 55–72 and G books I–III / IV–V / VI. The three blocks have 32,187 / 16,504 / 16,360 and 92,845 / 59,483 / 38,280 positions. G's final block includes two null positions. Both readers pin the entire sequence per block and do not use the second and third blocks to select the reference model.


* [Three MS 408 transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw): arrange ZL3b-n.txt, structure/IT2a-n.txt and calendar/RF1b-er.txt under INPUTS. The three files are different readings of one manuscript. The P0 selection retains unambiguous lowercase words. R uses individual letters, G groups the specified compound symbols, and P additionally groups the listed recurrent suffix-like strings. Each is evaluated in the given and reversed order of units within a word; neither direction is asserted to be historical.

* L: [AlCorpus 0.4.0](https://zenodo.org/records/21065898), alcorpus_0.4.0/Avic_Canon_la.xml in the distribution ZIP; use Latin books I–III for the reference and V as a control.
* I: [Ingianni, Serapion](https://www.pluteus.it/wp-content/uploads/2013/10/serapione.pdf), Firenze BML Gaddiano 17. Retain the main font layer, PDF pp. 2–764; the normalized reader uses the first 125,000 positions as reference and positions after 200,000 for controls. See [scholarly use and attribution terms](https://www.pluteus.it/testi/); do not redistribute this edition.
* C: Use Stockholm University's [Copiale project](https://www.su.se/english/research/research-catalogue/research-projects/d/decipherment-of-historical-manuscripts/the-copiale-cipher): [cipher](https://www.su.se/download/18.4347052c19c47d1ff802df4/1771944422949/copiale-transcription%20%281%29.txt). Input byte lengths and digests are checked by the script. The separator convention is informed by the key figures in [Knight, Megyesi & Schaefer (2011)](https://aclanthology.org/W11-1202.pdf) and the positional checks in C53–C54. A role label does not disambiguate a symbol at every occurrence. Only the cipher file is used in this pair of tests.

## Offline verification

Run in this packet, with the cited lawfully obtained inputs outside the repository. CPython 3.12.16, NumPy 2.3.5, PyMuPDF 1.26.6 on Linux; no network, file edits or source export by the replay. The four C61 lines are input checks; fit objective, number of outputs and mapping/history digests; test rows per reference+target in Z/U/W order [Q1, Q3, sequence digest, wholly correct synthetic words or null]; and controls/criteria. The C64 lines are input and small checks, then Z/U/W rows [position count, D, A, J or null, synthetic true cost or null, A and J row digests]. The two scripts are standalone replays of the primary calculation.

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
args=("$INPUTS" "$PROMPTUARIUM_HTML" "$TEXTGRID_TEI" "$ALCORPUS_ZIP" "$SERAPION_PDF" "$COPIALE")
python3 -I -B replay61.py "${args[@]}" | cmp <(expected 61) -
python3 -I -B replay64.py "${args[@]}" | cmp <(expected 64) -
```

* C61: 76666 bytes, SHA-256 1c0e3b4a97872b93d9831f73bff03d95374e1b2db49cc9fee55dba2846f4ef94
  * Input, fit, assessment manifests: 5e346e88907622a80c96a9faa5737aaf47d0b354a8f2923dff55597a9b378508, 8032d559526212db319181c7a7c8f307186a64437bac398c054deed0d10040f0, c2eacf68e43fbe72888b60567d296040ec7dfebee85938715267ead3abbd970f.
* C64: 53099 bytes, SHA-256 c07e43f572b3a598dca428b49f668fba2bd7ab2fc6f7d88657cd26a159213973
  * Input, assessment manifests: 90014a875fcfa2ae1f00f5fde3fb6f9ed8a70cacb6a5247df97e22a5584ef1d2, ccfe29555f4be1e5d7a3a75d2ee3e7b14370e9b5b5c6c0268ed859d92c32477d.
* Separate implementations checked 108 fits and 135 evaluations in C61 and 2,268 test fields in C64. Comparison-manifest digests: fb74d491d6f7b57ba65054c3dc9ede2ae7647de0d59ceb7bd4b38b3ff451819d and 64a55a7f7fd4d634ceb970bfbc25ffcc45746dc4dbf4195ff0e34f1cf3b5751b. Their audit records are not replay inputs.
