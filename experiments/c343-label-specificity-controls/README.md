# C343–C346: a small spelling allowance does not link the shared short f75r entries to its ordinary text

**Of the six shared legacy f75r L entries, none of the five length-comparable cases matches ordinary P writing by exact form, one literal letter change, or within-word anagramming.** Multiword opportunities are particularly scarce. A separate control with known chapter names shows that relaxing spelling can add some correct locations but many false ones, even when the language and names are known.

## f75r indexed text, not a known caption meaning

Use only the historical [f75r file](https://voynich.nu/q13/f075r_tr.txt). The six L entries are complete lowercase dot-separated words in both H and V with final equals, after simple comment removal, and they agree exactly in spelling at the same L number. Both source codes belong to historical versions of **one manuscript**; some V forms in P were corrected with reference to other versions. The older L group is not mapped item by item to particular physical ring text, figures or objects. No such mapping is assumed.

For the P comparison, use clean internally dot-bounded words in an owned physical fragment, as in C310. Keep a complete tuple **only** when both H and V contain it with the same spelling, word order, boundaries, and numbered P row. An item counted is a (numbered row, whole tuple) pair, not every repeated occurrence inside a row. Match ordered word-length vectors before testing. One letter replacement is literal, at exactly one position across the whole tuple; it does not allow changing a boundary, erasing a mark, or changing any other letter. The anagram condition retains actual ASCII letters and allows reordering only within each corresponding word, not a new label-to-sound key.

| Common L queries | Queries | With any length-compatible P tuple | Length-compatible row/tuple comparisons | Exact / one literal substitution / anagram-only |
| --- | ---: | ---: | ---: | --- |
| One word | 4 | 4 | 236 | 0 / 0 / 0 |
| Multiple words | 2 | 1 | 2 | 0 / 0 / 0 |

Ordinary P alternatives of the same word-length vector give a local background. For each distinct row/tuple as pseudoquery, only **other** numbered P rows are allowed as neighbours. This distinguishes repetition of an ordinary word from a label matching a separate textual role. The same pool can be counted for more than one real query, so 236 is not an independent-observation count.

- **One-word controls:** 204 of 236 pseudoqueries have a one-substitution neighbour. Among the 64 with no exact copy at another numbered row, 48 have one. This does not match the real L entries exactly on frequency, since a P pseudoquery always has its own known P locus and the L entries do not.
- **First/last-letter restriction:** only one of the four one-word L queries even has compatible ordinary alternatives sharing both fixed endpoints. There are twelve such alternatives, all non-singleton and all with at least one one-letter neighbour elsewhere in the full same-length pool. No P control is both endpoint-compatible and a singleton. The combined sensitivity has no comparison.
- **Multiword controls:** only two pseudoqueries; neither has a one-letter neighbour. Excluding exact matches, **no** ordinary single- or multiword pseudoquery has an anagram-only match at another row. A zero anagram match for L is not special relative to these controls.

None of these results shows that an L entry cannot be a paraphrase, a name not repeated in running text, or present in unread/untested manuscript material. No membership in a known language is tested.

## Known indexed names in one Latin edition (C346-N)

Use the pinned [Macer digital text](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer_complete.json). The known link is the indexed chapter name and **its own chapter**, not a plant depiction or a universal requirement to repeat that name inside a chapter. Compare all 77 chapter names to all chapter bodies, dropping the first normalized word both to reproduce C247 and avoid incidental heading copies. Normalization is lowercasing, stripping marks and mapping v→u and j→i.

| Lookup | Correct chapter only | Correct and other chapters | Other chapter(s) only | No match | Wrong name–chapter pairs |
| --- | ---: | ---: | ---: | ---: | ---: |
| Exact L | 32 | 11 | 2 | 32 | 18 |
| Same letters, any order (including exact), I | 32 | 11 | 2 | 32 | 20 |
| Up to one literal substitution H | 31 | 15 | 7 | 24 | 54 |
| Same anonymous occurrence profile U | 0 | 72 | 5 | 0 | 5,135 |

Among the 34 names not retrieved in their own chapter by literal exact form, anagram I recovers none; H recovers three (one uniquely); unconstrained identity profile U recovers 29 but all with alternatives. U uses one-to-one relabeling separately within each candidate word, and retains only the anonymous multiset of frequency counts. These false retrievals do not imply that a plant is never discussed in a different chapter. The known-text exercise measures chapter retrieval for one edition and one set of indexed names; it cannot rule in or out a Voynich label.

## Reproduce offline

With Bash, Node.js 18+ and sha256sum:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
node replay.cjs "$DIR/f075r_tr.txt" "$MACER_JSON" | diff - expected.jsonl
```

The script pins f75r canonical numbered record data and the Macer exact 127299-byte SHA before parsing. Only count summaries are distributed. No original page, manuscript or printed text fragments, original labels, specific positions, character assignments or translations are included. The wrapper was exercised via in-memory file/hash/stdout adapters, not an external shell.
