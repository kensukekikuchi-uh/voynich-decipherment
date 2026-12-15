# Florentino’s Temurah: a prediction with a specified spelling and location

**No transfer.** The published claim has two independent checkable implications even without identifying any plant. First, the source spelling must exist on the specified panel. Second, the printed substitution must permit the specified target. Neither implication holds in this trial. This is not a negative finding about Hebrew in general, nor an identification of *any* manuscript word.

## What was fixed

[Florentino Piana Neto, 3 June 2026, §§2–4](https://doi.org/10.5281/zenodo.20519275), via the [author’s description in the DataCite record](https://api.datacite.org/dois/10.5281/zenodo.20519275), UTF-8 SHA-256 5522a51bbdfaaf57533fff6958a543a2c0436ee6dff3bf8753f6c5e6dd172199. This is the exact version inspected, not a supposition about other texts at the deposit. The author specifies a spelling, folio and reading as a future test separately from seven vocabulary entries. PLAN.md and LOCK predate the new location query; the other uses of these faces and the prior observation of a shared root are disclosed. This is an audit of a prior assertion, not evidence that the author had not seen this folio.

## Location and controls

At **f89v1** the proposed `qotedy` is absent in the two container captions, six fragment captions and sixteen continuous-text loci. Counts vary with the transcription; none depends on a botanical identification. In the following table commas split tokens, and unknown or nonliteral positions are included in the raw total only. For clean totals exact lower-case alphabetic strings are required.

|IVTFF|f89v1 tokens, raw/clean|nearest label, edit distance|qotedy in all clean text|of which label loci|5-mask count / total clean|
|--|--:|--:|--:|--:|--:|
|IT2a-n|159/159|4|91|1|23751/37759|
|ZL3b-n|154/150|5|89|1|23715/37609|
|RF1b-e|157/131|4|62|1|21496/33803|

RF combines ZL and GC; see [transcription lineage](https://www.voynich.nu/transcr.html), note 27. These are sensitivity readings, not three independent votes. The reported 60.3% is not recovered under these settings; other masks, files or preprocessing could change that rate. Both comma conventions are recorded. Even deleting punctuation, figure breaks and line endings within each panel, allowing every bracketed alternative and one free character per unreadable or extended position, gives **no occurrence** on f89v1, f89v2, f89r1 or f89r2. This generous string test does not hallucinate erased lines or allow arbitrary extra insertions. Two implementations agree on the four negative panels; a toy exhaustive search verifies the ordered-run logic.

* All three files do give `qotedy` as f75v.56 (+Lt), confirmed visually on [Yale 1006209](https://collections.library.yale.edu/iiif/2/1006209/full/full/0/default.jpg), box (479,3023,685,3111). It is the one exact label occurrence in each file, not the prediction. This check would recover a true lexical match.
* On [Yale 1006235](https://collections.library.yale.edu/iiif/2/1006235/full/full/0/default.jpg), f89v1 is the left panel, not the adjacent leaf or the [other crop](https://collections.library.yale.edu/iiif/2/1006234/full/full/0/default.jpg). IT/ZL recover `okoraldy` at .1 and `koldal` at .5; RF has a different first label, and the second control only with a wildcard. The nearest three shared body forms are two edits away: .13 `qokeody` (2329,1728,2694,1873), .18 `qoeey`, .19 `qotchy`. The last has low arcs, not the clear 8 shape before the tail of the f75v example. The programmatic top-down boxes and the two masked readers’ uncertainty are in boxes.json/readings.json. Both readers’ leading-glyph choices agreed with all eight label onsets, counting their qualified first choices. The other words in multiword labels still come from the textual checks, not these initial-glyph judgments. The 16-crop control set was manually selected and includes hard cases; it is not a random sample of the manuscript.
* [f16v](https://collections.library.yale.edu/iiif/2/1006105/full/full/0/default.jpg) lacks all four cited spellings even individually; [f99r](https://collections.library.yale.edu/iiif/2/1006246/full/full/0/default.jpg) lacks `chedy`, `shedy`, `olor` even allowing those same liberties. The excerpts cannot be recovered by granting the stated ellipses or arbitrary forward gaps between all words.
* [f80v](https://collections.library.yale.edu/iiif/2/1006219/full/full/0/default.jpg) actually contains all four alleged spoke words **individually** at .2, .4, .4 and .6. The photo does not show the described nine-ring diagram; the files have 44 P0 loci there. Compare a true wheel on [f69v, left](https://collections.library.yale.edu/iiif/2/1006199/full/full/0/default.jpg) with three circle and 28 radial loci, not an alternative assignment for f80v. If the rings are meant as abstract categories rather than a visible feature, the four words alone do not specify those categories.

## Literal rule

Using §2.1’s first matching prefix, §2.2’s seven mappings and the 11 symmetric pairs in §2.3, final Hebrew forms normalized to medial, gives **0 of 7** specified vocabulary outputs (4 fully covered inputs; 3 incomplete) and **0 of 1** prospective output. The result still holds if no prefix or repeated prefixes are removed, the character order is reversed, and *each* missing character independently emits any string, even nothing. This last allowance is more favorable than a fixed mapping. The main computation uses regular expressions, the audit a reachable-offset program; explicit positives and an exhaustive short test are included.

* After `qo` is stripped from `qotedy`, the initial `t` of `tedy` is unspecified. But the following `e,d,y` force **he, mem, zayin** in that order. Even dropping t cannot turn three characters into the two claimed characters tav, he.
* `chedy` and `shedy` both leave `edy`. No deterministic operation on that stripped input alone can give the two different reported readings. Using prefix-dependent meanings, unstated word-level overrides or a different alphabet would be a different experiment. No comparison of therapeutic effects was attempted.

## External reference and reproduction

The [National Library of Israel’s entry for Cod. Parm. 1959](https://www.nli.org.il/en/discover/manuscripts/hebrew-manuscripts/itempage?docId=PNX_MANUSCRIPTS990000806840205171&scope=&vid=MANUSCRIPTS) links it to De Rossi 945, gives a tentative 1462 date (Loulé, Portugal) and includes material on writing Torah scrolls. The reference as printed did not establish a tenth-century witness and a checkable correspondence for the three numbered passages. A different recension is not ruled out. The [separate edition’s introduction](https://benyehuda.org/read/53511) discusses Munich 231 and Oxford 2138; those were not silently substituted.

From this folder with Python 3.10+, check the shipped results or rederive them. Have the three named IVTFF files and round20-bhati/locations.py + table.py in their original tree. The DOI record is an external data dependency; hashes guard the exact description against future edits. No original photos are redistributed. JPEG fingerprints are in readings.json, boxes are left,top,right,bottom from the upper left (Pillow). Packet PNG byte identity can depend on Pillow version and fonts.

```
sha256sum -c SHA256SUMS
python3 -B checks.py
curl -fsSL https://api.datacite.org/dois/10.5281/zenodo.20519275 -o /tmp/flor-source.json
export VM_FLOR=/tmp/flor-source.json
python3 -B forward.py | cmp - forward.json
python3 -B native.py | cmp - native.json
# Optional: supply already downloaded official Yale JPEGs named <OID>.jpg.
python3 -B checks.py /path/to/jpeg-directory
python3 -B plate.py /path/to/jpeg-directory/1006235.jpg | cmp - boxes.json
```

