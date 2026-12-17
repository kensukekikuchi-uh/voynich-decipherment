# C118-P | Can a learned prefix–suffix lexicon restore missing letters?

**On all six splits, a character model without either dictionary made the most correct predictions on unseen spellings.** Giving priority to a learned combination of prefixes and suffixes cost 32–53 correct completions per split (1.11–1.72 percentage points), even though it beat priority for the entire training vocabulary. This tests a particular prediction rule, not the existence of morphology.

## Registered question

[C116](../c116-construction/) constructs in-sample dictionaries that cover the recorded pure groups while allowing some lost separators. Here we start over: can a dictionary learned on other leaves choose between plausible completions? The new rule inherits only the per-role limit of 156. It does not reuse C116's dictionary search, allow empty pieces, or try to split a group into multiple tokens.

Use the pure W groups from [C107](../c107-budgets/), with input provenance and transcription conventions as there. The number after ZL, IT or RF is the **training** folio parity: 0 even, 1 odd. Recto and verso stay together. Test on every pure occurrence of length n≥4 on the other parity. Hide two letters starting at zero-based position floor((n−2)/2). The model receives only training counts and a sorted list of distinct (left remainder, right remainder) queries, never the test order, a known/novel flag or the masked values. A dummy replacement by aa or by zz must preserve the visible inputs. Novelty means the whole spelling never occurred in the pure training data for that split.

* V: score all 676 lowercase pairs by the product of order-three conditional probabilities of the completed word. Start each training and test word with three start markers and predict all letters plus one end marker. The next-symbol probability is (context-and-next count + 1) / (context count + 27). Use integer cross products, with alphabetical order on ties. Only the two replacements and at most three following factors differ within a query.
* L: prefer completions found anywhere in the training lexicon, otherwise use V. Within either class use V.
* D: same priority scheme as L, but using a constructed vocabulary. Take the 156 most frequent training types U, then remove them from the pool used to learn pieces. Rank each proper nonempty prefix and suffix by the number of remaining **different** types supporting it. Keep at most 156 in each role. Break all selection ties alphabetically. Take the union of U and the prefix–suffix product. No test counts enter this ranking.

## One prediction per query, scored on occurrences

The first four numeric columns concern unseen words only. The next two partition the D minus V difference on those same words by whether the true word would have been available in D. That distinction is diagnostic: it is **not known at prediction time**. The last column uses all test words, including ones seen in training.

| Split | Unseen | V hits | D hits | L hits | D−V inside D | D−V outside D | D−V all |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZL0 | 2433 | 767 | 734 | 649 | +19 | -52 | -62 |
| ZL1 | 2551 | 824 | 790 | 697 | +27 | -61 | -92 |
| IT0 | 2784 | 866 | 828 | 737 | +26 | -64 | -60 |
| IT1 | 2980 | 898 | 849 | 765 | +31 | -80 | -113 |
| RF0 | 2880 | 872 | 840 | 748 | +31 | -63 | -59 |
| RF1 | 3078 | 963 | 910 | 800 | +31 | -84 | -87 |

Every split had at least 300 unseen occurrences. On these, D had to gain at least one percentage point over V, beat L, remain ahead of V after removing any one folio and pass a nominal one-sided folio sign tail of 1/200. Only the denominator and D versus L requirements held. The sign tail is the exact fair-sign upper count on nonzero folio differences, divided by two to the number of such folios. Folios are not assumed to be historically exchangeable. Splits and transcriptions reuse one manuscript. Known edges and length are strong hints; this is not recovery from an unmarked gap, a reading of an original glyph or a translation.

## Replay

Use the three local IVTFF inputs and environment of C107. Its sibling necessary.py is pinned by SHA-256; this script only imports its parsing and inventory routines. In this directory:

```sh
sha256sum -c SHA256SUMS
python3 -I -B restore.py --toys
python3 -I -B restore.py --aggregates
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B restore.py "$IVTFF_DIR"
```

The toys compare all 676 alternatives in 72 queries with a full rational probability calculation, including tied and empty cases. The primary and independent programs each regenerated the query inventory and all predictions before scoring, and all three signed records matched byte for byte. The combined offline program was checked in memory on the toys and stored arithmetic; the real runs used the same verified input bytes in memory, not new disk copies. Assertions must stay enabled.

expected.jsonl has three compact, sorted-key ASCII JSON records with LF:

1. C107 inventory digest, then per split: training occurrences/types, test occurrences/folios, query count, and digests of training counts, ordered visible inputs and sorted unique queries.
2. Sizes U/P/S/D and novel capacity |D minus L|; digests for the four dictionaries, positive context counts and all predictions (including the number of available candidates).
3. Results on all, unseen, seen, unseen inside D, unseen outside D. Each row gives occurrences, types, truth inside D, any D option, any L option, V/D/L hits, and directional single-winner counts D versus V then D versus L. Next come the folio and position digests, the five checks above in order, and [nonzero folios, positive folios, upper numerator, denominator, minimum gain after one removal].

No original words, individual predictions or dictionaries are packaged.
