# C1300–C1307: allowing reversed written units cannot recover the shortest misses

Use only C290–C291's pinned `experiments/c290-biological-word-coverage/README.md` and `expected.jsonl`, SHA-256 `d65a262b021cb36c377fc1044b7c0ebf31f1adc59c90d3d391faeeb0f97ddbc4` and `e52bbcb52266824e62a031783eee5ded1163765da3d5c376ab76d05adeacff37`. Their supplied counts describe the same f75r folio in two historical editorial records H and C. The fixed fourteen-unit vocabulary has ten single letters and the units ee, in, iin and sh. This is an exact tiling calculus on admitted lowercase ASCII strings, not an image, direction verdict or interpretation. No old replay or input file is run.

## C1300–C1302: a symmetric inventory is broader than two separate direction tests

Write U for the original inventory and U' for U plus the reversed spelling of every unit. The accepted strings under U' are closed under global reversal, because reversing a tiling reverses the order and the individual units. The union of the original forward and original reverse accepted words is contained in U' coverage, but the inclusion can be strict. An artificial string shni uses two allowed units under U' with opposite orientations. Its original forward tiling fails at i and its original reverse tiling fails at h. The example is synthetic, not a known occurrence.

No new acceptance of this kind is possible at lengths one through three. A tiling of at most three literal characters cannot contain both a nonpalindromic forward-only unit and a reversed-only unit because both have length at least two. Any such short U' tiling therefore uses only units all compatible with one of the original two directions (palindromic units and singletons are shared). Hence any short word missed by the old union is still missed, even when *all* reversed units are permitted.

## C1303–C1304: the exact implications for archived short coverage

Subtract the published counts for words of at least four characters from the full counts, and use the union of both-direction, forward-only and reverse-only. The old sample has no reverse-only cases, which makes the short union equal its forward count in this dataset. In H the full symmetric inventory must therefore cover exactly 14/34 short occurrences, with 20 short occurrences still ineligible to tile; among distinct short forms it covers 8/16. In C the analogous quantities are 10/26, 16 misses, and 5/14 distinct short forms. The lengths count literal ASCII characters, not independently recognized glyph positions.

The full-sample symmetric occurrence coverage is consequently bounded by 45–123 out of 143 in H and 35–110 out of 126 in C; the distinct-form bounds are 19–66 out of 74 and 17–63 out of 72. No coverage above the original union has been measured on the old strings. The upper bounds simply subtract the shortest irrecoverable misses, and need not be attainable. They also bound any smaller relaxation that adds only some of the reversed units.

## C1305–C1306: a compact feasibility rule for the synthetic comparison

Under U', each h must use an adjacent s as its partner in a contiguous two-character unit. A single s cannot serve both adjacent h sites. A maximal run of one or two i letters needs one adjacent n, while a maximal run of three or four needs both adjacent n positions: the left and right tiles can each take at most two i letters. A longer i run cannot be covered with these units. Adjacent runs may compete for one n, so inspecting each run independently is not sufficient. These are two separate matching problems (h sites to s positions and i-run demands to n positions), because their symbols cannot overlap. Remaining permitted letters are singleton-capable; the optional ee units do not change possibility. Thus the artificial hsh fails despite each h having an s neighbor, whereas an artificial run of three i letters between n letters can pass the symmetric rule. The replay cross-checks this on artificial strings, with an extra disallowed symbol as a negative check.

## C1307: scope

The result narrows what a particular change to the printed written-unit inventory can achieve. It does not exclude alterations to the inventory other than reversal, a different editorial scope or sound values, a grammar or a language. Accepted and rejected short counts are not independent ink observations across H and C. Actual additional long coverage, direction, unitization and manuscript reading remain undetermined.

`node replay.cjs | diff - expected.jsonl`
