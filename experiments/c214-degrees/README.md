# C214-H | One figure per degree is not the same as one name per degree

**A historical work links the 360 degrees of the zodiac to personifications and verbal descriptions.** It is not evidence of a 360-name list. Another fifteenth-century cycle has three decans per sign, not thirty single-degree units. We found no directly comparable count of repeated proper names in the descriptions checked.

## Two ways to organize the zodiac

* **Johannes Engel (Angelus), Astrolabium planum in tabulis.** The National Library of the Czech Republic's [Bibliotheca astronomica, item 2.7](https://www.nkp.cz/file/71da62f473f4b2435e4da693e64a5d69/3829/ba2024_katalog.pdf#page=32), by Kamil Boldan and Jana Vackářová, describes the first edition, printed by Erhard Ratdolt in Augsburg in 1488. Its woodcuts personify the **360 degrees**. The accompanying prose characterizes a person born with the relevant degree rising. This is more specific than a resemblance between round objects. The [University Library of Bern, MUE Inc III 64](https://www.ub.unibe.ch/service/ausstellungen_und_veranstaltungen/ausstellungen/alte_buchkunst___neue_medien/medizinische_ein__und_astronomische_ausblicke/index_ger.html) likewise identifies the edition and degree-based predictions. These are descriptions of the same edition, not two independent numerical samples. Dividing the circle into twelve equal signs gives **30 degree positions per sign**. That last figure is arithmetic, not our recount of the woodcuts.
* **Palazzo Schifanoia, Ferrara.** The [museum account, section on the Hall of the Months](https://www.museoferrara.it/view/s/b1d78aaa43ad47e1b02c764972bdad4e) describes twelve compartments with three registers, the middle one containing the zodiac and decans. The introduction to [Mese per mese](https://www.engramma.it/eOS/index.php?id_articolo=1332) distinguishes **three decans per sign**, seven surviving monthly compartments, and five lost ones. Registers, decans and surviving compartments count different things.

## A limited comparison

Ten signs at 30 positions would nominally give **300** positions, one more than the 299 zodiac labels in [C202](../c202-labels/). This is not evidence that exactly one degree was lost. The catalogue sample in [C210](../c210-hands/) even puts one of the thirty labels in its Pisces entry beside a star rather than one of the human figures.

[C208](../c208-vocabulary/) asked what happens if the *same* 30 roles with few possible full spellings recur across signs. A different description for every degree need not use the same words across signs and is not ruled out by that argument. Conversely, the 238 spellings that occur once among the 299 labels do not prove a degree key. The comparator descriptions do not establish one word per degree, 360 different names, spelling frequencies, the number of omitted drawings or words, or an order-preserving correspondence to the manuscript. No transmission relationship, date of the manuscript, or reading follows.

## Checks

Only secondary descriptions and catalogue metadata checked by two readers are retained (17 December 2026). No images, degree examples or transcriptions were scored. Additional references that were not successfully checked on both sides are excluded.

With sibling C202 retained, run `node check.cjs` offline. Tested in V8 with in-memory files. It checks the arithmetic and the recorded C202 totals, not the historical statements. Rows record edition year, degrees, signs and derived positions; monthly compartments, decans, survivors and losses; and sign count, reported labels, reported singletons, hypothetical positions and difference. The final null in each row is an unknown comparable proper-name repetition count. Protocol SHA-256 085fc52bafade82a27025c5dd068f41339730a698ca77b1c27dbaa67abe020ab.
