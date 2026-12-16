# C43-H / C46-U | Can several symbols stand for the same Latin letter?

**The fitted model and the oracle answer different questions.** The fitted model admits repeated output letters but charges a cost for lost distinctions. On the manuscript its 18 optima were unique, each used ten different output letters, and none passed. The two alias controls also failed the specific alias-recovery requirement. Poor recovery by a learning rule alone cannot exclude this class of mappings. Even granting access to the answer dictionary, **none of the 18 manuscript branches has any fixed letter table yielding 15% distinct hits**. All four known controls have such tables.

## Inputs

Use just pure lowercase groups in P0 text. Train on faces with an odd B value in the ZL headers and test on the even ones. Never let a directed character pair cross a word. R uses individual ASCII characters, G combines ckh/cth/cph/cfh/ch/sh, P further combines iiin/iin/in/eee/ee (greedy in that order). A minus sign reverses the units of each word **after** segmentation. Choose the ten most frequent training units of each branch, breaking ties by ASCII. Test once per distinct held-out type absent in training that is at least three units long and uses only the selected ten units. Other types are outside the assessment, not decoded words.

Training text for the letter model: books 1–3 of the Latin *Canon* in [Arabic and Latin Corpus 0.4.0](https://doi.org/10.5281/zenodo.21065898) (Hasse, Bornholdt, Büttner & Galynina, eds.; the XML header identifies the Latin witness as Venice 1507). Dictionary: 18,405 distinct normalized words of book 4. The replay fixes the XML treatment of corrected readings, notes and line joins, removes combining marks, normalizes j/v and expands the two specified ligatures. The recoded controls are the [Macer text](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer_complete.json) (odd vs even chapters) and Latin *Canon* book 5 (alternating 256-word blocks). Both use an invertible affine alphabet permutation kept out of key estimation.

The Latin alphabet is abcdefghiklmnopqrstuwxyz. The control coding maps alphabet index i to the letter with index (7i + 3) mod 24 among a through x. Add two controls, MH and A5H, by splitting the first and second most frequent training symbols in each of M and A5. Break ties by ASCII. In each of these two symbol streams change every second occurrence to y or z respectively. Start each counter afresh on the held side, using the same selected pair of original symbols. These controls are paired variants of two texts, not four independent witnesses. Pick the ten most frequent symbols anew in each training stream, after splitting. A held spelling h is counted before mapping; it can be new as a coded string even if the corresponding Latin word is not.

## C43-H | Fitting without dictionary access

Use the C38-L two-sided training score. With N the reference pair counts, and R and C its margins, let B(t) be the sum over adjacent scored training positions of

    floor(64 log2((N[i,j]+1)^2 / ((R[i]+25)(C[j]+25))))

Include word edges. When a pair touches an unselected symbol, omit that pair rather than joining symbols across it. For n occurrences define F(n) as the sum of floor(128 log2 r) for r=1,...,n. When input symbol i has frequency nᵢ and output letter j receives combined frequency uⱼ, the final integer score is

    B(t) − Σⱼ F(uⱼ) + Σᵢ F(nᵢ).

This is a specified penalty, not a likelihood or a recovered code length. For an output glyph with current mass x, charging the next glyph of mass n costs P(x,n)=F(x+n)-F(x)-F(n). The sum telescopes to the registered penalty. F has nondecreasing discrete first differences, so for t>=0 the additional charge P(x+t,n)-P(x,n)=F(x+n+t)-F(x+n)-F(x+t)+F(x) is nonnegative. When a new symbol is fixed only one output bin needs to be updated. Reparameterized two-body residuals are nonpositive; the maxima of remaining one-body fields bound all completions including all further penalties. Reject strictly smaller bounds only. Integer comparisons preserve every tie. The independent enumerative check covers 22,796 keys across 100 small tasks, plus a forced alias and a repeated decoding in a permutation control. No output key is written.

Every maximum must meet the basic screen: at least 50 eligible held types, at least 15% as many **distinct dictionary outputs** as input types, and adjusted upper rank (tail including ties + 1)/4,096 ≤ .005 for the **input**-hit count against 4,095 deterministic reassignments. Paired controls require at least eight correct symbols, half of h restored exactly, and for alias controls all four affected symbols both selected and correctly mapped. All four controls plus agreement on at least eight mappings in every pair of passing transcriptions would be needed for a joint manuscript screen.

|Control|Eligible|Letters correct|Types restored|Hits, inputs → distinct outputs|Alias-specific result|
|:--|--:|--:|--:|--:|:--|
|M|162|10|162|69 → 69|ordinary control passed|
|A5|295|10|295|186 → 186|ordinary control passed|
|MH|109|9|63|43 → 43|only two of four selected, one correct|
|A5H|186|9|113|90 → 89|all four selected, three correct|

The largest manuscript count was 18/456 in RF P+. The ordinary controls reproduce the earlier tests. A separate solver using partitions into equal-output classes verified the 22 complete optimum sets and held projections, including alias and distinct-output counts.

## C46-U | Existence with unrestricted aliases

Each of the ten selected symbols can take any one of the 24 letters. The only test in this phase is whether one shared table can yield at least ceil(3|h|/20) **distinct** dictionary entries. The oracle sees the entire dictionary and test spellings. There is no merger penalty, no learned key and no alias-specific selection gate. Controls may use their known inverse if it passes. Otherwise search all 24^10 = 63,403,380,965,376 assignments. Word length and equality at positions of the same source symbol must hold, but different symbols may have equal outputs.

For each partial substitution the optimistic input sum counts every test type still individually possible. It shrinks exactly once when the last compatible dictionary word is removed. Per-letter updates use independent non-borrowing integer lanes. Once an input's last symbol is set, its output is fixed. If the output is in the dictionary, insert the output ID in the committed set and subtract exactly one for each duplicate committed hit. The remaining optimistic score is the number of distinct committed hits plus the count of individually possible unresolved inputs. At depth ten it is the exact number of distinct dictionary hits. Descendants can never increase it. Every unused letter has all 24 options; a rejected depth d covers 24**(10-d) disjoint completions. An accepted leaf is verified again by literal mapping and set intersection. Controls with known satisfying inverses are verified directly. No individual keys, original or decoded text are stored.

|Branch|Held types|Required distinct outputs|Locally possible inputs|Candidate pairs|Distinct hits, sufficient witness only|
|:--|--:|--:|--:|--:|:--|
|M|162|25|151|90267|69|
|A5|295|45|286|147973|186|
|MH|109|17|106|71092|56|
|A5H|186|28|185|122730|125|
|ZLR+|338|51|297|164407|No table reaches the threshold|
|ZLR-|338|51|299|164916|No table reaches the threshold|
|ZLG+|493|74|457|248318|No table reaches the threshold|
|ZLG-|493|74|459|250928|No table reaches the threshold|
|ZLP+|410|62|400|275053|No table reaches the threshold|
|ZLP-|410|62|404|276777|No table reaches the threshold|
|ITR+|409|62|360|205647|No table reaches the threshold|
|ITR-|409|62|371|206322|No table reaches the threshold|
|ITG+|569|86|526|295869|No table reaches the threshold|
|ITG-|569|86|532|298150|No table reaches the threshold|
|ITP+|456|69|446|320759|No table reaches the threshold|
|ITP-|456|69|448|322363|No table reaches the threshold|
|RFR+|412|62|354|205669|No table reaches the threshold|
|RFR-|412|62|363|205660|No table reaches the threshold|
|RFG+|572|86|519|292499|No table reaches the threshold|
|RFG-|572|86|524|294068|No table reaches the threshold|
|RFP+|456|69|443|317046|No table reaches the threshold|
|RFP-|456|69|447|317943|No table reaches the threshold|

The primary, independently constructed local lists and a transposed bit-set search agree on all branches. For the 18 negative branches, all 63,403,380,965,376 assignments per branch are covered. Depth-by-depth accounting of pruned subtrees was checked separately. For the positive controls, the counts are sufficient witnesses, not maxima. Independent comparisons: C43-H `e6e2f3faad9c1464b5ff30c7dc541ebcd2f72ebb366b83438bb21af67c09ef2d`; C46-U `ced12586cd86b82cf0577ecae7ad3bda1898c43988c310c6a7ec43ad89d45d75`.

This is a conditional result on a particular fixed vocabulary, segmentation and assignment rule. It does not test spelling changes, deletions, expansions, contextual substitutions, languages in general, semantics or historical authorship.

## Reproduce offline

Use Python 3.12 with NumPy 2.3 and assertions enabled. Supply [the transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw) under INPUTS as ZL3b-n.txt, structure/IT2a-n.txt and calendar/RF1b-er.txt, plus the external Macer JSON and AlCorpus ZIP linked above. The scripts verify digests before analysis and make no network requests. Run from this directory:

```sh
sha256sum -c SHA256SUMS
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B fit.py "$INPUTS" "$MACER_JSON" "$ALCORPUS_ZIP" | cmp fit.jsonl -
python3 -I -B existence.py "$INPUTS" "$MACER_JSON" "$ALCORPUS_ZIP" | cmp existence.json -
```

fit.jsonl records the optimum, count, sorted key and component digests, component ranges [score, B, cost, output letters] in line 1. Line 2 records held counts, permutation and truth diagnostics, ranges, signatures, checks and decisions. Null indicates unknown truth. In existence.json each branch records the denominator, required hits, nonempty local lists, total candidate pairs, candidate SHA, decision, witness summary or null, rejected completion count, nodes and cuts by depth, and internal projection counts. A witness summary records input hits, distinct hits, output letters, table SHA and hit-index-set SHA. These are satisfiability certificates, not maximality claims. Signatures use sorted compact ASCII JSON with a terminal LF.
