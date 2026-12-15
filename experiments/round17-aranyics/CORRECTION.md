# Correction after first pass (2026-12-15, UTC)
PLAN.md and its results are retained. They prespecified first-letter/chapter and
object comparisons, and chose isolated words, tracking every Amen emission as a
possible terminus. During readback of the article (lines 261–269 of the HTML
extraction, counting from zero on LF boundaries) we identified an important
distinction: it permits selecting a single line OR a word for illustration but
says to *ignore* inter-word space and end sentences only at OM/AM. Standalone
M also emits Amen in its single table, but it is not a sentence terminator
under the text rule. Accordingly, PLAN's word-isolated figures diagnose
a different, illustrative implementation. They must not replace the corrected
one. Already known: word-isolated coverage, end-m proportions and Lc/Lf results,
all Bible and Cambridge checks and four x positions (selected after reviewing
editions). No sentence marker/line-collapsed or gap results seen yet.
No new decryption values are proposed here. No backdating of this protocol.

1. Collapse separations within each individual IVTFF locus. Require every
character in it to be legible lowercase a-z and translatable. Re-run coverage
and the original two label comparisons; never concatenate different labels.
Primary IT2a; VT0e and ZL3b sensitivity as in PLAN.
2. For P0 prose report, separately:
  A. literal am or om in this joined input; every such pair qualifies,
  B. am/om under the leftmost-first double parse,
  C. lower/upper bounds on internal (before last *glyph*) am/om doubles
     over *every* maximal non-overlapping double parse, computed by DP.
A after-the-pair instruction might mean start a line of *output* only;
there is no contradiction with the source layout on that reading. Give
counts of physical-line violations only conditional on a source assertion.
For the more literal terminal code, recheck the endpoint comparison for A and B
on complete end lines only. Same assumption caveats as PLAN. With layouts
and labels already seen, do not make new confirmatory p-value claims.
3. Bound the size of uninterrupted spans of required output without any possible
end, using the sparse known valid text only. Stay within a sequence of aligned,
fully readable P0 loci on the same face. Break on uncertain or unconvertible
loci, on non-P0 material between, on change of face, and for the stricter
sensitivity also on any explicit new paragraph in IT. Additional safeguard:
require the very same cleaned letters on IT and VT line by line, and separately
also ZL3b; edition divergence interrupts the common run. Count maximal runs
of consecutive whole lines (no am/om within or crossing). They are lower
bounds: one character on each edge might be consumed by a code outside,
others consume at most two characters per emitted word. Give the longest
run with coordinates; report how many disjoint runs yield a bound >100
Latin words (threshold for readability only). For illustration measure
the Matthew punctuation segments (.?! only, no footnotes) in same two
electronic witnesses, never assume VMS must follow their length. A long
span doesn't prove an impossible language; a run of identical signs does
not identify a liturgical phrase.
4. Check synthetic positive and negative cases of pair ordering, all prior
observed word parses against independent enumerator, strip spaces across
inter-token boundaries, and literal internal/external endings. Select directly
legible examples by actual edition agreement, not any gloss. Image checks are
diagnostic: fixed central shapes vs same-line controls; no semantics assigned.
