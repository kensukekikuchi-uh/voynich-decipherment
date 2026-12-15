# Core replication and discriminating tests: p/f vs e and Davis expansion
Locked 2026-12-15 UTC before counting any new corpus or selecting any new examples.
Sources are Currier (1976 seminar), Tavi Stafford (CEUR 2022 paper13,
methodology and Habit 5), Lisa Fagin Davis (CEUR 2022 keynote2 §§5.1–5.2)
and Averyanov 2026 #295. I know Stafford's few pe described mostly as a
curl, Davis two pe/zero fe in her sampling notation, and Averyanov
reported six combined in roughly 34K words. These are not all the same
corpus, and no exact-count target across them is implied. The Currier
text refers to a shape that looks like c; source glyph in modern EVA is
e, not the Latin pronunciation or a whole ch. Observed avoidance,
alternatives for abbreviation, and any lexical meaning are separate.
No model-fitting claim of priority.

A. Recount ZL3b-n, IT2a-n, RF1b-er and VT0e-n. On every location from the
common IVTFF alphabet, take tokens bounded by a certain dot or line edge,
and/or <->/<~> drawing boundaries. Mark a whole group uncertain if it has
a comma, selected alternative, unreadable/rare character, ligature braces
or external editorial marker where it affects which shapes are adjacent.
Strict main table clean word + P0; clean all P and labels/other loci
separately. A conservative literal sensitivity allows explicit alternative
readings/commas without converting a word space into zero. Another split
treats an uncertain comma as a space. Count e as the first atom following
a bare p, f, k or t, not merely after cph/cfh/ckh/cth: greedy ch/sh and
four bench-gallows are fixed units. Show the raw-EVA-character counterpart,
denominator of all bare instances, at word-end with no successor, all
eligible successor opportunities, e counts by hand and by position. Page
cuts known to matter: no cross-token, drawing gap, other line, or different
pane joining. Report bench-gallows odds separately, no pooling.
Paragraph positions: marked opener and also top other, ordinary line first,
ordinary interior; non-P0 or places not marked may have unknown status.
Currier A/B & H tags at page from ZL only; no known hand for unknown/split.

B. For the same complete P0 tokens whose only high-atom position is a bare
p/f, use the fixed Davis §5.1 expansion p->ke f->te, loop-preserving rival
p->te f->ke (with e), and same two mappings without e. On separately
held-out Q13 and Q20 and (separately) each numbered quire, check if the
complete resulting token occurs unchanged in any OTHER physical quire's
unexpanded P0 vocabulary. Do not learn a mapping, adapt a key to a hit,
alter punctuation, or use any p/f-based expansion in training. Full
attestation denominators (tokens and types) and examples; exact match is
grammatical compatibility/collision, not lexical identity. Since this
may favor transforming into more common forms, also compare predictive
next-atom log loss on held-out p/f by the four pre-fixed rules (excluding e
as part of the hypothesized abbreviation's expanded head), against pooled
ke/te and no-glyph-knowledge baseline (same fixed smoothing). Fit
right-context frequencies on distinct other quires only. Strata: preceding
atom (# start, otherwise observed atom), paragraph position, Currier A/B;
regularized backoff with ten pooled counts and Jeffreys 0.5 exact counts
if sparse. Report broad context with e/d and a sensitivity excluding e/d
recipients (Davis's restrictions). Do not call this linguistic value.

C. Re-find paper's fachys f1r opening, kchdpy f116r opening, the opalar
f71v / okealar f72r reported labels (on each identified panel; not an
assumption either is a word meaning), and the cited qopdy f75v. Record
which latest IVTFF labels/word spots actually occur and show original
paper image/physical relation. Check the facing leaves against Yale and
codicology, not consecutive issue numbers. Author's edited expansion
data is optional primary source, not an independent test. Try public
access only; inaccessible means not confirmed.

D. Freeze visual target selection before scoring: first candidate groups
with p/f then e by four-version same-locus agreement first, distinct
physical folios before reusing folios, then locus/slot order; up to 10
(after exact alignment, independently show resolution). Mark unlocatable
or cropped cases rather than replacing with a positive. Include up to 3
same-hand/same general location controls with a p/f(-curl candidate) and
ordinary non-e successor, and up to 3 k/t-e same-place controls with two
distinct glyphs. Use fixed seed 690519 for anonymous order and record
linked evidence. Panel and occurrence selection is not a new blind search
for existence. Two readers served only anonymous mixed crops; ask for
physical letters/continuous branch/no distinction, not word meaning or
stated prediction. ZL/IT word segment coordinates or SSR atlas only as
locator – machine boxes not an independent handwriting reading. Examine
contemporaneous alphabetic comparison via 15th-century known Vienna
manuscript Cod.4135 or Cod.4680, first available PAGE line with certain
printed annotation for an independent p+e sequence and a p with a
cross-stroke or abbreviation, record what is/n't distinguishable without
identifying Voynich letters with those Latin sounds. Label manuscripts /
dated editions when no matching character convention.
