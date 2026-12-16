# C72-Y | Recheck the matched-pair contrast by physical group

**The direct model consistently favors the recorded order.** On the primary comparison D favors it in all 13 quires in every manuscript condition. Neither external model shows a consistent advantage over D. This reuses the exact trained models and original–rearranged pairs of C68, after that run's outcomes were known. It is not a fresh prediction test or a reading of the text.

## Why regroup?

C68 pooled manuscript runs by B. In [IVTFF 1.7, p. 18](https://www.voynich.nu/data/previous/IVTFF_format_1_7.pdf#page=18), B means the bifolio number **within** a quire, while Q is the quire. Only three even B values occur here. The requirement of twelve nonzero groups was impossible. C68 is left unchanged. Before computing group scores here, the held pairs were checked for representation: all 72 manuscript pair sets contain 13 Q values and 23 different (Q,B) pairs. Use Q as primary and the latter as sensitivity only, without changing the original exposure, training split or thresholds. A bifolio does not become a separate sample of the underlying language.

## Contrast

C68 rearranges the blocks **between** occurrences of the same anchor by reversing block order, without reversing the content of each block. An anchor of one unit preserves unigram and bigram counts and both endpoints. At length two it preserves trigram counts as well. No pair seen on the training side is eligible. See C67/C68 for the full recipe, source links and usage conditions.

The contrast d is the cost under the order-three predictor on the rearranged sequence minus its cost on the original. Positive favors the original. Equal costs at order one and identical alias fees are checked. All C68 per-pair difference digests are reproduced before regrouping. M is a medical reference, G a German novel, and D is trained directly on the target inventory. Letter G inside a target tag instead denotes a unit convention.

Use nine series in this order: M, G, D, M−G, G−M, M−D, G−D, D−M, D−G. These are differences in order preference, **not** differences in the absolute cost of predicting a text.

1. Sum within groups. For a series, require at least 100 pairs, 100 changed four-unit windows, twelve nonzero groups, a positive total after removing any single group, an inclusive one-sided sign tail no greater than 1/200 and at least 0.05 bit per changed window. Zero groups do not enter the sign tail. The fair independent reversal of group signs is hypothetical; exchangeability in the historical material is unproven.
2. An external win requires a pass for the reference and its difference from the other reference. A strong win additionally requires its difference from D. For D, a strong result requires passes against both references as well as a pass of its own.
3. An ordinary external manuscript finding requires the correct external wins on all four constructed controls and G on historical Copiale, agreement on the winner across the three transcriptions and the C67 consistency rule on the symbol assignments (at least 10 matching and 80% of shared names in each pair). A strong manuscript finding also requires a strong G win on Copiale and in that case the strong test in each transcription. The three-transcription D results are diagnostics without an external key.

## Results

* **Length one, primary.** The artificial controls and historical Copiale satisfy the external criteria. G exceeds D's contrast on 34/35 pages of Copiale, by 1.295 bits per changed window overall. On MS 408, D's contrast is positive in every quire for all 36 conditions. Conditional on fair independent signs the inclusive tail is 1/8192 per condition; the corresponding count for (Q,B) is 23/23. In both groupings D passes its own test in 36/36 conditions, and the stronger test in 35/36. Against G in IT RN+ the sign counts are 11/13 (92/8192) and 17/23 (145499/8388608), missing the cutoff despite a positive total. The corresponding three-transcription summaries are 12/12 and 11/12.
* Neither external model beats D in total order preference in any of the 36 primary conditions. Across all three transcriptions G wins the ordinary external contrast in GN−, but the symbol agreement requirement fails. Final external findings: 0/12 configurations, under both groupings. This does not exclude other external systems.
* **Length two, supplemental.** D meets its own criterion in 28/36 conditions for both groupings. External calibration remains unavailable: only one Copiale pair survives, and one artificial set has fewer than 100 pairs. These are diagnostics, not a substitute for the primary result.

## Reading the ledgers

A manuscript tag concatenates transcription (ZL, IT or RF), unit convention (R, G or P), divider retained as an ordinary symbol or removed (N or O), direction within each run (+ or −), and anchor length (1 or 2). Keyed inputs contain [pair count, changed-window count, quire count, bifolio-group count, digest of ordered positions and group labels]. The score records contain [unchanged digest of raw difference triples, Q array, QB array]. The two control arrays use the same pages or artificial 256-word sections. Rows are [positive groups, zero groups, negative groups, total in 1/65536 bit, least total after one omission, upper numerator, denominator, pass].

The criteria keys concatenate anchor length and grouping (1 for Q, 2 for QB). Entries contain [ordinary calibration, strong calibration, external agreement records, direct diagnostics]. External records are [all three win, all three strongly win, symbol consistency, final ordinary, final strong]. Direct records are [all three pass, all three strongly pass].

## Offline verification

Use Bash, CPython 3.12.16, NumPy as for C67, one core, and the same authorized inputs outside this repository (three transcriptions under INPUTS plus M, G and the cipher as described in the earlier README). Set C67_DIR to the directory containing the two previously verified scripts from commit eb66f10. This test reuses them, rather than distributing the same code again. Run from this directory. Only checks and aggregate outputs leave memory.

```bash
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c SHA256SUMS
( cd "$C67_DIR"; sha256sum -c SHA256SUMS )
expected72 () {
  python3 -I -B - <<'PY'
import json,sys
from pathlib import Path
def get(tag):
    return json.loads(Path('summary72-'+tag+'.json').read_bytes())
def emit(x):
    print(json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':')))
for name in ['input','toys','replay']: emit(get(name))
out={}
for group in 'MGCZIR':
    data=get('score-'+group)
    assert not (out.keys() & data.keys())
    out.update(data)
assert len(out)==82
emit(out)
emit(get('criteria'))
PY
}
cat "$C67_DIR/core67.py" "$C67_DIR/pairs68.py" physical72.py |
  python3 -I -B - "$INPUTS" "$PROMPTUARIUM_HTML" "$TEXTGRID_TEI" "$COPIALE" |
  tail -n 5 | cmp <(expected72) -
```

The preceding nine lines reproduce C67/C68 (110,476 bytes; SHA-256 60191f5694fd407bbb145092488e5ae8e609c3066901bdd6a312fcbf7d36af36). Tested C72 lines: 87,598 bytes; SHA-256 15f7978447557a14079394c91867b1fc9528a36a66a0876071bd632b0a1af863. Combined score SHA-256 2199f4f9c29e75dce727281e56bd6f08e038ca05e6c2c8303d13f5c756a8e42e.

Input, frozen replay, and final manifests: 8827ff8389aacf9c6454091dd868be0e2c46c9ebd364d033b71137c193b65aa6, 2141022999cca54d8b3bafd3db3dfa3e930c16d727606c5a0d62b535e4b457aa, 14e7fc7b8e0775439a5bf45e1b77adf0075614650b7374ceee72ffaa4c320cff. Independent comparison: a86ee7472fd61c982d1b75f901852ccc50b9b8a4ab58cbe0f40980c9773eab76.
