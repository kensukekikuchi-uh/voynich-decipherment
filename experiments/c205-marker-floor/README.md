# C205-L | The cost of keeping the paragraph starts, without a line cap

Keep the 276 paragraph starts that two transcriptions share. Allow all other cuts to fall **anywhere**, even inside lines. Do not require any two appearances of the same source character to look alike, do not bound the length of a character or a passage, and do not require more than one marker per marked passage. This checks a single necessary condition for a proposed correspondence, not a reading of the manuscript.

## Why counting paragraphs differs from counting hits

Use the 23 faces, first alternatives, P0 rows and literal normalization in [C100](../c100-cohort/). For ZL and IT use each file's own paragraph marks, transferring each opening to its first P0 if any as in [C115](../c115-editorial/). Both have 283 such starts, including every face start. The intersection is 276 addresses. Use all rows once, in order inside each face. For RF use **the order and addresses of ZL's P0 paragraphs** with the RF text at those addresses. This is a separate projection, not an assertion about native RF order. Otherwise cuts are free. Marker words are literal substrings of the normalized stream, not required to be separate words.

Use W1 in [C102](../c102-capacity/), 359 first blocks with headings from Chinese Wikisource revision 2490492. Of these, 40 contain no 主治. Any choice of 330 distinct items in any order therefore needs at least 290 marked segments if each item containing that pair must have at least one corresponding marker. S requires the single literal spelling daiin, V allows daiin, dair or laiin, U additionally credits any segment containing an unknown. No requirement is made of unmarked items. This is not the source author's exact comparator or a test of other editions.

### The merging and cutting argument

Start with the number G of **paragraphs containing** a marker, not the number of occurrences. For the two self-tagged streams the 283 paragraphs cover the exact same ordered text on each face as the joined-face count: these are two groupings of the same filtered input loop. The count of occurrences for each literal spelling is unchanged on joining. As every old occurrence survives, including overlaps, not a single new occurrence can straddle an original paragraph break. This would not follow from matching totals on different streams.

Let a be the number of omitted common starts internal to faces and k the number of crossed face joins after any permutation of the faces in a linear sequence. Merge the original paragraphs up to the 276−a−k common starts still kept. At each of the k joins between faces at most one newly marked segment can be gained. We do not count any losses from merging. Only on RF, allow one more possible gain at *each* of the 7+a internal merges rather than assume equivalence with native order.

Finally add 330−(276−a−k) cuts to make the proposed segments. One cut can increase the number of marked segments by at most one, since any marker in a child also occurs in its parent. In U, at most one segment can be rescued per unknown occurrence. This gives an upper bound on the number of good segments. The lower bound on necessary violations is the positive part of 290 minus this upper bound. No joint attainability of the favorable assumptions is claimed.

## What fails

With no crossed joins and all common starts retained, the necessary 290 exceed these upper limits:

|Reading|G, V|V upper / shortfall|Literal S upper / shortfall|U upper / shortfall|
|---|---:|---:|---:|---:|
|ZL|200|254 / 36|208 / 82|330 / 0|
|IT|196|250 / 40|205 / 85|262 / 28|
|RF in ZL address order|201|262 / 28|215 / 75|279 / 11|

For example, with IT there are 196 original paragraphs containing a V marker. No joins in order within a face can create a new occurrence. With the 276 common starts retained, only 54 more cuts are possible. Thus at most 250 segments can contain a marker. Crediting every one of the 12 unknown symbols in a separate additional segment still leaves a shortage of 28. For ZL the 79 unknowns are too numerous to certify a positive shortage this way. A zero lower bound is not a successful match.

Dropping ten internal starts, with no crossed joins, still leaves a V shortage of at least 26, 30 and 8 respectively. Keeping all internal starts but crossing seven joins leaves 22, 26 and 14. With up to 22 crossed joins V no longer supplies a positive bound. Neither projection nor retention is a claim that the starts are original or that the author's paragraph list used them.

## Reproduction

Keep the adjacent C100, C102 and C115 directories. Offline with modern Node:

    node check.cjs --toys
    node check.cjs --full

Both paths were exercised in V8 with in-memory files. The synthetic check covered 327,680 comparisons on small strings, two face orders, blank slots, unknowns, new markers, cut and merge combinations, and 133,120 checks where occurrence counts were conserved. A separate implementation agreed on all nine aggregate rows. These checks reuse pinned aggregates, not new readings of the images or transcription files.

The single JSON line has nine rows [transcription, rule, G, unknown credit, minimum marked demand, grid]. Each grid row is [a, k, favorable upper bound on credited segments, lower bound on violations]. Requiring additional correct spellings, repeated occurrences, or entry order cannot remove a violation of the necessary condition, but changing the input, marker rule, or the way the manuscript was cut can.
