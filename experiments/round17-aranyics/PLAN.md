# Aranyics RVM: chapter/initial recovery and two slot predictions (UTC 2026-12-15)
## Scope
Raymond Aranyics, RVM text dated 19 Apr 2026. Same public document extraction
on Academia IDs 165219047, 165804283. SHA256 after HTML-unescape of the plain
notranslate div 94f4553d98d1d3e124bc105d1b079e146db37b32559b5f60505d2ac5fe620eaf.
The author's public 17 March forum communication motivates location testing,
not restoration of the embedded link which asks for registration. Use only publicly
served documents containing the author's stances; no access-control workarounds.

Prior exposure: table and source words, general Vulgate background including a
suspicion that Mt 28:20 Amen varies by edition, initial few words of Matthew,
others' and own work on position biases of final m/g in MS408, facsimiles of
many labeled plants (including f88r & f99r), earlier aggregate processing of
all MS408 and Cambridge transcriptions, 16 regex occurrences of Amen in a full
Cambridge XML including metadata. Observed 37 Lc and 195 Lf opportunities before
filtering in IT and VT. No exact coordinate enumeration, decoded page, final-seal
cross-tab or object comparison results were known when locking this plan. Not
an independent replication of discovery by analogy. No proof of a Bible-derived
text from counts alone; the author did not assert all visible objects are captioned
by their class, or specify a proportion of paragraph seals.
## 1. Coordinates
Literal index grid's 18 cited slots in order plus explicitly listed DI, IE and
SA/Sancto. Source text: eBible latVUC labelled 1598 with a later gloss, remove
gloss; compare public-domain VulSearch via J. Richter conversion separately.
These are electronic witnesses (not necessarily independent, nor proven sources
of MS408); not the entire set of old Bibles. Consult Van Ess 1822 Mt 28:20
comparative page visually. No adjustment of chapter/verse numbers to force a fit.
Tokenize alphabetic runs, case-insensitive; primary exact letters; secondary
ae/oe ligatures, i/j u/v, combining marks folded. Report:
(a) exact normed target in cited verse and chapter,
(b) number of distinct chapter forms and occurrences beginning with the
first letter of target; repeat for full written code (strip numerical part).
Include chapter matching prefix even where that code fails to match the target.
Counts are surface types, not lexemes. Explicitly examine the author's Mt13
AR exemplar to ask if all options are indeed near synonyms. Additional diagnostic:
in the simplified table retain exact orthographic (in)consistencies in the source
and output; do not fix apparent typos by silently equating them. No active codes
or targets added beyond author tables.
## 2. Simplified two-then-one table
Read literal entries from both HTML copies including aliases; all emitted word
alternatives retained. No dynamic word generation, no assigning glyphs absent
from table, no extension of ambiguous glyphs. IT2a-n 'EvaT 2.0' is primary,
VT0e-n 'EvaT 2.0' diagnostic. No proof which the author used. ZL3b-n (Eva-)
sensitivity for endpoint/label coding, not treated as the same alphabet. Remove
editorial markup and protect uncertain words. Primary tokens separated by dots,
diagram separators and commas; diagnostic joins comma. Exclude tokens not pure
lowercase a–z; preserve their slots, don't join across unknown material. Use
source word boundaries in primary, no crossing whole-line boundaries. Report
inputs with no complete decode, deterministic output counting all double-priority
choices and alternate emissions, and explicit opening-line examples. Primary
double priority: left-to-right, take two if allowed. Enumerate all nonoverlapping
maximal double-code sets inside each word as sensitivity (each available pair
must be taken or overlap one that is taken); no doubling where unsupported,
no semantic tie-break. Single codes if not taken in a pair. Keep output spellings
as given. Distinct tokenization/output paths not necessarily distinct sentences.
## 3. Amen 'final seal', not necessarily the last word of a verse
In this code every m must map to Amen (AM/OM/M), and no other input can yield it.
Count placements of m by location in decoded tokens / physical text lines / paragraphs.
Primary: IT P0 complete within-face paragraphs (IVTFF <%> and <$>); do not infer
paragraphs from @, proximity to a star, or line positions alone. Main endpoints
of interest: Amen at the last symbol of the paragraph vs last symbol of its own
nonfinal lines, in the same paragraph. Exclude each line whose last token cannot
be decoded instead of dropping to last convenient token. Stratified exact upper-tail
test: fixed one final per eligible paragraph, distribute terminations uniformly
over that paragraph's eligible line endings, independent across paragraphs.
Also report all lines and the internal m when there is a later decoded glyph in
the same word. Check Q20 separately, final line length sensitivity: one-to-one
nearest-length nonfinal line within paragraph, ties by first observed, exact
one-sided sign test on discordances. VT has no paragraph marks, use IT boundaries
only for exact matching P0 locus ids, expressly not a second paragraph witness.
ZL's own marks for sensitivity. The main question is added paragraph closure,
not a known scribal preference at *any* line end.
External calibration: separately test actual Amen at last lexical token of
Cambridge Add.9308 entries (medical recipes and charms, predominantly Middle
English); use round2-abbreviation/frames.py Cambridge extraction/view already
locked, including algorithmic headings. Exclude the heading from closing formula
only if it itself is the entire passage. These are known words, not the Voynich
labels; some prayers may be embedded instead of terminal, so also inspect
literal positions and punctuation. As further counterweight, classify Amen
in the Latin Matthew file at own verse start, interior or end; not all Amen
are final in a real Latin text. No interpretation equating a position with a word.
## 4. Test proposed imagery transfer
IT Lc (containers) vs Lf (plant parts) in the pharmaceutical section only,
as defined in IVTFF; no selecting based on word or visual likeness. Main prediction:
a fully decodable label in Lc contains at least one Calicem more often than Lf.
Exact within-panel, by transcribed-character count bins 1–4/5–6/7–8/9+
stratified fixed-margin upper tail. Sensitivity labels on same panel without
length bins and conservative robust score (presence in *each* maximal parsing).
Do not match plants and jars as if layouts had a known 1:1 alignment; no forced
same row when the source doesn't annotate rows. Display Q15 (88–89) vs Q19
(99–102) separately; no success if direction reverses across these two blocks.
Use Lf vs Lc on Grano/Granno/Arbor only as secondary reported control (explicit
forms separated before grouping, no extra synonyms). Missing labels and unknown
signs yield no validation. Solar, health and all other meanings unscored.
Exact sensitivity at conditional OR=3 for two primary one-sided tests (Amen at
paragraph ends, Calicem on containers). Require p≤.025 each; known dependence
between panels/paragraphs means naive permutation p alone is not confirmation.
Compare capacity: a clear planted endpoint should be detected when eligible.
Do not infer absence of ritual text or of true annotation functions from a failed
test. No interpretation from another author imported.
