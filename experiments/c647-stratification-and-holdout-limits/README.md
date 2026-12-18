# C647–C649: limits of the example-cohort contrast and of an outside holdout

This uses only the same frozen C266 and C268 opening-word segmentation summaries as C643–C646. The stratification checked there was the known **odd/even quire code**. The first exercise here asks whether those numeric margins also enforce the same direction after conditioning on a completely unreported grouping. The second asks what train/test source separation is possible among the strict positive archive candidates. No images, external plant names, or glyph strings are used.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c266-partial-inventory/expected.jsonl ../c266-partial-inventory/replay.cjs ../c268-outside-examples/expected.jsonl ../c268-outside-examples/replay.cjs | diff - expected.jsonl
```

## C647–C648: unreported strata can reverse the contrast in an anonymous allocation

Construct anonymous eligible, ineligible, zero-, single- and multiple-division positions consistent with the three editions' exact reported whole, odd/even and outside counts. Of the eight excluded positions, four are in each parity. Two on the odd side and three on the even side are positive in all three; the multi-division occurrence is on the even side. In the 90 potentially common outside positions four are positive in all three with single divisions, one is positive in two editions and one in one. The synthetic count allocation is consistent with declaring equality of the four triple-single normalized spellings at their own positions; it does not recover any spelling. The other eligibility and positive-only counts are assigned to the remaining positions to match all these margins.

Now let X consist of those five positive excluded positions, one excluded negative position and the four common positive outside positions. Y contains the rest. In **every** edition the X positive fraction is 5/6 within the exclusions and 4/4 outside. In Y it is 0/2 within the exclusions and 1/87 (ZL), 6/116 (IT), or 5/114 (RF) outside. Both layers can therefore reverse the observed aggregate enrichment while respecting the known quire-code counts.

The constructed layer definition deliberately uses outcomes. It is a logical counterexample to claiming that the aggregate margins force within-stratum enrichment for an **unreported** partition. It is not a proposal for valid statistical adjustment, does not claim to represent Currier groups or any actual unreported covariate, and does not negate the positive bounds for the specific given quire-code grouping. No observed group has been reconstructed.

## C649: a strict outside qualification cannot supply a three-source split

The earlier four common positive outside positions have the same normalized spelling and one division in their own cross-edition comparisons. The earlier conservative diagnostic removing the opposite face of an example folio leaves three positive positions under only two distinct **numeric folio groups**. Thus this specific small candidate pool cannot supply a split with two different source folio groups for fitting and yet another distinct group for validation. Two-way exploratory splits are not the stated three-source check. This bound does not assert that a different pool cannot be constructed, or that separate folio group numbers would guarantee independence.

The number of structurally available three-source validation splits here is zero. The number of actual independently known semantic answers remains zero for a different reason: none was supplied. These are not zero successful readings after a semantic test.
