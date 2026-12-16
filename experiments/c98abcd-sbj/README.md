# C98 | A printed alignment is not a fixed reading

**One example has a comparatively good positional fit if two spelling variants are admitted, but no exact fixed code in the tested family fits the whole example.** Some fits exist if the same anchor is allowed multiple spellings and an ordinary Chinese character can emit at least 14 Roman letters. These are constraints on strings, not translations.

## Source and limitations

J. Stolfi, [author-hosted PDF with 2026-02-10 in the filename](https://www.ic.unicamp.br/~stolfi/EXPORT/projects/papers/voynich/2026-02-10-sps-is-sbj.pdf), §§4.1, 5, 6, Figures 6–7, 1,853,132 bytes, SHA-256 0bc5c02e427307514eaa049f7f264869ae85f20827eb719fbc847ddac5fa5160. This identifies a file, not publication status. The example pairs the starred paragraph starting at f105v.32 with one Chinese entry. We test what is printed. The author proposes an **approximate** correspondence. The exact model below is a falsifiable strengthening, not a quotation or a test of the entire historic claim. The example, variants, gaps and possible omissions were already known. There are no held-out predictions.

The §5 base is [Notes](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/work/Notes/). During the metadata check, 076/report/report_076.html was available (SHA-256 f7a93e330cba8d832eb162f241f4f4ea62c10530e8b2e5d43c86638ef47eb2b9). The four exact 077/res names starps-fu.ivt, starps-gd.ivt, starps-fu.ivp and starps-gd.ivp and 077/in/bencao-fu.utf returned 404. Those links were not found in the corresponding directory listings. A later directory check stopped on a rate limit. This does not establish permanent unavailability. No alternate edition was silently substituted. The full-corpus analysis has **not** been reproduced.

## B1. Two presentations in the same PDF

Read the eight Figure 7 rows, discard spaces, lowercase the alphabetic EVA printing codes without treating digraphs as one symbol, and count Han characters excluding punctuation. Include the heading. An independent extraction agreed on the full two string digests.

| Quantity | §4.1 prose | Figure 7 |
|---|---:|---:|
| EVA printing codes | 361 | 361 |
| daiin / including dair and laiin | 5 / 8 | 5 / 8 |
| Han characters | 92 | 89 |
| 主 | 7 | 7 |
| 主治 / 主下 / 主 followed by 杀 | 6 / 1 / implied 0 | 5 / 1 / 1 |

Figure 6 contains 7, 5 and 8 marker bands, independently measured in its three 1100 × 70 embedded images. Group horizontal runs of columns with at least five pixels whose RGB maximum minus minimum is at least 50, and repeat with 120. Band centers agree between thresholds. An affine fit from each Figure 7 series to its own Figure 6 row gives minimum maximum errors of 8.41, 1.07 and 1.64 pixels respectively (the first would be 10.09 including punctuation). Differences could reflect a different text, counting convention or layout; this does not identify their cause.

## B2. How selective is the fit?

For seven Han markers and eight variant-inclusive EVA markers, retain seven EVA markers in order. For five narrow EVA markers retain five of the seven Han markers. Minimize the worst residual over a free nonnegative scale and translation, reselecting the subset on **every** permutation. For scale the finite candidates include zero and the slopes between points; the best translation centers the residual range. This differs from the author's fixed-mean normalization. Repeat on actual Figure 6 band centers, then also hold their scale at one.

| Input | Seven of eight, at least as good | Narrow five, at least as good | Seven of eight, first gap fixed | Narrow five, first gap fixed |
|---|---:|---:|---:|---:|
| Figure 7 text | 4 / 720 | 100 / 720 | 4 / 120 | 78 / 120 |
| Figure 6 marks | 2 / 720 | 59 / 720 | 2 / 120 | 48 / 120 |
| Figure 6 marks, scale 1 | 2 / 720 | 38 / 720 | 2 / 120 | 38 / 120 |

The comparison permutes the six indexed Han inter-marker gaps while keeping both endpoints and the multiset of gaps. The first-gap-fixed version permutes only the last five. The broader text fit drops the **second** EVA marker. These ranks are not discovery probabilities, independent replications, or corrections for choosing the longest example or spellings. Treat the distributions as conditional sensitivity checks.

## C and D. The rest of the string also has to fit

Consider only monotone concatenation covering the entire EVA string. Omission code 0 uses the printed 89 characters, 1 skips the four attribute characters at zero-based positions 3–6, and 2 additionally skips the last three. Select the following anchors:

- A: every 主 as one character.
- B: only the five occurrences of 主治. Other 主 characters remain ordinary.
- C: those five compounds plus each remaining 主 individually.
- D: all seven 主 characters together with their respective following character.

S allows only daiin. V allows all three spellings. Extra EVA hits need not be anchors. For any assignment of anchors, each ordinary Han character must emit a fixed nonempty string; different characters may have identical, overlapping or prefix-related outputs. No word or phonological assumptions are used.

**Endpoint screen.** Any gap with u ordinary characters must have at least u Roman letters; an empty gap must be empty on both sides. Two nonempty gaps starting with the same character must start with the same Roman letter, and likewise at the end. For A/S, five hits cannot cover seven anchors. For A/V, all eight choices pass the length and final checks but none pass the initial check, even with the omissions. At least three initial observations disagree with their per-character modes. For compounds the endpoint test alone leaves many choices (e.g. 51/56 in B/V).

**Exact test.** For any ordinary character repeated across or within gaps, consider all substrings that can occur enough times without overlapping in every required gap. For a proposed width cap, use forward and backward reachability, relaxing equality only to prune unsupported candidates. Branch on remaining values until empty or singleton. Verify each feasible assignment by reconstructing all gaps and checking every occurrence, including singletons. Feasibility is monotone in the width cap. Search the integer interval from the worst gap's rounded-up letters per ordinary character to the maximum possible width leaving at least one letter for every other character.

| Allowed anchor aliases | No omissions | Four omitted | Four plus three omitted |
|---|---:|---:|---:|
| B/V: feasible anchor selections out of 56; least cap | 1; 15 | 5; 14 | 5; 14 |
| D/V: feasible out of 8; least cap | 0 | 1; 16 | 1; 16 |
| All remaining cases | 0 | 0 | 0 |

**Require identical anchor units to have identical outputs too: zero feasible in all 24 conditions.** The 13 relaxed selections across conditions do not count distinct dictionaries, independent pieces of evidence or linguistic readings. In particular, good geometric placement of dots does not decide whether a particular sequence of letters means one character or a compound.

## Offline reproduction

Use the authorized pinned PDF; Python 3.12 with PyMuPDF 1.26.6 and assertions on. Bash in this folder; no network or intended writes.

```bash
set -o pipefail
sha256sum -c SHA256SUMS
python3 -I -B fig98.py "$PDF" | cmp - figure.json
python3 -I -B geometry.py | cmp - geometry.json
python3 -I -B exact98.py "$PDF" | cmp - exact.jsonl
```

The figure output records extraction signatures, marker coordinates and reduced affine-fit fractions, not page images or texts. In geometry.json, T is Figure 7, P and P1 are twice the horizontal pixel centers in Figure 6. Within a series: broader and narrower results, then joint counts. Each result reports reduced loss, omitted zero-based indices (all ties), numbers strictly better and tied for both permutation sets, then a digest of all permuted minima.

The three lines in exact.jsonl are the endpoint test, length-only test and full test. The last row per branch contains [combinations, feasible, least cap, number at that cap, feasible if equal anchors share a spelling, corresponding least cap and multiplicity, row digest]. Missing minima are −1. All row digests use compact sorted ASCII JSON with LF.

The staged work cross-checked a web text layer against a direct PDF extraction; the independent implementation used the pinned PDF. The offline wrapper checks the same two string signatures before testing. It was compiled and the geometry and full fitting calculations were rerun from the previous inputs. This is not a claim to have repeated the complete file-based workflow. Source texts, inferred tables and row-level mappings are not distributed.

SHA-256 records: initial access manifest; B1 rule, result and independent comparison; B2 rule, results and comparison; C rule, result and comparison; D rule, length and exact results and comparison.
```
325113fe374c7a3d60861747b97d67c11a7d3e53ed3464c02fc7b2d99eadb792
843d170c9c97a0ca330951c3baa97fad513a0cfeedcd2526778c7b0c48378185
5e4ba2a45921a026f2f2ad31e1ac2b52036f12697d8660590885729f6c2f4788
b7e30cf4146a72be6dc7f153b4bc39eab01258ba7c9198cac27dfc5470a459e5
ef739b0be1aaba443925a3f8bf6767c0fac359ba1e794df1ce73447fbba9992e
15a00a65fc9faa4016cb3a4fbea9b83e7ad11a6c5fc60be86370a49a98b27dcc
3436865c968ff7700617e2e9dbf09d02e2e2eaaf870facaebed2cf98c16ac57b
d49743a9d39da99337b69031cd384215f96c1076696d687cecd3918f3bccf018
37a1ceacf4f1fcdc65271c5e1e5278bed48b59ade99d463aedc71f1fc368246d
f26b2cb6bec7eb3f0fd17c5b92b9509b924bbe500f777e4c8a5710ff65088490
997cf6f2f55ed3dcc6511d06edec7a23c923e29c37873f61ec55c423e2f37693
d54e96527da9bcc5037837c597419bdbfd225976b8297dc783925112c6e47ee2
2d3e2b217cbae3261d8b6907894b602481f1fd7b62c2a8d70d1123db4fe99c3e
1b3b2421e1b504ab53f057c6c86a15eed8d31e6da89c8bdb8c4494e3e173a775
```
