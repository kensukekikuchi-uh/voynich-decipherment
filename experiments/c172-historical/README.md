# C172-A | Historical Italian: a spelling is not a dated use in the intended sense

**None of the six selected proposals was verified in the requested combination of date, spelling, meaning and grammatical form in this limited check.** This is an audit of available citations, not a demonstration that any word was absent. A different source, dialect, period, spelling convention or sense could change the answer. No letter of the manuscript has been read by this test.

The prompts come from the already inspected [Handoff Document](https://github.com/leonvlegels/Voynich/blob/main/Handoff.md), Léon Fernando Vlegels, sessions 1–11 (2026), specifically the two displayed paradigms and one worked line. They are selected examples, not a representative word list. This is separate from the internal spelling test in [C171](../c171-endings/).

### Where the evidence changes category

| Proposed form | What the located entries support | What stays open |
|---|---|---|
| occhigione / occhigion | No qualifying form located in this check. | Vision testing, spelling, date, region. |
| occhial | [TLIO, OCCHIALI](https://tlio.ovi.cnr.it/voci/009826.htm) documents corrective lenses in 1306. Its two listed forms retain the plural ending. [Crusca V, OCCHIALE §V](https://new.lessicografia.it/Controller/?entry_id=78aa72b0dfc54463872e478161441eca) has the desired spelling for a telescope in a much later source. | The later form cannot be grafted onto the earlier date. |
| occhiar | [GDLI XI, p.758](https://www.gdli.it/contesti/tr/1436782?page=9&q=tr) has the full infinitive occhiare and a sense of seeing. | The proposed shorter spelling and use. |
| accede / acceede | [TLIO, ACCÈDERE (1)](https://tlio.ovi.cnr.it/voci/000393.htm) has the first spelling in the medieval Ottimo commentary, for entering or approaching. [Crusca I](https://new.lessicografia.it/Controller/?entry_id=909752f165eb4e9da9e97794afd59b20) also cites the commentary. | Neither an instruction to add or apply a substance nor the doubled vowel was substantiated by these citations. |
| sciede | [TLIO, SCEDA (1)](https://tlio.ovi.cnr.it/voci/030962.htm) lists it as a noun form. The string also appears in a dated list under [PIANELLA](https://tlio.ovi.cnr.it/voci/048384.htm). | A verb of asking or requiring; a Lombard attribution. |
| stede | [GDLI XX, p.83](https://www.gdli.it/contesti/stette/1368458?page=2&q=stette) supplies a past form with a different spelling. | This particular form as third-person singular past. |

Two broad positive controls worked. [Crusca V, CHIEDERE §III](https://new.lessicografia.it/Controller/?entry_id=77612d2cbc694d7dbf084a6e3b03c8cc) cites Dante using chiede for a figurative requirement. That is **not** a medieval positive for the narrower person-to-person question; the located Ariosto example of that use is later. [GDLI XX, STAGIONE p.41](https://www.gdli.it/contesti/stagione/1362361?page=3&q=stagione) gives the season of spring in Dante.

### Scope and checking

The unit is one group of proposed variants. A positive requires **one citation** supporting (1) an Italian use in a work dated no later than 1500, (2) the stated spelling, (3) the intended sense, and (4) the stated grammatical form. Only capitalization and typographical accents are folded. Supplying final vowels or adjusting consonant counts is not an exact match. Dating the work does not date the spelling of a physical witness. The book, cited work, manuscript and later printed edition must not be collapsed. Regional labels come only from the evidence cited, never from the library or printing location.

Two examiners used disjoint resources: OVI/TLIO and Crusca/GDLI. They do not supply independent historical observations where the same work is cited. The ledger combines the useful parts of both checks. Entries were manually screened using public headwords, bibliographic notes and displayed example references. No corpus scan, facsimile verification, transcription lookup or source-text republication. One auxiliary TLIO lookup and one GDLI index detail were unavailable. The respective routes stopped; neither missing entry nor a search fragment was counted as evidence.

`evidence.json` contains short original descriptions, links, reference locations and attributes [early, exact spelling, relevant sense, grammatical form]. 1 means supported in this record, 0 means the located evidence has a different attribute, null means not established. An empty evidence list means no supporting or sufficiently specific contrasting citation was recorded. Each record is a note, not necessarily a unique use. Dates, editions and remaining uncertainty are in the descriptions.

From this directory run `python3 -I -B verify.py` (Python 3.9+, offline, read-only). This checks the frozen ledger and recomputes the rule and two cross-record safeguards. It cannot check that a dictionary reading is correct. For that, follow the listed sources without normalizing ending or spelling differences. No raw texts or author programs are included.
