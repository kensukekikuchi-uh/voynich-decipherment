# C717–C722: which new observation would distinguish the alternatives?

Two independent secondary investigations of editorial archives. One concerns a fixed boundary cue and a selected same-length role comparison; the other compares already published reference counts for a herbal illustration proposal. No original word, image, gap, candidate site, or reliable semantic reading was obtained.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c494-held-role-pairing/expected.jsonl ../c243-herbal-label-anchors/expected.jsonl ../c524-short-label-control-reuse/expected.jsonl | diff - expected.jsonl
```

## C717: one unadjudicated decision can determine the relative result

In the frozen earlier cue comparison, B1 uses just the first character and B2 uses both. The B2 predictions form a subset of B1. On the r1 panel their predictions differ at exactly one of 30 admitted gaps: only B1 predicts a cut there. On r2 they agree on all 65 gaps. These facts hold within either original normalization; the archive does not establish that the one disagreeing prediction has the same physical location across the two normalizations.

With independently correct labels and fixed strictly positive additive costs for a missed cut and a spurious cut, any labels at shared prediction positions contribute equally to the two methods' scores. The single disagreeing r1 gap therefore determines the relative score on this fixed panel: if a true cut, B1 wins; otherwise B2 wins. The r2 scores are identical for any labels at its registered points. On r1 the old editorial dot favors B1, but this is not independent evidence of a physical gap or a lexical boundary. A future scorer would have to fix the desired endpoint and register the exact location first, then get a judgment independent of the selected cue and prior dots. Unavailable truth leaves the relative independent score unobserved, not reversed. This would not establish absolute precision or transfer to any other panel.

## C718–C719: how strongly does the finite P/S role contrast depend on individual types?

The earlier same-length matching compares whether a fixed cue is initial on each member of a pair of admissible types. P and S are historical editorial roles. Keep the types, lengths, roles, and cue fixed, then artificially toggle the initial/not-initial status of one or more existing types. These flags are not editing the observed character or reselecting a cue. The outcome is P-only minus S-only positive pairs under a maximum-cardinality disjoint match. Within a length bin, the difference is the number of paired P positives minus the number of paired S positives, regardless of ordering. Both endpoints of this difference follow by choosing how many positives can enter each role's fixed number of pairs.

| Variants of the old eligible sets | Toggle minimum for some maximum matching to tie or reverse | Toggle minimum for some maximum matching to reverse | Toggle minimum for all maximum matchings to be nonpositive | Toggle minimum for all to reverse |
| --- | ---: | ---: | ---: | ---: |
| H, no omission | 2 | 3 | 3 | 4 |
| Agreement subset, no omission | 2 | 3 | 2 | 3 |
| H, one chosen omission allowed | 1 | 2 | 2 | 3 |
| Agreement subset, one chosen omission allowed | 1 | 2 | 1 | 2 |

The strict and padding normalizations give the same numbers; that is not another independent test. The replay repeats the older omission-only histogram before combining omission and status recoding. These minima are the weakest allowed outcome over possible omissions. The separate result for arbitrary prior removal records the largest required number over the concrete one-removal cases. Neither is a frequency of real letter miscoding or an estimate of the cue's meaning. Candidate type eligibility and lengths were not rederived.

## C720–C722: majority positivity can be forced without three-edition agreement

Use just the existing f102v2 small-panel label pool and the proposed f36r large-page comparison. All three editions recorded zero exact overlap on the proposed page. The three comparison sets of other herbal faces had 28/42, 15/35 and 29/36 positives in ZL, IT and RF respectively. Positive means any exact small-panel label at a candidate face. The matching word or even the set of allowed label tokens can differ between versions. It is not the same as a common diagnosed plant name or a matched true occurrence.

Suppose the same k comparison faces could be independently registered in all three editions. At most 35 can be shared and the aggregate does not identify k. The minimum numbers of positives among the common faces are max(0,k-14), max(0,k-20), and max(0,k-7). A face belongs to one cell according to the editions in which it is positive. The least number positive in two or more editions is max(0,k-20): the first forced two-edition-positive face occurs at k=21. That does not force any *particular* pair of editions to share a positive until k reaches 22 for ZL/RF, 28 for IT/RF, or 35 for ZL/IT. More than one edition recording a potential positive says nothing about the independent accuracy of transcripts.

Even at k=35, zero three-edition-positive faces remains possible, while at least 15 faces are positive in two or more. These are separate endpoints. With no triple positive at k=35 at least 29 faces must be positive in two or more. The replay constructs two anonymous completions with the same common positive counts (21, 15, 28): one with 15 faces positive in at least two and 14 positive in all three, and one with 29 in at least two and zero in all three. An integer histogram enumeration checks the full ranges for hypothetical common sizes. A conditional rank can also be identified: among truly common references RF is guaranteed to record more positives than IT by k=23 and ZL more than IT by k=30; the aggregate did not register those shared counts. The anonymous pool cardinality ceiling does not add a constraint because the three full denominators sum to 113, below 120. Actual face eligibility by length, editorial category, image comparison or original spelling is not reconstructed. No repeat association or interpretation was established.
