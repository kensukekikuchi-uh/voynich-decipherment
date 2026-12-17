# C217-S / C218-T | Do page topics predict the illustration on an unseen page?

**Not demonstrated by the analyses checked.** Describing word patterns associated with sections, finding the sections without putting pictures into a clustering program and predicting the subject of a new page are different tests. A 2021 preprint supplies concrete cases in which even the same estimated writer and the same text topic occur in different visual classes.

## Distinct questions in two journal articles (C217)

* [Montemurro and Zanette, PLOS ONE 8, e66344 (2013)](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0066344), sections on word/section affinities and the ordering of the manuscript. The five sections are defined from the illustrations. Folios were grouped by section for the analysis. The strongest text similarity connected the pharmaceutical and herbal sections, both with plant imagery. The second link, recipes and astrology, did not join sections with the same main illustrated subject; the authors discuss a smaller star-like element instead. Their 104 surviving leaves and 100 words in the word analysis are not counts of predictions on unseen pages.
* [Amancio et al., PLOS ONE 8, e67310 (2013)](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0067310), variability across languages and texts, comparison to shuffled texts and language identification. Book-level comparisons include versions of the New Testament in 15 languages and different English and Portuguese books. These validation samples are not previously unseen illustrated pages split by subject.

Neither comparison gives a held-out-page score for visual subjects with writer and section controlled. This is a statement about these tests, not a claim that no such study exists.

## A text-only input is not a held-out page (C218)

[Sterneck, Polish and Bowern, Topic Modeling in the Voynich Manuscript, 2021 preprint](https://alumniacademy.yale.edu/sites/default/files/2021-07/Topic%20Modeling%20in%20the%20Voynich%20Manuscript.pdf#page=4), §§3–4. The clustering used words grouped by page, after stripping layout information. Computational topics were compared with visual classes, hand attributions and Currier classifications. The 40- and 20-word comparisons draw words **within pages**. They omit astrological material and short botanical pages; they do not withhold test pages from topic estimation. We could not establish the denominator of any separate test of unseen pages.

The [explanation of the combined categories in §4.7](https://alumniacademy.yale.edu/sites/default/files/2021-07/Topic%20Modeling%20in%20the%20Voynich%20Manuscript.pdf#page=16) associates each of these pairs of visual classes with a single (hand, TF-IDF topic) combination in the same analysis:

|Hand|Topic|Two visual classes mentioned|
|--:|--:|:--|
|1|3|Recipes; botanical|
|2|4|Balneological; botanical|
|3|2|Botanical; starred paragraphs|

The last botanical attribution also has explicit support in the description of the two hands sharing botanical topic 2. Topic numbers are not carried between models. The categories come from the authors, not our readings. In these three cells a single-valued lookup using only hand and topic must miss at least one class per cell. That is a statement about the **six selected relations**, not a six-page experiment, error rate, independence assumption or upper limit for a richer predictor. These collisions do not contradict overall association.

A stronger test would fix visual categories independently, compare at least two subjects per hand where support exists, and separate complete physical leaves between training and evaluation. Fit the vocabulary, topics and mapping from topics to visual classes on training leaves only. Compare with hand-only, section-only and length-only rules on the identical evaluation sample. If the categories coincide with sections, the section lookup is circular and that comparison cannot measure extra evidence. The reporting unit should include the number of evaluable leaves and the excluded strata. No such new experiment is claimed here.

## Scope and offline check

Two readers checked the retained prose against the original publications on 17 December 2026. Separate readings are not independent manuscript observations. We did not use the works' tables, illustrations, code, example spellings, supplementary data or transcriptions as test data. The third paper is a preprint; we do not attribute peer review to it.

Run `sha256sum -c SHA256SUMS` and `node check.cjs` in this directory. Tested with in-memory inputs in V8. The JSON record contains [hand, topic, two stated classes] rows. The checker counts collisions and explicitly tries the mappings to the four named classes, not to the full set of possible subjects. The best mapping captures one relation per cell regardless of how many other choices are allowed. This verifies the implied non-uniqueness only, not the publication's underlying counts or the estimates of authorship.
