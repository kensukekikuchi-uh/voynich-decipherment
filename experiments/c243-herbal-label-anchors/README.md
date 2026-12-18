# C243-H to C246-H: trace a proposed herb illustration to a textual prediction

**Two catalogue numbers can be linked to exact plant-label loci, but neither label recurs unchanged in the proposed large herbal page's admitted running prose in any of three transcriptions.** The frequently cited fragment 203 has no corresponding plant label in the checked ZL editorial annotations. This does not identify or refute a botanical subject. It narrows a testable claim about exact strings.

## Illustration and label are different records

The [illustration catalogue's pharmaceutical discussion](https://www.voynich.nu/illustr.html) attributes its fragment numbers to Th. Petersen's numbering. The [quire 19 catalogue](https://www.voynich.nu/q19/index.html) proposes that certain small drawings resemble larger herbal drawings. These are existing visual proposals, not blinded matches or known plant names. Using these two sources with ZL's editorial notes, not the spellings, gives:

| Small drawing | ZL annotation and type | Admissible plant-label address |
|---|---|---|
| f102r1 #203 (suggested counterpart f37v) | 203a is a container label (Lc); the page's only plant-fragment label (Lf) bears 201b. | No recorded Lf for 203; not proof that ink is absent. |
| f99r #94 (suggested f96v) | 94a is Lc, 94b is Lf. | f99r.46, not f99r.45. |
| f100r #116 (also suggested f96v) | 116 is attached to an Lf. | f100r.2. |

A nearby numeral, a page number, and the order of fragments alone were not used as mappings. The program rechecks the five specified annotations against the pinned ZL file. It does not inspect images or prove the catalogue's visual judgements. On the two admitted addresses the plant label consists of one pure word in each edition. Neither occurs in the pure P0 words of f96v (ZL: 50 words; IT: 61; RF: 52). We tested occurrence anywhere among those words, not alignment to some unknown location.

## An assignment-free ceiling

For all nine visual proposals listed for the final four small-herb panels in the catalogue, allow **every** plant-fragment label word on the panel to act as candidate, even if belonging to another plant. Search anywhere in the large page's P0 text. This deliberately gives literal recurrence more chances. It does not assume every fragment is labelled.

| Source panel | Proposed target pages | Lf loci | Admitted source words ZL / IT / RF |
|---|---|---:|---:|
| f102r1 | f37v, f1v | 1 | 1 / 1 / 1 |
| f102r2 | f47v, f32v, f53r, f18v, f23r | 2 | 2 / 2 / 2 |
| f102v2 | f36r | 19 | 16 / 16 / 17 |
| f102v1 | f19r | 8 | 7 / 8 / 8 |

There was no exact match for any of the nine pairs in any edition. These are nine proposals about the same manuscript, **not 27 independent experiments**. Within C244-B the face pairs and parsing were fixed before scoring. C246-H is a distinct direct-label follow-up to proposals previously documented in C200; the catalogue and transcription metadata were used to select the addresses before viewing their readings.

## Does a mismatch distinguish the proposed targets?

C245-R was designed **after seeing those nine zeros**. For each pair, exclude all nine target faces and take all other numeric herbal faces whose header says H, with the same Currier letter as the target and 75%-125% of its admitted word count. For each target count how many eligible reference faces contain any source-panel label word.

For the first seven proposals, no comparison face matched either: zero matches among 25 to 59 candidates per comparison, depending on the target and edition. Thus an absent match there does not distinguish the proposed face from these alternatives. For f102v2 the corresponding figures were 28/42 (ZL), 15/35 (IT), 29/36 (RF), versus zero on f36r. For f102v1 they were 1/57, 3/59, 0/57 versus zero on f19r. The reference inventories may recur across comparisons, and these are not probabilities that illustrations were misidentified. A source inventory with many labels is much more permissive than a specific image-linked label.

## Method and reproduction

Use the same three [pinned transcription files](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw) as C239-C242; the replay checks byte length and SHA-256. Use numeric r/v faces (optional numeric panel suffix), numeric locus, any one-character selector, Lf for a small plant label and P0 for body text. Remove editorial comments and paragraph tags, turn explicit internal breaks into periods, split only on whitespace and periods, and keep only whole lowercase ASCII tokens. Do not repair punctuation, concatenate uncertain spellings or allow root/inflection changes. For the two direct label tests require exactly one token, entirely pure. Use matching locus addresses across editions; these are not three independently verified physical registrations.

From this directory in Bash with Node.js 18+, DIR containing the already obtained inputs:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
for f in ZL3b-n.txt IT2a-n.txt RF1b-er.txt; do node replay.cjs "$DIR/$f"; done | diff - expected.jsonl
```

Each output line is [edition, nine rows, two direct-label rows]. The nine rows have [small face, large face, small Lf loci, admitted small words, admitted large words, shared types, matched small-word occurrences, [eligible reference faces, matching reference faces]]. Each direct row has [one pure token, admitted large words, exact occurrences]. No original spellings, pictures, or full transcriptions are included.

C244 was independently executed against the approved files. For C245 and C246, the lead ran separately written code on the hash-verified bytes the lead already held. The code author did not execute those checks on the inputs. The published offline wrapper was exercised in memory with file, hash and stdout adapters, not as an end-to-end shell invocation. Omitted/uncertain words, editorial choices, name variants, inflection, different languages or different functions for names and prose are not excluded.
