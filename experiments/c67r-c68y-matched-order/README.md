# C67-R / C68-Y | External letter models with hidden separators

## C67: distinguish a better fit from actual predictive gain

C63 fitted 82 tables with two external references and 41 targets. Here we reconstruct those exact starts and use the refinement tested on Copiale in C65. No plaintext file or labels are inputs. The exercises share materials and are not independent replications on fresh manuscripts.

* A reference row is an eight-word run with a single separator symbol between words, keeping a final short run. M is a medical reference and G is a novel. For each reference fit to the same four artificial control systems (one or multiple possible names per letter including space), the historical Copiale transcription C, and 36 manuscript conditions. No table has access to the answer-side spellings during estimation.
* The original deterministic 64 restarts and 48 sweeps use adjacent counts and an alias penalty. The added eight alternating sweeps minimize the training cost using up to three preceding letters (Q3), including the end of a run. At an out-of-set input, stop and reset the history. Use the earliest alphabetical assignment vector among the minima at the nine checkpoints. The external letter probability is split over aliases in proportion to training count plus one. Each negative log is rounded up separately to units of 1/65536 bit. D is the same short-context estimator in the input symbols, trained on the target's own training section. Q1, using just one previous input, is an auxiliary check. This is not a compressor or an exact optimization over tables.
* Select up to 96 input species on training only. Z counts all held runs wholly in the inventory, U only runs of length at least 16 not seen in training and W only their first occurrences. The historical C split takes every third page, starting with pages 2 and 3 for training and testing respectively. On the manuscript, use odd B sections for training and even B for testing. N treats the transcribed divider as an ordinary input symbol; O discards it after tokenization. Both directions are evaluated within runs. R, G and P are three unit conventions. Artificial cases use the last source block, split by alternating 256-word sections.
* For both U and W require at least 100 runs and the same external winner by at least 0.05 bit/position over the alternative. Report separately whether this winner also beats D by 0.02 on both sets. Calibration requires the correct external winner for all four artificial controls with at least 80% correct symbol names, and G for C. To advance a manuscript condition, require all three transcriptions to clear both margins with the same winner, at least ten assignments agreeing across each pair and at least 80% agreement among their shared inputs. Transcriptions are not independent documents.

All four synthetic controls favored their own reference with 27/27 or 78/78 correct names. The two real Copiale fits exactly reproduced the C65 selected table and nine-step history digests. Over 615 held new runs (21,408 positions), G improved from 6.041 to 5.885 bits/position, ahead of M at 7.253 but still behind D at 5.004. **D beating an external model does not disprove a cipher.** The 78 changed fits all improved Q3 and worsened Q1 across Z, U and W. All 41 D rows stayed identical.

Of 36 manuscript conditions, 23 preferred M, 7 preferred G, and 6 had no sufficient external margin. Even the better external score cost 2.401 to 3.609 bits/position more than D on U and W. No condition met the gain test. A relative preference alone cannot identify a language.

## C68: compare with a rearrangement having exactly the same short counts

For each held run wholly within the selected inventory and at least 16 positions long, pick the most frequent substring P of length one (primary) or two (supplemental) occurring at least three times. At length two its letters must differ. Break ties lexicographically using the training ranks. Keep the head before the first P and tail after the last P. Reverse the **order** of all intervening blocks including empty blocks, not their contents. Keep P as their delimiter. No fallback is allowed if the rearrangement is identical, unavailable, or either run is in the training set.

Reapplying this transformation recovers the original. Check the endpoint units, counts of every contiguous piece of lengths one through |P|+1, and exact equality of Q1 costs for every retained pair. At |P|=2 even the padded three-unit event counts agree. Thus neither first-order counts nor alias charges explain the difference. The amount of change is the sum of the positive differences in the counts of padded four-unit windows, with three start units and one end unit. Keep even pairs with zero change.

For each reference and D, subtract original Q3 cost from rearranged cost. Also subtract one reference's difference from the other's, in both directions. Aggregate by manuscript B section, cipher page, or artificial 256-word section. Use a hypothetical fair sign reversal per group and omit ties from the binomial tail. This is a diagnostic, not a proof that real manuscript groups are exchangeable. Require at least 100 pairs, 100 changed four-unit windows, 12 nonzero groups, a positive total after deleting any one group, an inclusive upper tail at most 1/200, and a total of at least 0.05 bit per changed four-unit window. An external reference must pass on its own and against its competitor. As before, require all four correct artificial winners and G on C before considering the three-transcription agreement test. A supplemental success does not replace the primary criterion.


### What the paired test resolved and what it could not resolve

* At length one, all four artificial targets favor their own reference under both criteria; Copiale favors G. Of 615 eligible runs on the 35 held pages of C, 371 pairs change 2,356 four-unit windows. G favors the original by 1.818 bits per changed window, M by 0.611 and the direct model D by 0.522. Both G and the contrast G minus M favor the original on all 35 pages (inclusive tail 1/2^35). A reference can be sensitive to arrangement while still being worse than D on total cost, as C67 shows.
* **The manuscript test is underpowered by design.** At length one there are 1,512–1,772 pairs and 12,983–19,940 changes per condition. Nevertheless each of the 36 conditions has only three represented B labels. Even if every one votes for the original, the smallest possible sign tail is 1/8, and 12 nonzero groups are impossible. Neither the zero formal passes nor the zero external winners are evidence against serial dependence. D favors the original in all three groups in every condition (0.514–0.758 bits per changed window in aggregate); the ranges are −0.087 to 0.288 for M and −0.106 to 0.349 for G. Treat these as descriptions, not a new test.
* At length two, Copiale has only one retained pair with three changed windows, and one artificial target has only 98 pairs. Calibration fails. The manuscript has 1,034–1,608 pairs and 2,049–3,378 changed windows, but the same three-label limitation. Do not reinterpret those labels as independent physical units or make a post-hoc change to the registered test.

## Sources

* M: [Promptuarium medicinae](https://www.uni-giessen.de/de/fbz/fb05/germanistik/absprache/sprachverwendung/gloning/ch/1483pm.htm), Magdeburg, 1483; Middle Low German. Use the Giessen-hosted transcription associated with the Seidensticker edition (1990) for personal, scholarly, noncommercial work only, keeping its header intact. HTML wrappers differ; the reader checks the complete preformatted block **including** the notice, then the lines and their original labels. There are 11,342 lines and 65,051 word positions on leaves 1–72. M is not Macer.
* G: [Grimmelshausen, Simplicissimus](https://hdl.handle.net/21.11113/4gssq.0), 1669, via the Borcherdt edition of 1921. [TextGrid TEI](https://textgridlab.org/1.0/tgcrud-public/rest/textgrid%3A4gssq.0/data); [record](https://textgridrep.de/browse/4gss0.0) under CC BY 4.0, TEI referring to CC BY 3.0. Count 751 paragraphs across six books, 190,608 word positions. Neither the edition nor the language is treated as contemporary with the manuscript.

Use normalized letter sequences and keep unusable words as null positions. The split is M leaves 1–36 / 37–54 / 55–72 and G books I–III / IV–V / VI. The three blocks have 32,187 / 16,504 / 16,360 and 92,845 / 59,483 / 38,280 positions. G's final block includes two null positions. Both readers pin the entire sequence per block and do not use the second and third blocks to select the reference model.


* [Three MS 408 transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw): arrange ZL3b-n.txt, structure/IT2a-n.txt and calendar/RF1b-er.txt under INPUTS. The three files are different readings of one manuscript. The P0 selection retains unambiguous lowercase words. R uses individual letters, G groups the specified compound symbols, and P additionally groups the listed recurrent suffix-like strings. Each is evaluated in the given and reversed order of units within a run; neither direction is asserted to be historical.

Use Stockholm University's [Copiale project](https://www.su.se/english/research/research-catalogue/research-projects/d/decipherment-of-historical-manuscripts/the-copiale-cipher): [cipher](https://www.su.se/download/18.4347052c19c47d1ff802df4/1771944422949/copiale-transcription%20%281%29.txt). No deciphered text is used. Input byte lengths and digests are checked by the script. The separator convention is informed by the key figures in [Knight, Megyesi & Schaefer (2011)](https://aclanthology.org/W11-1202.pdf) and the positional checks in C53–C54. A role label does not disambiguate a symbol at every occurrence.




## Offline verification

Use the same authorized input paths as in C63, outside the repository. Tested with CPython 3.12.16 under Linux. Feed the two script parts to **one** interpreter so that only digests, checks and aggregate counts leave memory. The nine lines are C67 input checks; fit summaries; test scores; criteria; then C68 input checks, synthetic checks, replay digests, contrast scores and criteria.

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
emit(get('fit'))
a,b=get('test1'),get('test2')
assert not a.keys() & b.keys()
emit(a|b)
emit(get('criteria'))
stem='summary68-'
for name in ('input','toys','replay','score','criteria'): emit(get(name))
PY
}
sha256sum -c SHA256SUMS

args=("$INPUTS" "$PROMPTUARIUM_HTML" "$TEXTGRID_TEI" "$COPIALE")
cat core67.py pairs68.py | python3 -I -B - "${args[@]}" | cmp <(expected 67) -
```

* C67 assessment rows are in Z/U/W order: Q1, Q3, ordered cost digest, number of entirely correct artificial runs (null outside controls). The fit rows contain cost, number of distinct output letters, mapping digest and history digest. Input/fit/score manifests: f1d617b29c4280acd6e7c553705c374090f5a5f5feda2d11149ebc19d31262a4 / 8968da0f15b9fa77e6d2b79d5a5bd06f5e3ce68d0be2c7b2c720bdd1807d5857 / 434cf5e358b2394f80553802b06a45aea98766a4687ec72fac1db682dd9dff9f. Independent comparison: 7a73f95b504060acc1b57104df0530896f6ac538fbe664b330603566e850ffee.
* C68 input keys end in 1 or 2 for the length of P. Values are [base run count, retained pair count, changed four-unit windows, ordered input digest]. A contrast record contains [ordered difference digest, five rows, external winner or null]. Each row in the order M, G, D, M-G, G-M contains [positive groups, zero groups, negative groups, signed total in 1/65536 bits, minimum leave-one-group-out total, upper numerator, denominator, pass]. Input/replay/score manifests: 8e684041440442f19f39456df2c4fb5a1f8f812c1ae24778a7bbbf2276a71309 / 62e29c53ac38eed2e4fbda5cbd82f40c5bd327a9318a972ae038305b3ccf7289 / f6b5bbd3cdcf66d201e307253187a1f79fdfc956adce9ded84f9695888513237. Independent comparison: 60420b16ba1cff5faab15e1886a8bcc00c57a09931465070638dc388df34fbab.
* Full verified stdout: 110,476 bytes, SHA-256 60191f5694fd407bbb145092488e5ae8e609c3066901bdd6a312fcbf7d36af36. No full texts, individual predictions or symbol mappings are needed from this repository.
