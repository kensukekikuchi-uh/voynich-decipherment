# A constrained anagram prediction: one face, or a whole section?

**The named examples do not determine a key.** Even if the other four claims are all honored in the wider bath section, they predict 51 different pairs of source-letter multisets for LATO / ALITO in ZL. Revealing the bath-section spellings still leaves four pairs. Reassigning words to different locations, while preserving word lengths, produces at least as many complete fits in 185 of 199 comparison shifts. That is a test of specificity, not an estimate of the probability that a manuscript language is Italian.

## Exactly what is tested

Source: [B. Müller, 14 May 2026, version 1.0](https://doi.org/10.5281/zenodo.20184155), first description in the [author-supplied DataCite metadata](https://api.datacite.org/dois/10.5281/zenodo.20184155). The author specifies an orthographic mapping and anagrams, giving six targets. The metadata do **not** give a complete operational key. The PDF endpoint was inaccessible, so the one-sign/one-letter mechanics below are a stated model assumption. This is not an audit of all mechanics in the paper, and not the separate [three-tier publication](https://doi.org/10.5281/zenodo.20246982). See PLAN.md and SUPPLEMENT.md for locked stages and previous exposure.

Test one global one-to-one table on used signs, one printed EVA character per output letter, no cross-word transfer but free letter order within a word. The six targets are DICEBA for `qokedy`; ACETO anywhere on f104r; LATO, ALITO, GAMBE anywhere among the twenty faces f75r through f84v (the broad reading), or all on f78r itself (narrow reading); and EBOLI at least twice anywhere, not necessarily the same spelling. The three bath terms may not have been intended for the same face: the narrow result alone is *not* decisive for the author’s summary. There are no invented source words and no therapeutic inference. A reported “key” here means a partial mapping on the signs of a model fit, never the author's unseen mapping or a translation.

## Inspectable contradiction on the narrow reading

In the clean ZL split-comma transcription only the pair `otal` and `qotal` can accommodate LATO and ALITO while also fitting the DICEBA anchor. This is a statement about multisets, not a translation. The corresponding position test is easy to check:

* [Yale f78r](https://collections.library.yale.edu/iiif/2/1006214/full/full/0/default.jpg), .10 word 5 and .6 word 2: compare native boxes (1150,888,1340,1003) and (532,633,746,751). The shorter sequence is also at .31. The images show the two tall loops and the extra leading 4-like stroke in the latter crop. These are not blind readings; the small a/o distinction follows the stated transcriptions.
* ACETO shares exactly **3** letters with DICEBA (A,C,E), **3** with LATO (A,T,O), and **3** with ALITO (A,T,O). Since ALITO adds the letter I absent from ACETO, the extra glyph in `qotal` must be absent from a compatible ACETO source.
* Of 86 clean 5-character ZL positions on f104r, 51 have distinct characters and give 33 different bags. Only nine bags share the required three glyphs with `qokedy`. Their full overlap triples are recorded in study.json at results/ZL/split/f78r/nested_pairs. Only `adloq` and `akloq` (letters sorted, not spelled words) also share three with `otal`; **both** share *four* with `qotal`. Nothing can satisfy (3,3,3). This needs neither a dictionary nor an inferred pronunciation, nor the GAMBE or EBOLI claims.
* In contrast, when terms need not all be on f78r, all three editions permit `qokar` in an ACETO slot. For example, [Yale f104r](https://collections.library.yale.edu/iiif/2/1006256/full/full/0/default.jpg), .17 word 4, (1091,1268,1297,1375), shows a 4-like initial, small round form and a single high loop. This authentic source spelling is not evidence that the word means ACETO. Allen glyph rectangles supplied starting coordinates only; native photo digests are listed below.

## Broader scope, exact rescue costs and ambiguity

Clean alphabetic tokens only, commas split. One tuple means a choice of six distinct source **bags** indexed by target role, not the particular occurrence or permutation; each compatible full tuple has exactly two partial keys because G and M occur together only in GAMBE. In the table “four” excludes the LATO / ALITO opportunities from the fit, not their public target spellings. Their letters already occur in the other four words, so a fitted inverse table predicts both bags without seeing those opportunities.

|Edition|qokedy occurrences / rank|narrow tuples|broad tuples|four: keys|predicted pairs → observed pairs|shifts ≥ broad count|
|--|--:|--:|--:|--:|--:|--:|
|IT2a-n|272 / 15|0|12|372|83 → 6|176/199|
|ZL3b-n|275 / 16|0|6|200|51 → 4|185/199|
|RF1b-e|175 / 24|0|6|150|36 → 3|188/199|

The most frequent exact word under these settings is `daiin`, not `qokedy`. The three files are not three votes: RF is derived from ZL and GC; see [Zandbergen, note 27](https://www.voynich.nu/transcr.html). Even requiring the same broad tuple to be available in all three leaves **three** tuples, six partial keys. Across those six, e,q,o,r,k,l,a have constant fitted values; d and y can still exchange letters, and other signs vary. No external author or sense has been identified.

For each shift, the observed positions remain fixed; the cyclic lists of clean 4- and 5-character spellings are shifted by a common fraction 1/200 through 199/200, rounded down separately. The anchor and global recurrence inventory are unchanged. At least one broad fit survives on 198, 198 and 199 shifts respectively; narrow fits survive only 10, 8 and 3. These are opportunities under one perturbation, not independent random samples or matched hands/genres. No correction, null significance test or evidence for a specific language is inferred.

* Fusing commas or merging ch and sh each into a single sign does not change zero vs nonzero for clean narrow vs broad tests; it **does** change the number of possible keys. Merging qo as well leaves a five-sign anchor for a six-letter target, outside the assumed mechanism.
* In a deliberately overgenerous envelope (union of comma policies, readings, unwrapped ligatures, one unconstrained placeholder for each unreadable or extended position), the unmerged RF narrow model passes. The saved first witness uses placeholders in five source positions (word slots), e.g., `ched?` at f104r.45 and `che?y` at f78r.26. This is not a legitimate independent decipherment of missing marks. A post hoc comparison with the [publisher’s reduced RF transcription](https://www.voynich.nu/data/RF1b-er.txt) resolves those two to `chedy` and `shedy`; that reduced version has zero narrow fits even in the envelope. See reduction.json. This comparison was triggered by the envelope result, not an added independent test.
* If two *different* ciphertext signs may have the same plaintext value, a consistent table on selected words exists even on f78r alone. study.json preserves one certificate per variant, e.g. results/ZL/split/f78r/homophone_test. Therefore the contradiction is specific to an **injective** fixed mapping. Homophone certificates are existence examples; no uniqueness or language quality is claimed.

## Algorithm and checks

All six targets have distinct letters internally. For selected source sets X₁,…,X₆, give each symbol the vector of memberships in the six sets. An injective solution must preserve each vector; conversely, if each vector has the same multiplicity on both sides, pair same-vector letters arbitrarily to obtain a bijection on the used symbols. The number of such pairings is the product of the factorials of those multiplicities. No candidate word can contain a repeated definite sign. A true EBOLI preimage needs two actual distinct tokens with the same multiset under injectivity, but the homophone search can use two different sets. For partial words with placeholders the search can over-accept, never using that fact to infer a positive.

* core.py enumerates incidence profiles with early pair filters and implements a separate letter-assignment solver. shifts.py uses a direct construction for these six targets only and checks against generic enumeration on unshifted and selected shifted pools. verify.py redoes the final key counts by direct substitution rather than profile matching, using only stored outputs. projection.py removes the two opportunities before constructing predicted source bags.
* control.py checks **1,800** small decisions against brute force (256 exact injective counts). A synthetic six-word positive recovers both keys and the known inverse; a planted ALITO incompatibility fails. A modern edited [Dante excerpt](https://raw.githubusercontent.com/greshko/naibbe-cipher/5145f526b52741a6dca14201147f687e62c7162e/input/examples/divina_commedia.txt), Inferno I, first 12 verse lines, 90 letter tokens, was enciphered with a seeded table and shuffled words internally, then searched with the same mechanics. The NOSTRA anchor plus VITA, FORTE, MORTE, ALTRE and two SELVA positions retain the true table on the used letters, **and one rival**. This is a genuine language text under a planted transform, not a historical cipher or fair estimate of empirical false positives.

Photo SHA-256 for [1006214](https://collections.library.yale.edu/catalog/2002046?child_oid=1006214) 0054f691ac8fddcac324fba6b385f8ad578cd0f2f9879d5498a325bab0310893 (2793×3761); for [1006256](https://collections.library.yale.edu/catalog/2002046?child_oid=1006256) 2ee5f2a32ed2e242d60dcb34398c9b8be6af0341872a476e3905f1314ebe716f (2677×3811). Coordinates from top left; photographs not bundled.

## Reproduction

Python 3.10+, standard library. For raw runs keep the tree with ../round20-bhati/{locations,table}.py, ../ZL3b-n.txt, ../structure/{IT2a-n,RF1b-e}.txt and ../calendar/RF1b-er.txt. Native hashes verified on read. verify.py alone requires only this directory. Run here; no files overwritten except the two specified temporary data paths.

```
sha256sum -c SHA256SUMS
python3 -B verify.py
export VM_MULLER=/tmp/mueller-record.json VM_DANTE=/tmp/mueller-dante.txt
curl -fsSL https://api.datacite.org/dois/10.5281/zenodo.20184155 -o "$VM_MULLER"
curl -fsSL https://raw.githubusercontent.com/greshko/naibbe-cipher/5145f526b52741a6dca14201147f687e62c7162e/input/examples/divina_commedia.txt -o "$VM_DANTE"
set -o pipefail
for job in control study shifts projection reduction; do
  python3 -B "$job.py" | cmp - "$job.json" || exit 1
done
```

