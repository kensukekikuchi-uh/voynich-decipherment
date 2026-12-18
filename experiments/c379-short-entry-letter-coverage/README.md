# C379–C383: how much of a short note's spelling appears in the ordinary text?

**The individual letters of all six shared f75r short entries occur in the body sample, but some sequences of three letters do not.** Three of the four single-word entries still have a missing triplet even after adding all visible letter fragments from both historical H and V body records. That is a limit on lexical overlap, not a different-language diagnosis: authentic known Latin names can also have triplets absent in the chapter where the name belongs.

## Hold labels and fragment rules fixed

Use the same six complete L entries from the [held f75r historical file](https://voynich.nu/q13/f075r_tr.txt) with identical H/V spelling at the same L number. After removing simple editorial comments, admit a literal L line only when its words contain lowercase ASCII letters separated by dots and end in `=`; a `!` within an L word excludes that reading. A separate cohort check admitted 6 H and 7 V readings, or 7 H and 7 V if `!` was removed symmetrically in L as well. Both policies yielded exactly the same six shared (L number, spelling) pairs, not just the same count. They include four single-word entries and two multiword entries with four word slots in total. A short-entry word is not automatically a name of a particular object or one verified piece of the modern catalogue's ring text. H/V are historical versions of one manuscript page; they are not independent readings of meaning.

For the P comparison only, strip bang inside eligible letter segments as synchronization padding under the source family's documented convention; never fill a percentage mark or guess an unreadable letter. Strict P words must have dots on both sides within one owned physical fragment, no splitting an impure token or crossing a comment. The comparison starts with the 102 word types present in both H and V on the same numbered P row. No common within-row ordinal is required. Figure labels, units, and versions are separate.

## New letter sequences under that strict rule (C379/C380)

Count overlapping unigrams, bigrams, and trigrams wholly **inside each word**. For ordinary controls, take each shared P word of the same length as a query word in each numbered P row where known, and withhold that row when scoring its coverage. The ordinary reference omits its own row, so it has *less*, not more, opportunity than the pooled L reference. Length matching is not a randomized trial. Controls can recur as alternatives for several queries, contributing several denominator entries.

| Single-word L and ordinary counterpart | Spellings examined | Any unseen bigram | Any unseen trigram |
| --- | ---: | ---: | ---: |
| L word slots | 4 | 4 | 4 |
| Shared ordinary same-length row/word controls | 240 | 24 | 40 |

No L slot has an unseen single letter under the joint pool. There are five unseen bigram positions among sixteen and eight unseen trigram positions among twelve for the four single-word labels. Multiword-entry slots have two unseen bigram positions of thirteen and three unseen trigram positions of nine.

Could these particular constituent letters be rearranged into recorded-looking chunks? Enumerate the distinct literal-character orders (no character relabeling) for each eligible L word. Of 420 orders across the four single-word slots, only two of one slot have every bigram in the joint P inventory; no ordering has every trigram in it. This is a constraint on a small empirical survey, not evidence that labeled words use a separate alphabet or that letters are usually scrambled.

## Expand the P evidence without reconstructing words (C381/C382)

Allow all clean P words in either H or V: the union has 128 types. Also check a deliberately more permissive inventory of any maximal visible letter-bearing run after removing synchronization padding, including pieces touching physical-fragment ends or adjacent to other excluded marks. Do not join across marks, comments or fragments. This is a 215-type letter-run pool, **not** an additional dictionary of whole words. It includes all strict P words as a sanity check.

| Literal reference inventory | Single-L slots with an unseen trigram / 4 | Their unseen positions / 12 | Multi-L slots with an unseen trigram / 4 |
| --- | ---: | ---: | ---: |
| Strict shared on the same numbered P row | 4 | 8 | 3 |
| Strict H/V union | 4 | 7 | 2 |
| Maximal visible H/V letter-run union | 3 | 5 | 0 |

The multislot pattern responds to inclusion criteria, while the single-word differences partly persist. Counts only describe visible historical recorded strings, not unobserved ink, different-language probability or passage meaning.

## Same known language can still give unseen name triplets (C383-N)

Use the [fixed Macer edition](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer_complete.json). The known association is the indexed chapter and its editorial name; apply the same historical control normalization and first-body-word exclusion as C339. Among the 34 names that do not occur literally in their own chapter, **22** have a trigram absent from their own chapter's ordinary body (58 such positions out of 204). Using only the other chapters’ bodies, **12 of the same 34 names** have at least one absent trigram. The latter is a much larger pool, not a matched control for association effect. This example shows why a literal or fragment-pattern miss for a short entry does not by itself imply a different language or an absence of related subject matter.

## Offline reproduction

With Node.js 18+, Bash and sha256sum:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
node replay.cjs "$DIR/f075r_tr.txt" "$MACER_JSON" | diff - expected.jsonl
```

The wrapper verifies canonical numbered f75r records and the exact prior Macer digest before scoring. In C379/C381/C382 the arrays list [slots examined, exposed ngram positions, slots with any unseen, unseen positions]. C380 gives [eligible slots, actual printed order passes, any order passes, enumerated orders, passing orders] for bi-, tri-, and joint constraints. C383 compares own and other chapter pools stratified by exact own-name presence. The wrapper ran through in-memory file/hash/stdout adapters. No raw letters, word strings, actual output permutations, manuscript transcriptions, images or original headings are distributed.
