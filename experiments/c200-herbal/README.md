# C200-A | When a small drawing recalls a large herbal page

**A visual comparison does not establish a shared name.** We distinguish a claim of resemblance, an interpretation as the same plant or part, an assertion about how the drawings were made, and a prediction about text. This is an audit of published accounts, not a new comparison of drawings or a reading of the manuscript.

## Three different levels of evidence

1. **One large drawing, at least two candidates.** In René Zandbergen’s [Quire 19 catalogue](https://www.voynich.nu/q19/index.html), both f99r #94 and f100r #116 have a suggested resemblance to f96v. [Quire 17, f96v](https://voynich.nu/q17/index.html) lists both in return. They are two suggestions in one catalogue, not two independent confirmations. Neither the page-level description of roots and leaves nor a folio-level match assigns a particular part or label to a particular plant.
2. **A proposed common subject, unresolved direction.** For f102r1 #203 and f37v the author goes further: see [The illustrations](https://voynich.nu/illustr.html), the comparison in the pharmaceutical discussion, and [Quire 19, f102r1](https://www.voynich.nu/q19/index.html). Even if the identification of a common subject is correct, copying in either direction and the use of a shared model are distinct possibilities. These descriptions do not establish a division of the large drawing into parts carrying a sequence of labels.
3. **Two different textual comparisons.**
   * [Nick Pelling, 3 March 2018](https://ciphermysteries.com/2018/03/03/possible-internal-voynichese-text-match), opening and “But is there a match?”: the three pages f17v, f96v and f99r were selected visually. The author revisits a possible parallel among short passages, allowing interpretations of sign equivalence, omission and word division. This is a comparison of body text after choosing the example. It is not a demonstration of the exact recurrence of a small drawing’s label. Do not identify a fragment number from the page name.
   * [A separate account, “Pharmaceutical plants reappear in the herbal” section](https://silviodc.de/ai-projects/voynich/): the author reports comparing 12 pharmaceutical pages with 130 herbal pages, freezing an image-only selection before looking at the text. The **11 pairs** (1 high, 6 medium, 4 low) are the reported visual selection, **not 11 successful textual predictions**. Two leading candidates concern f99 and f96; we do not supply sides or fragment numbers. The author compares label occurrences against pages of similar length and the same Currier class and reports no persuasive support for fixed spelling. The order of operations is self-reported, not a separately observed blind replication. We have not reproduced the textual statistic.

## Limits and checks

No prior candidate list was added to the counts. Historical overlap with earlier project comparisons cannot be ruled out. The page sets are not 1,560 independent trials. A lack of support for a particular spelling match does not rule out plant names, descriptive phrases, or other functions of the labels.

Two or more readers independently recorded each retained claim from the published prose, then compared their summaries (17 December 2026). This confirms what those passages report, not the underlying drawing, plant, transcription or hypothesis. The review did not use figure or table contents, transcribed examples, image matching, or assignments of glyphs to meanings. It was not an exhaustive survey.

Offline:

    node check.cjs

The script checks the frozen summary only. Line 1 of expected.jsonl is [large page, small page, catalogue number, strength] for the selected catalogue examples; line 2 is [body-text example, page list, comparison type]; line 3 is [small-page count, large-page count, image-selected pairs, count by confidence, independently verified textual successes]. A null denotes an unverified number, not a zero. The last field cannot be filled by the image count. Script checked in V8 with an in-memory file adapter. Protocol fingerprint: 97988484fbf79a526074a6fd151136ca5ef6f592ecf47fbc71d63a91c0f6f624.
