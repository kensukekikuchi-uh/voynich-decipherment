# C653–C655: can the strict shape-positive set support both quire parity arms?

This is a follow-up to the frozen C266 and C268 opening-token shape inventories. The question concerns the possibility of a positive control in each recorded parity subset, not phonetics, fixed character values, or plant identity. Quire parity in these summaries is defined from the ZL edition's recorded Q field, with A=1. We do not acquire the body text or assume independent folios or identical metadata across editions.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c266-partial-inventory/expected.jsonl ../c266-partial-inventory/replay.cjs ../c268-outside-examples/expected.jsonl ../c268-outside-examples/replay.cjs | diff - expected.jsonl
```

## C653: the four strict positives exhaust the ZL single-division positives

Beyond the eight example-associated exclusions, the earlier three-edition common sample has four positions at which all versions have a single division and the same normalized spelling. The ZL outside summary has exactly four single-division positions total; hence these two sets coincide within ZL. Before any exclusions, all ZL even-Q positions include only two single divisions. Thus the four shared strict positives include **two to four positions recorded in odd ZL Q, and zero to two in even ZL Q**.

The replay shows both endpoints with anonymous rows: one fixture puts all four shared positives in odd Q, and a second spreads them two to two. Both preserve the original example-exclusion totals, all three editions' eligibility and division counts, and the earlier number of common eligible positions at each three-version positivity level. No identities or spellings are inferred; identical spellings at the already reported four are a compatible equality constraint, not reconstructed data.

## C654: the denominator can be restrained separately, not equated with the number of opportunities in each positive class

There are 59 admitted ZL odd-Q positions in the unexcluded inventory. Of the eight example-associated exclusions, at least two must be ZL odd-Q, since the four excluded single divisions cannot all be contained among the two ZL even-Q single divisions. At least one exclusion must be ZL even-Q, to carry the excluded multiple-division position, which is unavailable in odd Q. Therefore two to seven excluded positions are ZL odd-Q. Among eligible outside positions ZL has 91 and the common three-edition eligible set has 90, so dropping the one position not jointly eligible makes the common denominator range 51–57 odd, 33–39 even in ZL coordinates. These are bounds, not recovered parity marginals.

If exactly two of the four strict common positives are odd, then exactly two are even and both ZL even-Q single divisions are already in the retained set. All four excluded ZL single-division positives must then be odd. In that case there are at least four odd exclusions and the common odd denominator cannot exceed 55. Distinct bounds obtained from the margins need not be attained simultaneously.

## C655: a positive even-Q comparison is not guaranteed by this archive

If only the earlier known opposite-face positive is removed, the three remaining strict positives have at least one and at most three positions under odd ZL Q. Even sampling every position of this same described pool therefore does not guarantee an even-Q positive opportunity. This is a limitation of this specific partial-inventory cohort and its aggregate record, not proof that even-Q text has a different topic or cannot be read. Neither an independent semantic positive nor a held-out reading has been scored.
