# C100 | What survives a change of transcription or paragraph boundary?

**Finding.** Two other transcriptions reproduce the locations of all eight proposed markers in the seven lines at f105v.32–38 and the reported length of 361. None of the three tested transcriptions reproduces that entire displayed string. Nor can we identify the author's 330 paragraph boundaries from these files. Across the entire section, allowing the two proposed extra spellings makes a large difference: a shortage of a single literal marker under the broad reference extraction is **not** a shortage under the primary conservative test. These are necessary conditions, not readings.

## Inputs and scope

The reference is [J. Stolfi, draft dated 2026-02-10](https://www.ic.unicamp.br/~stolfi/EXPORT/projects/papers/voynich/2026-02-10-sps-is-sbj.pdf), §§2.1, 3, 4 and Fig. 7 (C98; PDF SHA-256 0bc5c02e427307514eaa049f7f264869ae85f20827eb719fbc847ddac5fa5160). The paper describes an edited composite Chinese file, 359 entries, with 主 398 times and 主治 338 times, and a manuscript section with 330 paragraphs, 1,061 lines and 306 matches of daiin. Its files were **not** available for exact replay. Do not interpret differences below as arithmetic mistakes by the author. This is a follow-up on the same published example and the same manuscript, not a blind discovery.

* Chinese comparator J0: [中醫笈成, 神農本草經](https://jicheng.tw/tcm/book/%E7%A5%9E%E8%BE%B2%E6%9C%AC%E8%8D%89%E7%B6%93/index.html), the Sun reconstruction with the edition's attributed source; [rights statement](https://jicheng.tw/tcm/copyright.html). The archived HTML is not supplied. Its fixed input is 921,131 bytes, SHA-256 a4c4a36fb4a5f2b14a067cf3d8d441e8f17abee02335de01ae8f11d9a491d317. The classical text, site edits, descriptions, and any third-party materials are distinct. No images or medical use are part of this test. Only J0 is used; a previously examined Wikisource Sun-edition page differed in file hash on a subsequent request and was not used in this computation. A changed page wrapper need not mean changed text.
* MS inputs: [pinned transcription files](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw) ZL3b-n.txt, IT2a-n.txt and RF1b-er.txt. Their hashes are checked in the script. See the [IVTFF specification](https://www.voynich.nu/software/ivtt/IVTFF_format.pdf). These are not three independent manuscripts.

## A3: a separate Chinese reference

Use direct children of the main HTML element in document order: three volumes, with 144/113/102 entry headings and the two named appendices excluded. Take the first block, never substituting a later one. B is a broad comparison: all 359 first blocks, including possible annotation material. U keeps only the 259 with no first-block mark of citation or annotation under the explicit tests in the script. Q, the conservative comparator, additionally requires that every remaining block be source- or comment-marked (231 items). This is neither a random sample nor a verified critical edition. Count the specified Han ranges, without script conversion, with the heading (1) or without it (0). Consecutive 主治 is checked after punctuation removal. No medical interpretation is made.

B1 has 389 occurrences of 主 but **zero** of the adjacent pair 主治. The published example is 108 retained characters with nine 主 and one entry longer. Q1 keeps 8,324 characters and 264 主; now the 108-character entry is uniquely longest. The marker counts were unchanged when headings were dropped. The absence of this exact two-character spelling says nothing about absence of a concept.

## B: positions and coverage

Use f103r to f116r, excluding f109 and f110, through numeric locus 30 of f116r. The 23 faces have 1,064, 1,063 and 1,064 P loci respectively (ZL/IT/RF). Resolve bracket alternatives to first (L) or last (R), mark a three-digit extended unit, a question mark or an apostrophe as one unmatchable # each, remove angle-bracket markup and keep lowercase ASCII and #. No space or line-boundary constraint within a segment. Z and I transfer paragraph boundaries from ZL and IT using the same face and numeric locus identifier; they have 283 and 287 pairs of start/end tags. RF lacks such tags. Exclude a transferred paragraph if its required locus is missing. Use only P0 lines (0), or include Pc and Pr (A). F ignores paragraph tags and joins a face. This upper comparator can add occurrences at junctions. The editorial marks are not painted paragraph stars.

In the 24 transferred-boundary conditions, 282–287 paragraphs survived. Some are very long merged blocks, not the candidate seven-line maximum. In whole-face A, the literal counts are ZL 315 or 316, IT 302 and RF 315. Merely breaking the same IT lines into paragraphs cannot produce 306. Tested directly at f105v.32–38, ZL and RF reproduce all five daiin, two dair and one laiin start offsets as well as length 361. IT has 362 characters and the five daiin offsets agree, but not all eight. No full normalized string matches the C98 Figure 7 SHA. Marker positions must not be mistaken for character-for-character identity.

## C: remove paragraph-boundary assumptions

Make every possible within-face partition into consecutive blocks of one to seven retained lines, with exactly 330 blocks overall. N uses no other size rule. P adds 10–19 blocks per complete face and 1–19 for f116r. The cut may not fall inside a line. S accepts only daiin, V also accepts dair and laiin, and U credits any segment with # as potentially satisfying even the largest threshold. Extra hits are free. Interval scheduling by earliest finish counts the maximum number of non-overlapping hits. For each threshold t in 1/2/3/9, a prefix DP over each face and its block count maximizes blocks meeting t. A second DP distributes the 330 blocks among faces. The optima may use different cuts. No claim of joint achievability follows.

Assume 29 of 359 distinct source entries can be dropped anywhere. Allow the remaining entries in any order and require one non-overlapping marker per 主, imposing no other spelling or meaning. The necessary count at t is max(0, number of entries with at least t occurrences minus 29). Treat all 128 entries outside Q as having no obligations. At t=1 this gives **201 for Q** and **313 for B**. For each threshold, subtract the best feasible count, and take the maximum positive shortage: a lower bound on the number of exceptions needed, not the actual error count.

| Maximum number of marked blocks, N, first alternative, P0 | ZL | IT | RF |
|---|---:|---:|---:|
| S | 258 | 248 | 257 |
| V | 321 | 321 | 322 |
| U | 326 | 324 | 324 |

The primary V/N/Q screen gives no positive lower bound. Even the broad B demand yields no shortage for V/N. With only S the B demand needs at least 55/65/56 exceptions, respectively. At the published seven-line location the V capacities are only 8/7/8, all below nine for the corresponding J0 comparator entry. That last difference would matter if this exact J0 entry were required, but J0 is **not** the author's Chinese text. Neither a count match nor a failed literal rule identifies a language.

## Offline reproduction

With Python 3.12 and lxml 6.1.1, set J0 to the unmodified HTML path and INPUTS to the folder containing the three original transcription filenames. Run here with assertions enabled. No downloads or files created by the checker.

```bash
set -o pipefail
sha256sum -c SHA256SUMS
python3 -I -B cohort.py "$J0" "$INPUTS" | cmp - expected.jsonl
```

Six LF-terminated, sorted-key compact ASCII JSON lines: A3 input, A3 profile, B input, B profile and example, C positions, C bounds. All hashes use SHA-256. The ordered fields are as follows.

* A3 input: volume counts, address digest, addressed text digest. Profile rows for volumes 1–3 then combined: item and character counts, maximum and multiplicity, totals for the two markers, item counts and maxima for each marker, two histograms, example diagnostic [length, two counts, longer entries, tied including self] and full profile digest.
* B input keys are version, alternative, boundary source and line subset. Rows give proposed groups, excluded groups, retained groups, lines, characters, # count and digest. Profile: four occurrence counts (three spellings, then total), groups with literal or any variant, maxima, maximum length and multiplicity, example present and longest indicators, example length or −1, matching offsets (literal then all) and exact digest match indicators, profile digest. The example-only series checks prefixes from one through seven lines by length, literal positions, all positions and exact bytes.
* C positions: number of retained lines, counts per face, position digest. Keys append marker rule in the bounds table. Rows: full-face hit total (−1 for U), example capacity, interval digest, N, P. Policy rows: four optima, lower bounds Q and B, and digest of the face tables. Capacity 999 denotes the U relaxation; −1 in a DP denotes an impossible partition.

The runs locked input signatures before scoring and checked replays. Separate implementations reproduced the common numerical and ordered-digest outputs. They share the extraction specifications and source material. The combined offline driver replaces the RAM input adapters and stage prompts with file reads and pinned assertions. Its syntax, artificial tests, numerical summaries and serialized output commitments were checked separately. A new end-to-end local-file run is not asserted. The original strings, translation tables and per-entry outputs are not included.
