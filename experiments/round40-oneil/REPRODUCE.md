# Reproduction and conditional claims

Primary public texts and scans, with byte checks, are specified in SOURCES.json.
R = directory containing ZL3b-n.txt and the subdirectory calendar/ with the
other two editions. C = directory containing the three reference documents
under the indicated file names. Obtain sources separately. Dynamic web pages
may change without an editorial revision: the code deliberately stops on a
changed hash. For O'Neil there is a second hash on the exact article text
under div.plain.notranslate. A new HTML shell must first be checked against
that inner hash and explicitly documented before substituting it in a copy
of inverse.py. For the Latin site verify TABLE against the first 14 ordered
letters and confirm the 15th is B, strictly between rows 14 and 16, if the
page changes. Neither landing-page wrappers nor full ranking tables are
redistributed here.

Run from the round folder. Python 3.12.16, lxml 6.1.1, Pillow 13.0.0,
Poppler pdftotext 25.03.0; no network access by the scripts. Use fresh
temporary output, except letters.py explicitly regenerates round.png, so
run that step on a COPY to preserve the registered files.

    export VM_ASC=/absolute/path/to/C VM_ROOT=/absolute/path/to/R
    export F57_IMAGE=/absolute/path/to/1006187.jpg
    sha256sum -c LOCK; sha256sum -c LOCK_2; sha256sum -c SHA256SUMS
    python3 -B oneil_counts.py "$VM_ROOT" | cmp - oneil_counts.json
    for t in inverse locations rank panels; do python3 -B "$t.py" | cmp - "$t.json"; done
    # on a duplicate alone, with DejaVuSans 20:
    python3 -B letters.py | cmp - questions.json
    sha256sum round.png

- inverse.py reads §3.1 into a 14-row, 16-unit table. The input parse
  uses ckh/cth/ch/sh by decreasing length. For each consumed output prefix,
  append *every* input unit whose legal output matches the next symbols;
  keep exact emitted strings, no cycles or second pass. Filter for chains
  equal to the greedy scan of their concatenated input. This is exhaustive
  because each emission consumes at least one target character. All inverses
  are separately verified by a forward replay. 'base' is the core table,
  'forced' the nonrecursive N/T/D expansion retaining C, 'numericC' also
  expands C to 100, and 'free' permits either treatment at every eligible
  position. A bare C does not explain how the author chooses between numeric
  or lexical sense.
- No emission contains B in the printed table. If *one* unassigned single
  lowercase letter instead emits a new nonempty string, that letter must
  occur only once, at the very end, because B occurs only once there and
  every other rule emits nonempty text. Invert every prefix, append each
  still-unassigned admissible single letter, give it the required suffix
  as output. This includes 140 forced and 196 relaxed possible surface
  inputs, of which 28 require just B. The latter include the two strings for
  s. For a fully arbitrary added output, the single-sign word s by itself
  could be forced to emit the entire target; it is present at f68v2.3.
  This is not evidence. The 14 unassigned ASCII symbols used as a finite
  upper diagnostic are not assertions that they all exist in EVA.
- locations.py scans all numbered loci on f57v and f68v1–3 (13,10,18,19).
  Attributes stay out, explicit figures and paragraph boundaries break
  runs. For both comma policies strict matches are computed first. Also
  check exact substrings within uninterrupted EVA runs with dots and commas
  ignored, and a separate tail-to-head wrap test for uninterrupted Cc
  loci. No extra hits in that last test. The wildcard runs are *only* for
  whole words on rows with unresolved marks, enumerating bracket alternatives,
  removing braces and allowing ?, apostrophe, I, or @number; one to three
  letters. They are deliberately permissive, not reliable readings.
  f68v3.6 in ZL would also allow oteoym in this sensitivity if the unresolved
  mark were y and m (not s) mapped to B. It is a different panel and rule.
  Presence lists are distinct (locus,form), not duplicate word counts.
- locations.json includes clockwise locations using the native upper direction
  and (6/pi) atan2(x−xc,yc−y) modulo 12. Coordinates rounded by eye, not
  independently solved astronomical coordinates. +/-15 px on each coordinate
  of center and word gives a corner-sensitivity range only. The centroid of
  f57v.1 passes the declared angular threshold, but the whole term lies just
  OUTSIDE the outer ring; do not represent it as contained in the ring.
  No annotated author figure was verified; the suggested star remains a
  best identification from the only full input and its approximate direction.
- rank.py verifies the independent counts at three scopes on all editions,
  without the two target faces, as well as the 14/15 Latin comparison.
  The original rank table and a full observed-rank reassignment are separate
  hypotheses. For the latter the Latin order alone is retained, not the
  EVA-letter placements. The 15th rank is not selected from the date panel.
  Uniformity across the nine scopes means robustness to those coding choices,
  not nine independent samples. The supplied manuscript text does not
  privilege a particular editor or rule for uncertain word boundaries.
  Both the proposed extension and the change from free to forced branches are
  declared; no accidental suffix is counted as a month name.
- The equivalence with the y,s chain follows because V occurs at only one
  slot in one emission and B can only be emitted by the newly supplied s.
  Inverse, 88,740 short greedy chains and all fully mapped words are checked.
  This structural statement concerns NOVEMB, not all words with a y or any
  occurrence in a space-free resegmentation. rank.json records every complete
  occurrence of either demonstration or a terminal y,s (indices within a row
  with that separator policy). It distinguishes mapped vs unmapped stems.
- panels.py gives partial word outputs on the 2 source rows, f68v2, and
  the repeated occurrence at f77v.26. Only lowercase ASCII strings are in the
  regular denominator. A single unmapped unit prevents any whole reading.
  Physical text checks are in READERS.md. For the full included manuscript
  (even without excluding the designated cases), 3 editions × 2 comma
  policies still agree on the same first 15 ranks and on only ranks 1 and 6
  of the author's first 14.
- The recovery concerns examples the author had already selected, and the
  extra rank is only an analytic reconstruction. No test here identifies
  the underlying language, author, observational date or utterance.
