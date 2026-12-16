# C66-D and C66-X | A bound on every fixed alias table

**At order one, no assignment to the four reference models beats the manuscript baseline** on either held set in any of the 72 comparisons. This closes the many-to-one case left open by C64 specifically when alias shares use training frequencies plus one. It is a statement about costs, not evidence against a language.

## Tested question

Reuse C61's selection, models and scoring: an output letter a chosen for input j gets the external next-letter probability after the previous output letter (or the word-start row). Split this probability among the aliases of a in proportion to their own training counts plus one. Score the end of the word without splitting. Each run here is a single word. D, the comparator, models input units directly from the manuscript's odd-B training sections with the same smoothing. Negative base-two logs in units of 1/65536 bit round up separately for the reference and the alias share.

U contains previously unseen held spellings of length at least two that stay entirely within the selected inventory; W takes just the first instance of each. For each reference, the 18 manuscript inputs are three different transcriptions times three unit conventions (R, G, P) times two directions. The same manuscript is not 18 independent documents. One entry in the results is one letter assignment problem with up to 48 input species. No fitted mapping enters the proof.

## Argument for the bound

1. For one source row let the observation counts of nonterminal successors be c_j in descending count order. Let q'_j be the descending reference letter masses, with zeros appended, on common denominator Q. The sum of any k split probabilities is at most the sum of the k largest unsplit masses divided by Q. This holds even when two or more successors share a letter.
2. Pool adjacent blocks while their C/R ratios fail to decrease strictly, where C sums the counts and R sums the sorted masses. Assign the relaxed probability p*_j = c_j R/(C Q) in each final block. For any feasible p_j, the excess real cost over p* in natural units equals the sum of c_j (v_j - 1 - ln v_j) for v_j = p_j/p*_j, plus the sum over block ends k of (C/R - Cnext/Rnext) times the prefix slack (sum of q'_j - Q p_j through k). The latter identity is summation by parts; the last next-ratio is zero. Both terms are nonnegative. Using floors in the base term therefore gives C64's relaxed bound A.
3. Tighten the first term by bounding the total alias mass using just the assignments of the predecessor and successor. For a transition i to j it includes j's weight and, for distinct i and j on the same output, i's. With different outputs it excludes i. Clamp v toward one on a 1/1024 grid. The function v - 1 - ln v increases away from one. Use directed integer floors, a rational bracket for log2(e) checked in the replay and an upper grid endpoint of 16 when clamping very high ratios. Tighten the prefix slack at k by the sum of the positive shortfalls below q'_k within that block. Indeed, if d terms fall short, the remaining k-d terms have at most the largest k-d unsplit masses. These bounds require only unary and pair factors, never an independence assumption.
4. A constant, one array per variable and one matrix for each unordered pair sum to a valid lower bound at each assignment. Adding their **separate** minima gives a lower bound on all assignments. Each integer diffusion update shifts row minima to the unary term, then redistributes a common integer amount. Every assignment's total stays unchanged. Keep the best of the initial and all completed sweep bounds, without assuming monotonicity. For small systems the code enumerates every function before and after updates.

## Results and limits

* C66-D used eight sweeps. The lower bound exceeded D in 72/72 U comparisons and 71/72 W. The exception was the Italian source with IT P+ on W. An inconclusive lower bound is not a successful assignment.
* C66-X replayed the original factors and nine checkpoints for that comparison, then continued to 128 sweeps. The new gaps were +36,188,977 and +9,741,698 in integer units, or +0.03089 and +0.00941 bit per position on U and W. The bounds first exceeded D at sweeps 7 and 25 respectively. No conditional branch was needed. All 144 final inequalities are strict; the smallest observed certificate margin, for G with IT P+ on W, was +0.0007385 bit per position.
* None of the eight same-source artificial or four real-Copiale/reference comparisons was ruled out by the eight-sweep test. This is not a claim that those twelve have optimal solutions beating D. No conclusion transfers automatically to order three, different alias shares, other reference materials, a different transcription or an interpretation of the text.

## Sources

* M: [Promptuarium medicinae](https://www.uni-giessen.de/de/fbz/fb05/germanistik/absprache/sprachverwendung/gloning/ch/1483pm.htm), Magdeburg, 1483; Middle Low German. Use the Giessen-hosted transcription associated with the Seidensticker edition (1990) for personal, scholarly, noncommercial work only, keeping its header intact. HTML wrappers differ; the reader checks the complete preformatted block **including** the notice, then the lines and their original labels. There are 11,342 lines and 65,051 word positions on leaves 1–72. M is not Macer.
* G: [Grimmelshausen, Simplicissimus](https://hdl.handle.net/21.11113/4gssq.0), 1669, via the Borcherdt edition of 1921. [TextGrid TEI](https://textgridlab.org/1.0/tgcrud-public/rest/textgrid%3A4gssq.0/data); [record](https://textgridrep.de/browse/4gss0.0) under CC BY 4.0, TEI referring to CC BY 3.0. Count 751 paragraphs across six books, 190,608 word positions. Neither the edition nor the language is treated as contemporary with the manuscript.

Use normalized letter sequences and keep unusable words as null positions. The split is M leaves 1–36 / 37–54 / 55–72 and G books I–III / IV–V / VI. The three blocks have 32,187 / 16,504 / 16,360 and 92,845 / 59,483 / 38,280 positions. G's final block includes two null positions. Both readers pin the entire sequence per block and do not use the second and third blocks to select the reference model.


* [Three MS 408 transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw): arrange ZL3b-n.txt, structure/IT2a-n.txt and calendar/RF1b-er.txt under INPUTS. The three files are different readings of one manuscript. The P0 selection retains unambiguous lowercase words. R uses individual letters, G groups the specified compound symbols, and P additionally groups the listed recurrent suffix-like strings. Each is evaluated in the given and reversed order of units within a word; neither direction is asserted to be historical.

* L: [AlCorpus 0.4.0](https://zenodo.org/records/21065898), alcorpus_0.4.0/Avic_Canon_la.xml in the distribution ZIP; use Latin books I–III for the reference and V as a control.
* I: [Ingianni, Serapion](https://www.pluteus.it/wp-content/uploads/2013/10/serapione.pdf), Firenze BML Gaddiano 17. Retain the main font layer, PDF pp. 2–764; the normalized reader uses the first 125,000 positions as reference and positions after 200,000 for controls. See [scholarly use and attribution terms](https://www.pluteus.it/testi/); do not redistribute this edition.
* C: Use Stockholm University's [Copiale project](https://www.su.se/english/research/research-catalogue/research-projects/d/decipherment-of-historical-manuscripts/the-copiale-cipher): [cipher](https://www.su.se/download/18.4347052c19c47d1ff802df4/1771944422949/copiale-transcription%20%281%29.txt). Input byte lengths and digests are checked by the script. The separator convention is informed by the key figures in [Knight, Megyesi & Schaefer (2011)](https://aclanthology.org/W11-1202.pdf) and the positional checks in C53–C54. A role label does not disambiguate a symbol at every occurrence. Only the cipher file is used in this pair of tests.

## Verification

Use the same authorized inputs as in C61 outside the repository. CPython 3.12.16, NumPy 2.3.5, PyMuPDF 1.26.6 on Linux. From this directory, with the input paths in the named variables, run in Bash:

Expected replay files are plain JSON (one JSON value per line; sorted keys, ASCII escapes, no optional spaces, terminal LF). For a split trial, join the three **disjoint** test dictionaries by key, not by averaging their rows. The following helper reconstitutes the expected stdout without source data. Use Bash (not sh) for the process substitutions below.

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
a,b,c=[get('test'+str(i)) for i in range(1,4)]
assert len(a)+len(b)+len(c)==len(a|b|c)==84
emit(a|b|c)
emit(get('follow-input'))
emit(get('follow-test'))
PY
}
sha256sum -c SHA256SUMS

args=("$INPUTS" "$PROMPTUARIUM_HTML" "$TEXTGRID_TEI" "$ALCORPUS_ZIP" "$SERAPION_PDF" "$COPIALE")
python3 -I -B replay66.py "${args[@]}" | cmp <(expected 66) -
```

The four stdout lines are input/deterministic checks, per-reference+target analyses, follow-up input checks, and follow-up analyses. The C66-D rows in U,W order are [positions, D, A, constant, unary digest, pair digest, nine bounds, maximum, maximum>D, true synthetic-table cost or null]. The C66-X rows in U,W order are [D, 129 bounds, conditional paths or empty, final bound, final bound>D].

* Full tested stdout: 56,000 bytes; SHA-256 333a76cae991b569b8ba6445bdc66f6fbc242f38b7f8afe4cd606a2e0a74b833.
* C66-D input/score manifests: ef6cb52d78bb93d807985145c2a3653f41e377ee4d83a5a3c242fa2171417d16 / 5c975ef163722b5c7fc7c6a934f2cd08c72b75f226f5c4e5a1adfa740c5fea9d. Independent check: 304e10ef3680a36741abcd36e9271536e760904ed850ddb4423d0808e8860d17.
* C66-X input/score manifests: 57a817a308d748f8de8748ceb18e3f7a00e7b737e8ca382335ac3d30ff855233 / 23de6fc97b9aa72ecc5e98955cf57596a9dd4e2f07434db65b138a08d8580cf0. Independent check: fb5ec35c6de9e84372619806f2be359d9f39a46d6d191dddfe6caf0e7eb51ef5.
