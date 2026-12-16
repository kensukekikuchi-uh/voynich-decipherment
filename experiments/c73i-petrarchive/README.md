# C73-I | Does the Latin abbreviation rule generalize to another work?

**It failed the registered two-direction test.** The same source-only rule H correctly changed 248 of the 314 forms needing a change in one direction, but also broke 66 already-correct forms. In the opposite direction it corrected 46 and broke 44. Net gain was only two occurrences in that direction. Most importantly the earlier, simpler choice S produced identical position-level correctness scores throughout. Neither directional effect is evidence of reading MS 408.

## Sample and limitations

The [Petrarchive project](https://dcl.luddy.indiana.edu/petrarchive/technical.php) publishes the diplomatic and edited forms of Petrarch's *Rerum vulgarium fragmenta* in TEI (project credit: Petrarchive, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); the repository's Boilerplate license is distinct). [Pinned text files](https://github.com/Petrarchive/The-Petrarchive/tree/33f846bd41680278ef613a0bca36d5b924d02ca3/content) from the same fourteenth-century Italian manuscript, BAV Vat. lat. 3195. No photos, lines of poetry, spelling lists, example readings or correspondence tables are distributed here. Editorial expansions, not physical letters or modernized spellings, supply the reference.

M and P denote catalogue **regions** associated with Malpaghini and Francesco Petrarca, not verified attributions of each word to a person. [BAV catalogue](https://spotlight.vatlib.it/overview/catalog/Vat_lat_3195): 1r-38v and 53r-62r (M), 38v-49r and 62r-72v (P). Attribution used the indexed catalogue entry; the direct catalogue fetch failed and its raw HTML was not verified. Mixed boundary faces and earlier inspected samples were excluded before sampling. No examination of the original ink or independent assessment of scribal identity was made.

* The fixed source tree contained 56 and 29 eligible XML files. The structural check sampled 16 per region, in prespecified order (selection receipt b89cd339d198805a83c6226af200aade1afcd097eea265ca9295b8cbc28d9266). It counted 593 and 1,347 direct abbreviation-expansion structures. These are **not** the number of evaluated words. A preliminary stop arose from comparing document declarations against an unreferenced entity file. Only actual XML bindings, subject to [first-declaration semantics](https://www.w3.org/TR/xml/#sec-entity-decl), were then considered: no sampled text invoked that file. No external resources were resolved.
* Two P files, c046r.xml (page marker mismatch) and c069v-c070r.xml (empty or unassigned line issue), were excluded before scoring, without replacement. An initial program then halted during position intake: not all page markers had an xml:id. A registered clarification before prediction allowed an unambiguous n attribute too, requiring agreement when both resolve. The earlier identifier-only assumption would affect 11 M and 7 P files. Ill-formed or conflicting markers are not guessed from a filename.
* The remaining M/P material has 16/14 files, 23/19 faces, 1,277/1,043 admitted verse lines. A uses lowercased Unicode NFD letters, marks and private-use characters; B uses non-whitespace runs. Under A, 7,779/5,980 slots survived and 719/543 were invalid. Only plain, directly paired, sufficiently certain choices contribute expansions. Original-vs-normalized choices keep the original. Opaque elements, unclear spellings, and the rest of a contiguous slot touching one are excluded. Counts are conditional on these rules.

## Outcomes

MP: train on M, evaluate P. PM reverses this. XY trains on the even-indexed files of each region and evaluates the odd ones (zero-based). Only A MP and A PM are primary. X is a necessary change among held occurrences with an unseen source spelling. Correct and wrong count **changes**; damaged is the subset of wrong changes to previously correct sources. Net is correct minus damaged. A wrong-to-wrong change leaves net unchanged.

| Mode | Unseen | X | Correct | Wrong | Damaged | Net | Worst net after dropping one file |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| AMP | 2047 | 314 | 248 | 109 | 66 | 182 | 143 |
| APM | 2183 | 75 | 46 | 66 | 44 | 2 | -4 |
| AXY | 1568 | 140 | 113 | 62 | 45 | 68 | 53 |
| BMP | 2469 | 397 | 274 | 118 | 68 | 206 | 158 |
| BPM | 2835 | 102 | 62 | 70 | 45 | 17 | 9 |
| BXY | 1921 | 161 | 121 | 69 | 47 | 74 | 58 |

The source-only procedure is unchanged from C71-B and C76-U. It searches for a one-unit fragment and a 1-4-unit replacement that share exact left/right spelling frames with at least three surrounding units. The old S registration and unique-site requirement stay fixed. H selects by smallest upper hypergeometric tail of frame overlap, without treating that tail as a calibrated significance level. No source markup flags, held reference expansions or scribal labels are sent to the predictor. H makes 357 and 112 changes in the primary directions. Among necessary changes, it left 23 and 7 unchanged and made 43 and 22 incorrect replacements. Leaving **all** unseen forms unchanged would score 1,733/2,047 and 2,108/2,183; H scores 1,915/2,047 and 2,110/2,183 respectively. The frequency-only choice F loses 66 and 44 net. S, raw overlap M and H match in all six score ledgers, not necessarily as strings.

For each replacement rule the base test requires at least 30 correct changes, at least as many correct changes as wrong, recovery of at least 5% of X, strict net improvement over S, positive net gain after dropping any single file, at least 12 nonzero files, inclusive upper file-sign tail at most 1/200, and at least ten correct and at least as many correct as wrong changes among types with consistent expansions. H must also beat F on net gain. In A MP the upper tail was 470/16,384; A PM had 6,476/16,384 and negative worst deletion. No independence or exchangeability of files is assumed. The failure is not absence of any registered slots. Neither B nor XY can rescue the primary test.

## Offline audit

In this directory, use Python 3 with assertions enabled. Set PETRARCHIVE_ROOT to a directory containing the 30 pinned files below content/ as listed in the script. File size, Git blob and SHA-256 are checked **before** parsing. This reads XML, never uses the network, and writes no files.

```bash
set -o pipefail
sha256sum -c SHA256SUMS
python3 -I -B transfer73.py "$PETRARCHIVE_ROOT" | cmp - expected.jsonl
```

The staged calculation ran on verified XML bytes in memory. The offline adapter substitutes local byte reads and hard-coded receipts for the two stage acknowledgments. Its synthetic cases and embedded 30-file inventory were checked, not a second full local XML run. Compact ASCII JSON with LF: line 1 contains checks, marker QA and exposure per direction; line 2 the two sets of training and prediction receipts; line 3, for each direction, the annotation hash, six S/F/M/D/V/H rows, five base tests, H decision and counts of necessary changes with one / multiple explicit abbreviation events. Each row contains: position score digest; unseen, X, correct, wrong, damaged, net, worst deletion; positive/zero/negative file counts, inclusive sign upper numerator and denominator; consistent and ambiguous source type counts; correct, wrong and damaged on consistent types.

The independent implementation matched the exposure ledger, all training and prediction receipts and the entire held ledger, including the 36 rows of 18 fields and all decisions.

Rule, marker clarification, exposure, prediction, held, independent comparison SHA-256:
```
1346714a87d788b6851e4b4a72ab55a7fdc7dc1fa324bb2ab2cf36268266383e
14b771b2c5a7a093d9ff9b2313e0f252d1f1a4638a37bb8cdcc94aa093219a44
97298ebd295fd29e638e66b8d4708966cf70e19945797e97ec216f512ef4bed1
30fd5faaa996f79bd2898bed161a861d3e3978b6ea1f530544d6c3777baa71cb
0101450e3206e823a0031f83b4e38a0ff861a1c8164cd16abdba5c8286452f9a
a9d71bd90f4ae7b7b64b703d50f9e46dbd8061c8c2ed413133134511067991a9
```
