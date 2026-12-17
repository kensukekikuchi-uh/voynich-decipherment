# C223-M / C224-B | Could the zodiac overlap be confined to container labels?

**The printed counts allow it but do not show it.** The two subjects are often described as zodiac and pharmaceutical. The latter list includes both containers and plant fragments. To conclude that a spelling shared with the zodiac belongs to a plant, the split by object matters.

## C223-M: how many container labels would it take?

Use the older 299 and 233 observations, 13 shared spellings and singleton breakdown in [C202](../c202-labels/). Seven of the 13 occur only once on both sides; three occur once on exactly one side. Therefore the other three occur **at least twice on the pharmaceutical side**. Placing one occurrence of each shared spelling on a container would not suffice to remove all overlap with the plants. At least 7 + 3 + 2×3 = **16** occurrences would have to be placed there. This bound can be attained under the arithmetic constraints. By contrast, if each container label must have a different spelling, at least three shared spellings would remain on the plant side no matter how many container slots were available.

These calculations were frozen before checking the catalogue counts below. Treat the two pharmaceutical categories as a partition for this question. No particular spelling or drawing is assigned.

|Case|Pharmaceutical labels|Shared types|Possible frequency vectors on these types|Container slots needed to remove all shared types from plants, range across vectors|
|---|---:|---:|---:|---:|
|OLD: older counts without rank assumptions|233|13|681|16–31|
|RANK: old counts conditional on [C212](../c212-ranks/) constraints|233|13|12|16–21|
|NEW0: add a spelling new to both lists|234|13|12|16–21|
|NEW4: add a previous zodiac singleton to the pharmaceutical list|234|14|12|17–22|
|NEW5: add a previously repeated zodiac spelling to the pharmaceutical list|234|14|12|17–22|

The three NEW cases include the RANK assumptions. The reported correction need not have been an append operation. A frequency vector records how many pharmaceutical observations each shared spelling has, sorted without names. All occurrences of a shared spelling must be put on the container side to keep that spelling off the plant side.

## C224-B: why drawing counts do not settle it

Use the explanatory prose in René Zandbergen's [Quire 15](https://www.voynich.nu/q15/index.html) entries f88r through f89v1 in catalogue order and [Quire 19](https://www.voynich.nu/q19/index.html) entries f99r through f102v1. The [illustrations discussion](https://voynich.nu/illustr.html) groups three pharmaceutical bifolios across two quires. Its 57 rows and the numbering of plant fragments count different units, not labels.

|Source|Container pictures checked twice (partial)|Explicit container label counts summed|Plant-fragment label counts summed|Sum of both label classes|
|---|---:|---:|---:|---:|
|Q15|15 (5 entries)|19|65|84|
|Q19|24 (9 entries)|21|129|150|
|Both|39 (14 entries)|40|194|234|

* The picture column is **not a total**. Two picture counts (f88r and f101v) were not independently checked and are left null. The other columns use all 16 entries, treating f101 as one entry per side, not as two entries per side at the fold. The descriptions for f101v include the statement about the fold as well as the 18-label count. A missing field does not mean no drawings or labels.
* For f89r2 the text gives four container pictures but five container labels. Conversely f101r has three container pictures and an explicit statement of **no labels**. In f100r, f100v and f101v no separate container-label count is used; the given totals equal the plant counts. A disjoint exhaustive classification there would leave zero other labels. We record missing separate counts as null, not direct observations of zero.
* **One entry is internally inconsistent if the categories are disjoint.** At f102r2, the separate counts are five container labels and two plant labels. Their sum is seven; the same entry states a total of five. Substituting only that total gives **232**, not the 234 obtained by summing categories. We do not correct the entry.
* Thus 40 explicit container labels (or even the 35 from the other entries after setting aside the inconsistent entry altogether) would be enough even for the largest minimum in the table, **if the catalogue counts belong to the same list**. But the older combined list still uses 233 entries in [the label discussion](https://www.voynich.nu/extra/labels.html). Agreement of one sum with 234 cannot identify which individual entries were counted. Nor does a large enough number of slots establish which ones bear which spellings. No label-level partition, interpretation of a plant name, or evidence of common function follows.

## Exhaustiveness

The combined type count plus shared types equals the sum of the distinct counts on both sides. Subtract singleton counts on each side to fix the sum of numbers of repeated types. Split this sum and retain only cases with enough repeated-token mass to give every repeated type at least two occurrences, with either zero such types and mass zero or positive repeated count and enough mass. Of the three shared types singleton on exactly one side, choose how many are singleton on the zodiac side. The required numbers drawn from the singletons and from the repeated types on each side are then fixed. Choose the repeated frequencies contributed by the shared pharmaceutical types. There must be enough residual mass to accommodate every private repeated pharmaceutical type; if there are none then nothing can be left. In the restricted case the known larger frequencies have individual capacities. Shared and private types can be assigned by this partition, independently choosing the names of representatives within each required class. The conditional append variants require an unused type of the specified class on the zodiac side when not entirely new.

Each shared spelling that disappears from the plant side costs every occurrence it has in the pharmaceutical list. To remove the largest possible number, select the lowest costs first. With a prohibition against repeating labels on different container slots, only those of cost one are removable. The budget is a cap, not an exact count. These bounds concern whole-label spellings, not readings or physical identifications.

## Reproduction

From this folder, with the C202 and C212 sibling aggregates available, run offline under Node.js 18+:

```sh
sha256sum -c SHA256SUMS
node check.cjs --toys
node check.cjs --full
```

The small tests directly compare 9,164 nonempty cross-list matchings across small lists, 7,832 combinations of their restrictions and append rules, and 66,962 choices of container subsets across 138 small frequency vectors. The main calculation and offline packaging checks were run with in-memory files in V8. A second implementation reproduced all five records, including the vector digests, byte for byte. Some search excerpts omitted the first part of a multi-line sentence. The classification clauses themselves, rather than differences inferred from totals, were checked separately by a second reader. The catalogue review is a check of prose, not an independent count from illustrations. No manuscript examples, images or transcriptions are included.

The single line of expected.jsonl gives records [scenario, vector count, digest, number of shared types, range of total pharmaceutical occurrences on shared types, range of once-occurring pharmaceutical types among the shared types, curve with free repetition, curve with distinct container spellings]. Digest: SHA-256 over the distinct ascending frequency vectors sorted lexicographically by integers and serialized as a compact JSON array with LF. Each curve gives the sharp minimum number of shared types remaining on plants for a **cap** of 0 through 32 container assignments. The minimum at a larger cap cannot increase. In counts.json each entry gives [folio, container pictures, explicitly counted container labels, plant labels, separately stated total when used]. The script checks arithmetic and fingerprints; it does not authenticate a source.
