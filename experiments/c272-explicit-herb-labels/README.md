# C271-G/C272-L: can a separate herb label check the page's opening word?

**Outside the named Bax example faces, none of the three transcriptions provides a usable same-face pair of a herbal page opening and an explicit large-herb label.** That is zero testable cases, not zero successes in a set of tested cases.

The [IVTFF 1.7 format specification](https://www.voynich.nu/data/previous/IVTFF_format_1_7.pdf) distinguishes Lp (label of a large herb or plant drawing) from Lf (plant fragment), L0 (no clear drawing association) and Lx (extraneous writing). This matters: a paragraph above a drawing is not automatically a label. For example, the [cataloguer's description of quire 17](https://www.voynich.nu/q17/index.html) describes f95 as a foldout; its r1 and r2 panels each have two paragraphs entirely above a different plant drawing (11 lines and 9 lines, respectively). Neither panel's section headed “Tentative identifications” supplies a plant name. These observations are from the catalogue's text, not a new examination of the original. No identification is inferred.

For the fixed three transcriptions from C266, take herbal (H) faces, excluding f49 on both sides and all of its subpanels before processing any loci. Retain subpanels of other folios. Fix the first word of the first numeric P0 locus in source order, not the first *legible* word. A comparison requires a pure opening token and at least one pure token in a separate, editor-classified numeric Lp locus on the same face. Check exact equality, with no changes in spelling. Outside the example faces means additionally excluding the [C267 face families](../c268-outside-examples/README.md), not every leaf which an author might have seen.

| Scope | Edition | H faces | With any Lp | Pure Lp tokens (occurrences) | Admissible paired faces | Exact hits |
|---|---|---:|---:|---:|---:|---:|
| All in scope | ZL | 127 | 3 | 2 | 1 | 0 |
| All in scope | IT | 127 | 2 | 4 | 1 | 0 |
| All in scope | RF | 127 | 3 | 5 | 2 | 0 |
| Outside named examples | ZL | 119 | 1 | 1 | 0 | n/a |
| Outside named examples | IT | 119 | 1 | 3 | 0 | n/a |
| Outside named examples | RF | 119 | 1 | 3 | 0 | n/a |

The machine-readable counters record zero events when their denominator is zero; read those cells as **not tested**. The few observations in the inclusive group do not show that plant names are absent. An editor's Lp classification is not a botanical identification. The same plant might have different names, an inflected or abbreviated form, or no explicit label; one face can contain more than one drawing. The wider category of all manuscript labels is a different test.

## Offline verification

Use the three fixed input files and their edition identifiers from [C266](../c266-partial-inventory/README.md). This replay checks their exact byte size and SHA-256; no sound inventory is used. With Bash, Node.js 18+, and sha256sum, from this directory:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
for f in ZL3b-n.txt IT2a-n.txt RF1b-er.txt; do node replay.cjs "$DIR/$f"; done | diff - expected.jsonl
```

Each output line lists edition and the two scope vectors in the table's column order. Strip IVTFF inline comments and paragraph start/end markers; split words on whitespace, periods and explicit break markers only. Pure tokens contain exclusively lowercase ASCII letters. The primary and a separately authored program agreed on all counts when both ran on the same already-held, byte-verified inputs. The distributed CLI was tested with in-memory file/hash/stdout adapters, not a shell pipeline. No original text, labels or images are included.
