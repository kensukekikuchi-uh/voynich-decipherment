# C70-A and C70-B | Can arbitrary alias probabilities rescue a first-order mapping?

**No, for the four fixed references and tested selection.** Even with a choice of alias probabilities fitted to the exact answers, every fixed letter mapping is strictly more expensive than the direct manuscript model in all 72 conditions, both counting all eligible occurrences and counting only the first of each spelling. This is stronger than C66, which fixed alias shares from the training data. It is not an exclusion of natural language, or a translation.

## Scope

Use C61's letter inventories, sampling, direction, and word boundaries. The previous assigned letter (or the word start) selects the external reference row and predicts a letter or an end marker. An input symbol j always maps to one letter t_j but many symbols can map to the same letter. Its next-symbol probability is the reference probability of t_j times a constant p_j, with p_j nonnegative and the sum of p_j over aliases of each letter at most one. End markers are not split. D models input units directly from the odd-B training sections of the same transcription. Quantities in the ledgers are in 1/65536 bit, counted across all positions including word ends.

U contains previously unseen held spellings of length at least two that stay entirely within the selected inventory; W takes just the first instance of each. For each reference, the 18 manuscript inputs are three different transcriptions times three unit conventions (R, G, P) times two directions. The same manuscript is not 18 independent documents. One entry in the results is one letter assignment problem with up to 48 input species. No fitted mapping enters the proof.

## Fitting arbitrary real probabilities without searching a continuum

Fix any table t and let w_j count observations of symbol j, excluding word ends, in the answers themselves. The alias term alone is minimized by setting p_j to w_j divided by the total observed weight of the symbols with output t_j. A zero-mass class contributes nothing. Giving an observed symbol zero probability has infinite cost. To see optimality, normalize any proposed subprobabilities within a class. This can only decrease the cost. The remaining gap from the empirical proportions equals the class weight times a nonnegative KL divergence. Keep zero-count symbols in the domain. Allow the table and p to vary between the two tests U and W, not between words, positions or contexts within a test.

The external quantity bounded below is the **unrounded** negative log probability. We round each baseline D term **up**, so a strict certificate also excludes beating the unrounded D. All components of the external lower bound, including the end marker, are rounded down.

## Argument for the bound

1. For one source row let the observation counts of nonterminal successors be c_j in descending count order. Let q'_j be the descending reference letter masses, with zeros appended, on common denominator Q. The sum of any k split probabilities is at most the sum of the k largest unsplit masses divided by Q. This holds even when two or more successors share a letter.
2. Pool adjacent blocks while their C/R ratios fail to decrease strictly, where C sums the counts and R sums the sorted masses. Assign the relaxed probability p*_j = c_j R/(C Q) in each final block. For any feasible p_j, the excess real cost over p* in natural units equals the sum of c_j (v_j - 1 - ln v_j) for v_j = p_j/p*_j, plus the sum over block ends k of (C/R - Cnext/Rnext) times the prefix slack (sum of q'_j - Q p_j through k). The latter identity is summation by parts; the last next-ratio is zero. Both terms are nonnegative. Using floors in the base term therefore gives C64's relaxed bound A.
3. Tighten the first term by bounding the total alias mass using just the assignments of the predecessor and successor. For a transition i to j it includes j's weight and, for distinct i and j on the same output, i's. With different outputs it excludes i. Clamp v toward one on a 1/1024 grid. The function v - 1 - ln v increases away from one. Use directed integer floors, a rational bracket for log2(e) checked in the replay and an upper grid endpoint of 16 when clamping very high ratios. Tighten the prefix slack at k by the sum of the positive shortfalls below q'_k within that block. Indeed, if d terms fall short, the remaining k-d terms have at most the largest k-d unsplit masses. These bounds require only unary and pair factors, never an independence assumption.
4. A constant, one array per variable and one matrix for each unordered pair sum to a valid lower bound at each assignment. Adding their **separate** minima gives a lower bound on all assignments. Each integer diffusion update shifts row minima to the unary term, then redistributes a common integer amount. Every assignment's total stays unchanged. Keep the best of the initial and all completed sweep bounds, without assuming monotonicity. For small systems the code enumerates every function before and after updates.

## Resolving the last condition

In C70-A compute eight diffusion sweeps and keep the best of nine checkpoints. For a manuscript comparison not yet settled, continue from the same initial factors to a total of 128 sweeps. The bound exceeded D in 72/72 U and 71/72 W comparisons. On W for I with IT P+ it was 3,294,776,362 versus D = 3,300,541,381 after the extended check. A lower bound below D does not exhibit a table.

C70-B replays the 129 checkpoints, then partitions this condition by the output of the most frequent input symbol (ties by training rank). In each branch, reconstruct the factors with the tighter alias-mass interval for the fixed assignments. Add to the lower endpoint their weights assigned to the successor letter, and subtract from the upper endpoint their weights assigned elsewhere. Skip the predecessor and successor because they have already been handled. Absorb the fixed unary into the constant and each incident matrix into the corresponding remaining unary. Take the minimum of the child bounds for the partition, retaining the parent if stronger. The code includes a second partition and extended sweeps only if needed, with both paths exercised on small systems.

* All 26 branches exceeded D within eight sweeps. The partition covers exactly 26^32 functions. The combined lower bound was 3,411,594,081 for 15,802 positions. The improvement over the old lower bound was 116,817,719 integer units. The certified margin over D is **at least 0.1072 bit per position**.
* The smallest of the final 144 certificate margins is +0.01237 bit per position on W with I and ZL P+. These are lower bounds, not exact differences at the unknown optimum.
* The artificial and Copiale trials are shown separately to audit the procedure. Values under the known artificial tables are upper bounds, with upward rounding, not claims of optimality. No conclusion is implied for context-dependent alias probabilities, for longer context, different word boundaries, other sources or historical meaning.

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
emit(get('toys'))
a,b=[get('test'+str(i)) for i in range(1,3)]
assert len(a)+len(b)==len(a|b)==84
emit(a|b)
emit(get('follow-input'))
emit(get('follow-test'))
PY
}
sha256sum -c SHA256SUMS

args=("$INPUTS" "$PROMPTUARIUM_HTML" "$TEXTGRID_TEI" "$ALCORPUS_ZIP" "$SERAPION_PDF" "$COPIALE")
cat core70.py follow70.py | python3 -I -B - "${args[@]}" | cmp <(expected 70) -
```

The five lines are input checks, synthetic checks, the C70-A table, the C70-B input checks and the C70-B result. Treat integers as arbitrary precision. In particular the completion count is not a floating-point number.

* A rows in U,W order: [position count, D, rowwise bound A, constant, unary digest, pair digest, ordered history digest, best of the first nine checkpoints, best of all checkpoints, first index of best, best > D, known artificial upper bound or null].
* B result: [effective root bound, bound > D, covered functions, node records]. Each node: [branch indices, constant, unary digest, pair digest, history digest, best of first nine checkpoints, best before using children, first best index, effective bound]. Branch indices enumerate the assumed alternatives, not a recovered key.
* Full verified stdout: 58,184 bytes, SHA-256 17b2e1fe0d5550018692d14c4353d971e1b14c275b479fbd0afbb628471850d0.
* A pre/score manifests: cb2824ddd9dde9f4bc89768fbf7ed6df9385255c808e018952549520e413123f / e8b8003efffa7a8dfc07197071aee6d3f19ae0fd9b2dddf9bd0b150387aae827. Independent check: 680e1a9ab1dc9b7a240037e79d4cacc342c8e9998df815c7a4a3da932e8978b5.
* B pre/score manifests: 3025d327cd5ca0a6a45d3eafa72a01b046817758030aa4e25856babeb9efc22c / 0b651e487e4e09c4035a251e75d97869f3b4bdd67593184ed433f0f0e11d2001. Independent check: 5d4f2791d39cbbb88c4c849ec7e3ec928d8ad4588c86ea49c64aeb36800d1b4b.
