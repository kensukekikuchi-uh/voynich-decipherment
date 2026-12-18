# C368–C370: what the figure-interruption annotation actually adds

**The legacy f75r editors marked 30 numbered places with `-{figure}`.** At 17 of those numbers, a tag is followed by more letter-bearing text in the same physical file fragment; 13 have no following text in that numbered record. Allowing a clean word sequence to cross a single internal tag does not reveal a repeated short L phrase.

## Documentary scope

[Stolfi's 1.6e6 release description](https://www.ic.unicamp.br/~stolfi/EXPORT/00-EXPORT/98-12-28-interln16e6/) says that annotations around a hyphen can record large spacing or interruptions, and that a figure/defect can also terminate a line earlier than usual. Its examples are not an automatic identification of every mark or file. Our source is the same [held historical f75r file](https://voynich.nu/q13/f075r_tr.txt), whose conventions are compatible with the old documentation; we did not compare it to complete archive bytes or inspect the ink. A copy of an editorial tag in four layers is not four independent image observations.

## First classify the tag, then consider a comparison (C368/C369)

Only the six predeclared simple tag names `plant`, `fold`, `gap`, `fig`, `figure`, and `vellum` immediately after a hyphen or equals are eligible. In four legacy P records H, C, F, V the only observed eligible combination is literal `-{figure}`: 119 appearances across four historical layers at 30 numbered P positions.

| More text in the same numbered record | Distinct positions | Header/physical-fragment meaning |
| --- | ---: | --- |
| After the tag, in the same physical fragment | 17 | Does not terminate the available physical fragment's written text |
| Only in a subsequent owned physical fragment | 0 | No evidence for this case in the held file |
| No further letter-bearing text | 13 | Ends the available evidence for that numbered position |

Sixteen of the seventeen same-fragment positions carry the tag in all four layers (one in three); all thirteen with no following text are marked in four layers. These count archived physical fragments after the appropriate header, not original offset coordinates or rules about actual word boundaries.

## Only cross the internal tag, not a physical break (C370-G)

Use H/V separately. Clear only the documented-compatible padding marks inside otherwise valid letter-bearing tokens and treat a single internal `-{figure}` as a *word boundary for this comparison*. Keep strict ordinary dot markers on either exterior, and every other internal word boundary is a literal dot. No joining fragments, passing other tags or uncertainty, or inventing symbols. Compare to complete cleaned **multiword** entries in the legacy L group. Its assignment to physical names or to the modern catalogue's ring is not known item by item.

| Legacy comparison | Admitted multiword L | With any crossing window of same ordered word lengths | Comparable cross-tag windows | Complete matches |
| --- | ---: | ---: | ---: | ---: |
| H | 3 | 2 | 3 | 0 |
| V | 3 | 2 | 3 | 0 |
| L and crossing tuple shared H/V at same respective legacy positions | 2 | 1 | 1 | 0 |

There are 17 distinct eligible two-word crossing row/tuples in H and 16 in V before restricting to the L length vectors. This is a small additional opportunity set, not proof that a needed phrase cannot appear elsewhere, that the figure has no text, or that the underlying language is not present.

## Offline reproduction

With Node.js 18+, Bash and sha256sum:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
node replay.cjs "$DIR/f075r_tr.txt" | diff - expected.jsonl
```

The wrapper pins the relevant canonical numbered historical record and owned fragment digest. C368 strata report [tag events, distinct numbered positions], C369 events are ordered [same fragment, later owned fragment only, none], and C370 arrays [L queries, length-opportunity queries, crossing-hit queries, length-compatible comparison windows, complete hits]. Exercised in memory with file/hash/stdout adapters. No raw manuscript letter, labelled object, per-position source phrase, image or original transcription is distributed.
