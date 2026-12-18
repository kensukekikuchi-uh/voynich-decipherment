# C483–C487: distinguish local letter-window coverage, reference inclusion and repeated controls

Visibility of the short-entry substrings changes with the reference pool. It does not determine that a word is present, that it has a different language, or that an editor provided an independent reading of a meaning. New calculations below use only the paired aggregate and the method source from the earlier audited C379–C383 release.

Run `sha256sum -c SHA256SUMS`, then `node replay.cjs ../c379-short-entry-letter-coverage/expected.jsonl ../c379-short-entry-letter-coverage/replay.cjs | diff - expected.jsonl`, using the two hash-pinned C379–C383 release files. The earlier replay is not executed. It does not load the historical transcription, any original word, or the Latin edition.

## Non-nested known-source reference pools (C483)
In one known Latin edition, use the same 34 title slots whose complete heading is absent from its own normalized body, and their 204 within-title trigram positions. The earlier audit finds 58 triplet-position misses in the own-chapter pool and 17 in the pool of all other chapters. These refer to occurrences at fixed within-title positions, not a count of distinct trigram strings. The two corpus pools need not be subsets of each other. A trigram position remains missing under their union only if it belongs to both missing-position sets, so 0–17 missing positions could remain and at least 41 of the 58 own misses are visible in the other pool. At the title-slot level, 22 of 34 have an own-pool missing triplet and 12 have an other-pool missing triplet; the number with an own gap but no other gap is 10–22, and the reverse count is 0–12. A slot with a gap in each pool may have its gaps at different positions and then no gap in the union. These are non-nested overlap bounds, not recovered case identities.

The 43 titles that occur literally in their own normalized body necessarily have all their own triplets there. Their 17 missing other-pool positions become covered when their own bodies are allowed. In the 34 literal-absent cases, 12 have no counted own triplet gap despite the whole title being absent, and the other-body pool misses no counted unigram or bigram position. Thus neither positive local coverage nor mixed misses establish literal name presence. This arithmetic does not separate subject association from unequal corpus opportunity.

## Exact directional pooling of the same historical positions (C484)
For the f75r label slots, the six same-number H/V-shared L entries stay fixed. If h and v are the missing-position counts under H and V pools, then u under their union is the size of the intersection of missing-position sets. Exact H-only and V-only visible counts are v−u and h−u. These formulas apply to **positions**, not to the coarser categories “at least one thing missing from a word.” C381 uses clean whole-word interior runs; C382 adds permitted maximal visible fragments without crossing barriers.

| Slot role and reference | H-only visible trigram positions | V-only visible trigram positions | Invisible in either |
| --- | ---: | ---: | ---: |
| Single-word slots, clean H/V | 1 | 0 | 7 |
| Single-word slots, visible runs | 1 | 0 | 5 |
| Words in multiword slots, clean H/V | 0 | 1 | 2 |
| Words in multiword slots, visible runs | 1 | 0 | 0 |

For the multiword cohort the contribution reverses **in the counts**, not at an individual position: the earlier V-only position becomes visible in both, while a different previously invisible position becomes H-only. For single-word positions, the one H-only count could persist at the same position or move as the larger pools cover different previously invisible positions. These are not editorial accuracy rankings or independent readings of the manuscript.

## Enlarging the inventory and changing order are distinct (C485)
In the single-word cohort the union misses the same three counted bigram positions before and after adding visible runs: the inventories are nested and the missing count is unchanged. The union instead recovers two previously missing trigram positions. Each newly covered trigram lies in a visible run and contains its two constituent bigrams. Both of those bigrams were already covered in the strict union because no queried bigram gains coverage in the widening. The changed opportunity concerns their longer local arrangement, not addition of previously unseen constituent bigrams.

All four single-word and all four multiword-entry word slots were eligible for the earlier C380 trigram permutation test (length at least three). In a single fixed pool, coverage of all within-word trigrams implies coverage of all within-word bigrams in those slots. With the visible-run union one printed single-word slot passes both requirements, although no one of its cohort's 420 tested slot/order choices passed both in the smaller joint reference. This says at least one order is now possible, not how many. The smaller inventory did permit two bigram-only choices and neither was a printed order; they remain available and the new printed pass gives at least three bigram-feasible slot/order choices in the widened inventory.

For the four multiword-entry word slots, two of 402 slot/order choices met both tests at the smaller reference, only one of them printed. Because both requirements pass in the printed orders of all four slots after widening, at least three additional printed slot/order choices are now feasible. The enlarged pool thus permits at least five such choices but its full permutation count was not rerun. A possible order in the arithmetic does not identify ink order, a pronunciation, a way of writing these entries, or their meaning.

## Remove repeated ordinary controls without reopening the source (C486–C487)

C379 queried its same-number H/V joint full-word P pool once for each length-matched L word slot. P words are distinct within a numbered record, and a control's reference excludes that record. A control indexed by (numbered P record, normalized word) thus keeps the same outcome when queried again by a different L slot of the same length. It can also reappear in **both** slot cohorts at any shared length. Equal words in different P records are not merged.

For each four-slot cohort, enumerate sorted lengths in 3–8 using the audited C380 eligibility, their total characters, and the sum of the distinct within-slot permutation counts. For a length ℓ these possible counts are ℓ! divided by the product of the factorials of the integer partitions of ℓ. No individual word or length assignment is reconstructed. This gives four single-word length multisets and two multiword-component multisets. If a length occurs m times in a cohort and has q distinct ordinary controls, its contributions are m q to the weighted record count and ℓ m q to the weighted character count. The same q must serve both cohorts for shared lengths. Only two pairs of possible multisets survive: (3,4,6,7) with (3,3,5,6), or (5,5,5,5) with (3,4,4,6). There are seven and nineteen count vectors respectively. In the first pair the cohorts share 30–120 distinct ordinary controls, in the second pair none. These are not counts of independent observations.

For a window order n, let v of the q controls at each length have at least one missing window. Their total missing window positions are v plus an integer between zero and (ℓ−n)v. Both v and the missing-position count must be shared across cohorts wherever the control length is shared, because the reference is identical. For n=2 and n=3 separately, match both cohorts' frozen totals of weighted control records, characters, records with a gap, and window positions with a gap. All 26 count vectors remain separately feasible for both orders in this aggregate model. The unweighted ordinary rate divides the number of distinct controls with at least one gap by the number of distinct controls in that cohort.

| Cohort and window | Label slots with at least one gap | Unweighted ordinary gap-rate bounds |
| --- | ---: | ---: |
| Single, bigram | 4/4 | 1/10 exactly |
| Single, trigram | 4/4 | 1/6 exactly |
| Multiword component, bigram | 2/4 | 5/155 to 9/104 |
| Multiword component, trigram | 3/4 | 10/149 to 20/104 |

The bounds are exact endpoints for this per-order count relaxation, not claims that its endpoint allocations can be realized in an actual text. We did not require joint unigram/bigram/trigram gap patterns or cross-word substring consistency. It is still impossible for same-length control repetition **alone** to close the observed gap in this fixed sample. Labels use the full joint P reference and ordinary controls exclude their own record; this asymmetry remains, along with reference breadth and the small four-slot cohorts. These are descriptive ratios, not significance tests, independent replications, manuscript plaintext or evidence of different languages.
