# C75-E | Word order after fixing edge contacts

**No consistent gain once the terminal-to-initial contacts are held fixed.** This is a follow-up to C21-D and C72-Y, not a replication on fresh data. Rearranging individual symbols can disrupt words. Even rearranging intact words usually changes what meets at the boundary. Here those two effects are conditioned away. Admitting the edge changes again leads to a very different descriptive result.

| Primary G representation | Odd J, bits | Even J, bits | Odd O, bits | Even O, bits |
|---|---:|---:|---:|---:|
| ZL | -6.17 | -16.54 | +641.27 | +390.71 |
| IT | -27.54 | -13.73 | +1165.40 | +872.17 |
| RF | -9.13 | -28.82 | +1112.54 | +822.84 |

The six J comparisons have 325 to 704 runs whose likelihoods are not tied with uniform. More runs have positive than negative gain in each, but the **total** log gain is negative in each. O has large positive totals but at most 10 of 13 positive quires (best nominal sign tail 378/8192). The O and J reference distributions differ. Subtracting their scores does not estimate the information in one contact.

None of the 72 manuscript comparisons passes all criteria. The two German controls also fail the primary J check; only the M odd left component passes separately. The procedure is not sensitive enough to rule out order constraints, language or meaning. This is neither a translation nor proof of the manuscript's generative mechanism.

## Experiment

* Reuse the C63 targets MA, GA and ZL/IT/RF x R/G/P in the original direction with the recorded separator present. R counts single transcription letters; G groups the six prescribed multigraphs; P also groups the specified i/e families. These are alternate analyses of one manuscript. Train on odd B (bifolio number within quire) and assess on even B. For the German controls, use the old split in the third source segment, eight original words to a bundle before breaks, alternating groups of 256 original positions. Use held runs made of known units, length at least 16 and absent as whole runs from training. Keep repeated occurrences. No synthetic cipher, dictionary, rendered images or external score enters this predictor.
* Positions of words start at zero. Fix first and last; permute labelled interior words on odd positions only, then repeat separately on even positions. Omega contains every assignment. Sigma also fixes the full multiset of directed last-unit to first-unit contacts, with the separator between the two. In Sigma the unigram, bigram and trigram multisets including start/end conventions are identical to the original. Equal words at different positions remain labelled; their multiplicities cancel.
* Use the C63 direct predictor D, but without rounding intermediate probabilities. The base is add-one; histories of depths 1 to 3 interpolate the suffix estimate with weight 8. At a boundary a,b,separator,c,d use the Q3 terms predicting c and d. A one-unit neighbor takes its other unit from the separator or sequence end convention. No boundary touches two moving words. In Sigma all denominators and other numerators cancel. J uses both raw integer numerators; L and R use just the first or second. For O use both **probabilities**, not just the numerators, on Omega. Count with constrained subset recursion or permanent; no sampling.
* With assignment set A, weight W and observed order I, compute g = |A| W(I) / sum W, and floor 65536 log2(g) separately for each run. A comparison needs at least 100 non-unit ratios, total gain at least 8 bits, positive after dropping any one group, at least 12 nonzero groups, and inclusive positive sign upper tail <= 1/200. Group by Q or German original start index divided by 256, floored. The binomial reference assumes independent fair signs; exchangeability is not established. Primary: J under G in all three transcriptions and both parities. Do not add totals across parities, transcriptions or methods.

## Offline verification

Use CPython 3.12.16, standard library, no optimization flags, Bash, one CPU. Place authorized copies outside this directory, with INPUTS containing ZL3b-n.txt, structure/IT2a-n.txt and calendar/RF1b-er.txt; source copies as in the [pinned tree](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw). For M use the complete [Giessen Promptuarium medicinae HTML](https://www.uni-giessen.de/de/fbz/fb05/germanistik/absprache/sprachverwendung/gloning/ch/1483pm.htm) including its header (Seidensticker transcription; personal non-commercial research). The page wrapper varies: check the preformatted body, lines and sections. For G use the [TextGrid TEI](https://hdl.handle.net/21.11113/4gssq.0) of Grimmelshausen, Simplicissimus, from the Borcherdt edition; [metadata](https://textgridrep.de/browse/4gss0.0). See C56 for provenance and terms. Raw inputs and per-position assignments are not included.

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
python3 -I -B order75.py "$INPUTS" "$PROMPTUARIUM_HTML" "$TEXTGRID_TEI" | cmp - expected.jsonl
```

The four aggregate lines are: [toy counts, input by target]; replayed old D for Z/U/W; new scores; verification counts for small real runs. Each score target has odd and even rows [position digest, number with Omega>1, number with Sigma>1, sums of Omega and Sigma sizes, J/L/R/O]. Each method row gives [positive, zero, negative runs, gain, minimum after dropping a group, positive, zero, negative groups, upper numerator and denominator, pass]. Divide the two gain fields by 65536. Read large integers exactly. The arithmetic checks include 2,205 explicit toy assignments and 110 small real run checks against the complete probability product. The in-memory replay matched all 12,490 output bytes. An early acquisition adapter name collision stopped before the frozen run; the adapter binding alone was corrected.

Rule, input, replay, held and independent comparison manifests, respectively (SHA-256):

```
16b59e7f4ee4227c36a42230ecdac4e7c13535b0e428456fa046b4a7c1d85d56
7674ed6ded288e3b4c6d02a513238aab5c4f117b5a78ff7178b315dbb4a5e1de
3a6bfb0871fb387a077a93add627e42853048734969f18fefab1291267869f64
4d059088bcb971204c7e4ec09ea576f6c8eda41a7c39fd758a8114ffadb55695
fb440bdf3e3bb5539cbc215c4c04a7e47e9c95f5b9baf4b77536eace24e6b2c1
```

The independent calculation matched 22 position digests and all 88 score rows. Full score digest aef065cd8d4c609f43dd5c5dd23f7e53426072f945bba7af467ccc50cad433ac.
