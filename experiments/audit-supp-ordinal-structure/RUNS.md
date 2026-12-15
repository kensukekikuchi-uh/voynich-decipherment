# Reproduction record

Linux, Python 3.12.16. FROZEN is the original round43-ordinal-bound directory (its sibling round41-zodiac-degrees is also needed for the independent score), YALE contains the pinned official transcriptions, five Yale JPEGs and two third-party geometry JSON files, and NUMBER contains the two pinned BSB JPEGs. Public author and catalogue pages in the report carry no archived SHA claims; they were directly checked for the stated rather than newly measured claims.

    sha256sum -c SHA256SUMS
    python3 -B recheck.py "$FROZEN" "$YALE" "$NUMBER" | cmp - rechecks.json
    (set -e -o pipefail
      cd "$FROZEN"
      sha256sum -c SHA256SUMS
      sha256sum -c PLAN-LOCK COVERAGE-LOCK METHOD-LOCK MIXED-LOCK
      python3 -B read_number_bounds.py "$YALE" | cmp - result.json
      python3 -B mixed_commas.py "$YALE" | cmp - result-mixed.json
    )

Both original outputs byte-match. Independent check uses a separate IVTFF tag parser, explicit per-comma candidate generation, independent triple-selection search with label and word-type uniqueness, and independent bipartite matching without token-type uniqueness. Unknown position union retains geometry and reading uncertainty once per label. The original and new upper envelopes are distinct computations. Controls with normalization are by known explicit inversion; no recovery of a key from manuscript candidates.

Original-photo inspection paired the earlier hash-locked 60 primary points with their figures in the exact reused images, plus a close comparison of the named Lz candidate pair. Secondary chart reading was limited to their physical identities, ring structure, published denominators and specifically flagged loci/geometry; no full second paleographic assignment. The existing reference degrees table is reused byte-for-byte; the two printed 1-degree fields were checked on the native comparison images. This does not reconstruct exact z-values or the published power experiment and does not run external third-party source code. No frozen source was mutated.
