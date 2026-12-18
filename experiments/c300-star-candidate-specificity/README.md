# C300–C302: can the fourteen-unit inventory pick out the proposed constellation label?

**No. On this foldout, at least two other star-label positions pass the same three-witness, five-letter coverage test as the proposed constellation label.** In the historical record that agrees with the catalogue spelling, every one of the 120 orderings of the target's five letters is divisible by the fixed written inventory. For these three target records specifically, coverage cannot distinguish letter order, pronunciation or meaning. Other written strings can be order-sensitive.

## What was proposed, and what was tested?

In [Bax 2014, pp. 19–21](https://stephenbax.net/wp-content/uploads/2014/01/Voynich-a-provisional-partial-decoding-BAX.pdf#page=19), the argument begins with earlier proposals about the seven-star group's identity and its neighbouring word referring to its **parent constellation**. The exact name need not be its Latin form. The author then discusses approximate sound choices in light of this possibility, a previous tentative reading, and glyph similarities. The proposed ending has a further argument deferred elsewhere and is not forced here. On p. 21 he explicitly qualifies individual proposed readings as speculative on their own. This is not a blind prediction of the name using a previously established complete key. It describes the order of argument in the paper, not the private chronology of the author's work.

The [Q09 catalogue](https://www.voynich.nu/q09/index.html) and the [historical r3 locus file](https://www.voynich.nu/q09/f068r3_tr.txt) let C285–C288 distinguish the star group (f68r3.X.1) from the curve beside it (X.2). The target spelling in V matches the five-character catalogue candidate; H and U agree with each other but differ at the last character. Neither object identification nor a reading in a foreign language is re-established here.

C300 fixes the same fourteen **written units** as C266/C290. A whole label passes when every dot-separated word can be divided fully into those units, with no skipped characters and without erasing a word boundary. We examine the target separately from all 63 numbered individual-star comparison labels on the same folio: S on [r1](https://www.voynich.nu/q09/f068r1_tr.txt) and [r2](https://www.voynich.nu/q09/f068r2_tr.txt), and the ten other star X positions on r3. X.2 is the curve and is not scored. Historical witness codes are accepted only as labelled and are not independent manuscripts.

## Within each witness (C300-B)

| Historical record | Other labels: covered / admitted | Among five-letter single words | Target: distinct letter orders covered / possible |
| --- | ---: | ---: | ---: |
| H | 5/55 | 2/8 | 60/60 |
| U | 7/50 | 3/8 | 60/60 |
| V | 8/52 | 3/8 | 120/120 |
| R | 2/20 | 1/3 | No target record |

Every target letter in H, U and V is already a permitted **one-letter unit**. Thus every distinct order passes, including orders with no proposed astronomical reading. H and U have fewer distinct orders because their target form repeats a letter. This is a deterministic consequence of this partial inventory, not a test of whether order matters in the actual writing.

## Does requiring H, U and V to pass together make the position unique? (C302-J)

After the single-witness counts, but before looking at their overlap, we fixed the joint rule: H, U and V must each have a usable five-letter single word at the same position. Do **not** require spelling identity: the proposed target would fail this stricter rule. Score how many of the three written words are fully divisible, without using the picture or proposed name to grade them.

| Panel | Other positions | Three usable five-letter words | Number of positions with coverage in 0 / 1 / 2 / 3 witnesses |
| --- | ---: | ---: | --- |
| r1 | 29 | 4 | 3 / 0 / 0 / 1 |
| r2 | 24 | 3 | 1 / 1 / 0 / 1 |
| r3 | 10 | 1 | 0 / 1 / 0 / 0 |
| Total | 63 | 8 | 4 / 2 / 0 / 2 |

The target passes in **three of three**, and so do **two of eight** comparison positions meeting the common length and admission conditions. The criterion selects at least three positions including the target. This is not a probability that a proposed name is true. These are selected label records on one physical folio; J was added after looking at marginal counts. Exact writing-unit coverage, which does not specify how to pronounce even one letter, cannot establish the proposed meaning.

## Offline reproduction

With Node.js 18+, Bash and sha256sum:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
node replay.cjs "$DIR/f068r1_tr.txt" "$DIR/f068r2_tr.txt" "$DIR/f068r3_tr.txt" | diff - expected.jsonl
```

The same canonical historical label-record and inventory digests are checked as in C287 and C290. Remove simple brace comments, trim, then require complete lowercase dot-separated words and a final equals marker; ambiguous/incomplete records are **missing**, not negative readings. In JSON the C300 controls and permutations arrays give [eligible total, passing], and the C302 histogram is ordered by 0–3 passing witnesses. The aggregate wrapper was exercised with in-memory filesystem/hash/stdout adapters, not a shell process. No historical labels, manuscript images, famous-word phonetic tables or manuscript transcriptions are reproduced.
