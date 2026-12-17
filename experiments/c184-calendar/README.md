# C184-M/K | Do the proposed month spellings occur together?

**A complete published calendar from Évreux gives two strict matches in ten, or four if the proposed letters in parentheses are optional.** Taking the union of match positions across the six examples in a modern comparison article would give four or six, respectively. No single example in that article *shows* more than two under either rule. Unpublished positions are unknown, not mismatches. This is a comparison of published readings of added labels, not a test of the language of the main text.

## Fixed comparison

We use the March–December candidates in [René Zandbergen's writing survey](https://www.voynich.nu/writing.html), month-name table. April and May appear twice; duplicate readings do not supply independent evidence. [The linked 2012 comparison](https://voynichanalysis.wordpress.com/2012/03/25/about-month-names/) gives the same ten proposals. Agreement between these lists is not a second reading of the original.

Ignore case only. For strict matching, remove parentheticals including their contents from each candidate. In a separate comparison let each parenthetical group be present or absent in its printed position. No other emendation, including substitutions between i and j, normalization of final vowels, or inferred letters. Only explicit comparison forms count. Thus September cannot acquire a final e, and December cannot acquire an extra m, under either rule. These are spelling comparisons, not tests of whether people could recognize the same month.

| Comparison heading or example | Strict | Including optional | Unknown | Upper bound including optionals |
|---|---:|---:|---:|---:|
| M1, 1256 | 1 | 2 | 0 | 2 |
| M2, 1338 | 2 | 2 | 2 | 4 |
| M3, 1404 | 1 | 2 | 4 | 6 |
| M4, c.1305 | 1 | 1 | 9 | 10 |
| M5, c.1300, copy 1 | 1 | 2 | 2 | 4 |
| M6, c.1300, copy 2 | 1 | 1 | 2 | 3 |
| King 198, first series | 2 | 3 | 2 | 5 |
| King 198, second series | 2 | 3 | 5 | 8 |
| King 202 | 1 | 1 | 6 | 7 |
| Copenhagen, Thott 534 4° | 2 | 4 | 0 | 4 |

The upper bound is the observed optional count plus unknowns. It is not evidence of any additional match. M4, which gives a form for June alone in the comparison, is the only row with no recorded conflict. The union of the **observed** strict hits is March, May, June and August, adding October and November under the optional rule. This union is unchanged by the last four rows. It is not a witness, and there is no assumption that rows are independent or representative.

## Sources and limits

* M1–M6 follow the body of the [2012 comparison](https://voynichanalysis.wordpress.com/2012/03/25/about-month-names/), ignoring comments. Dates are the article's labels for the cited examples, not newly verified dates of copies. The two examples on its last included line are different copies. Omitted forms remain unscored.
* [David A. King's working instrument catalogue](https://www.academia.edu/35737805/MEDIEVAL_INSTRUMENT_CATALOGUE_EUROPEAN_6_1_6_9_pdf), nos. 198 and 202. The two series on London no. 198 (Science Museum 1880.32) are distinct lists on one object. They are neither independent objects nor one combined calendar. The second list is printed in halves separated by description. Where the displayed month contains characters outside A–Z/a–z we abstain rather than infer a reading from damaged text, encoded signs or abbreviations. We did not verify the relevant pages of King's 2001 book, establish which list that citation refers to, inspect the instruments, or date their inscriptions.
* [CHD, Kalendar for Evreux, c.1300–1320](https://www.manuscripts.org.uk/chd.dk/cals/thott534kal.html) identifies Copenhagen KB, Ms. Thott 534 4°. Compare the ten consecutive **KL headings**, not the feast lists. The source distinguishes the use of this calendar from the Paris offices in the same book. March and May match strictly; October and November match only with the parenthetical supplies. These are editorial headings: no claim is made about abbreviation, letter shapes or exact readings in the original codex.

Two readers independently checked the comparisons at the level of the publications. Both read the same references; the second look at the Copenhagen headings was a confirmation after the first report. None of this ranks languages or districts, dates a hand, proves the proposed candidates, or excludes a closer historical calendar elsewhere.

## Reproduction

In this directory, run `node check.cjs` offline. It makes no writes. This checks the coded comparison arithmetic, not live citations. The three records in expected.jsonl are compact JSON with LF:

1. [id, article year label or null, line locator in the consulted web rendering, code] per row. Web renderings can change; use the source descriptions above. Each 10-digit code runs from March to December; 0 = unknown, 1 = strict match, 2 = optional-only match, 3 = observed mismatch.
2. [id, strict months, months including optional matches, unknown months, known mismatches], numbered by calendar month.
3. [number of leading rows, 1=strict or 2=including optional, ...union of observed months].

No images, label transcription, complete month lists or historical text are included.
