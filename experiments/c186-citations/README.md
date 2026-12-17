# C186-L/R | When a month matches in one edition but not in the cited list

**August is the only one of the four April, June, July and August candidates for which we verified an exact pre-1500 month use in these dictionary checks.** For May, an additional control, two spellings appear under one edition identifier. One matches; the other does not. Searching a whole book and checking the particular list quoted from it answer different questions.

## A dated example and two controls

The [Anglo-Norman Dictionary, aust¹](https://anglo-norman.net/entry/aust_1), under the month sense, gives **augst** in a 1397 citation, *Lett & Pet* 75.16. The date attached to the manuscript is separately printed as s.xv¹. See its [bibliography under Lett & Pet](https://www.anglo-norman.net/bibliography/L) for the collection in Oxford, All Souls College 182, edited by M. Dominica Legge in 1941.

Context changes the answer. The dictionary puts the spelling **augst** in RAUF ANTS 68 under a late summer or autumn sense. That citation alone does not prove an August month name. In [RAUF ANTS 1024](https://www.anglo-norman.net/search/citation/null/null/rauf_ants/p-2) the form **june** is glossed as fasting, not the name of June. Neither is counted as a month observation here.

## One publication, not one line

[RAUF ANTS](https://anglo-norman.net/bibliography/R) identifies Tony Hunt's 1983 edition of the *Kalender*. The poem is dated 1256; the base is Oxford, Bodley 399 (around 1300), with selected variants from Cambridge, Gg.1.1 and Glasgow, Hunter 467. The older siglum rauf does not denote the same edition.

| Month | [Dictionary citations under that siglum](https://www.anglo-norman.net/search/citation/null/null/rauf_ants) | Strict match at the cited places |
|---|---|---|
| April | Averil, 1092–93 | No |
| May | May, 796; Mai, 1092–93 | Yes; no |
| June | [joing, 103](https://www.anglo-norman.net/entry/join) | No |
| July | [Joingnet, 104](https://anglo-norman.net/entry/juignet) | No |
| August | Augst, 583, 820, 1128 | Yes |

The explicit sixth and seventh month ordering is useful because the July headword also has June-related senses. We compare [the modern proposals](https://www.voynich.nu/writing.html), ignoring case only. In the supplementary May-to-August comparison, the dictionary's citations therefore supply **2/4** in this edition. These are scattered references. [The list attributed to the 1256 work](https://voynichanalysis.wordpress.com/2012/03/25/about-month-names/) instead has the nonmatching form for May. Finding the spelling elsewhere does **not** add another match to row M1 of [C184](../c184-calendar/). We did not establish that the article used this edition, or that all quotations reproduce a particular copy or hand.

## What remains open

* Other April forms in [AND](https://anglo-norman.net/entry/avril) and [Dictionnaire de l'occitan médiéval](https://dom-en-ligne.de/lem.php?lhid=3kL4uTxhbRxCupIjEQ4Foh), and other July forms in [AND, juilet](https://anglo-norman.net/entry/juilet), are not exact matches. We do not exchange b/v, i/j, transpose letters or otherwise repair a spelling.
* For June, the [2012 article](https://voynichanalysis.wordpress.com/2012/03/25/about-month-names/) reports a match on a French instrument. Another [month comparison](https://voynichrevisionist.com/correspondence-the-voynich-calendar-2026-edition-expanded/) leaves two readings open for a geared instrument in London. The [Science Museum Group catalogue entry](https://collection.sciencemuseumgroup.org.uk/objects/co56289) identifies a candidate, IC 198, 1880-32, dated by the catalogue to 1295–1305, unsigned and undated on the object. The entry does not verify the month spelling. We do not assume object identity from dates alone. We did not inspect photographs.
* These are selected citations, not a comprehensive search through all surviving calendars. Unverified does not mean unattested. The match for August does not identify the annotator or the language of the main text.

## Reproduction

The dictionary and bibliography checks were compared across readers, not counted as independent medieval witnesses. The records cover the shared, checked examples only. Run `node check.cjs` here offline without writes. This verifies spelling comparisons and sense filters in the ledger, not the historical sources. In expected.jsonl the three records are:

1. Bibliography [id, siglum, document/work year, manuscript date label, edition year].
2. Selected [id, dictionary citation locator, month number or null, printed form, meaning category, exact match or null]. The comparison keys are SHA-256 of the lowercase candidate with no newline.
3. [primary month numbers, months seen matching in the sampled R citations, supplementary month numbers, their matches]. No month scores combine unrelated sources.
