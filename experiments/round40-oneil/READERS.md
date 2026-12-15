# Blinded and non-blinded operations

These are separate model sessions, not human epigraphers or independent
photographic witnesses. Prior corpus processing is common. Blinding refers
to particular targets or expectations, not the entire dossier.

1. One reader received only the 14 correspondences, substitution options and
two target strings. Before this reader received the manuscript examples the
inverses reported were dairol (forced), plus rlyrairol if expansions can be
kept or skipped; no exact second form, but oteoy and octheoy if B is dropped.
Afterward the same reader used independent oneil_counts.py excluding both
faces, without reading those examples; the rank-15 question supplied B as the
Latin value. The fixed code and result digests are in LOCK_2. The lead analyst
had already seen the terminal and identified the possibility, which rules out
calling this a wholly independent prediction.
2. Two readers examined only the Yale 1006197 (8135 × 3843) crop, xyxy
4840,1815,5310,2235, rotated counterclockwise 32° for inspection. Asked for
the immediate group on the left of the green star; target string, terminal and
mapping not supplied. Reader A said oteoy[s/r], leaning s. Reader B said
oteoys, s preferred, r possible. Both saw an initial loop, two upper loops on
the next tall form, then open and closed low forms, a descender then an open
hook. No prior recognition of this location. Both readers knew the f57v
alternative through earlier work and were excluded from testing that location.
3. Two *other* readers received only round.png from Yale 1006187 and the
o (loop) vs a (open left arc and right leg) vs ? question. Page disclosed;
no Latin values, no cell number for the target, no expected proportions.
Each had some familiarity with f57v or global processing but did not remember
this particular glyph. The writer of the generator had seen the target;
controls are targeted same-page examples, not random population estimates.
Randomization shuffles their order rather than selecting cases for review.
   - Reader C: aooaoo?oaao? — #03 bottom apparently closes despite thick ink.
   - Reader D: aoo??o?oaa?? — #03 loop favored. #04 open with divided marks,
     #05 bottom right uncertain, #07 open corner, #11 faint, #12 very faint.
   - Target #03. Among 11 control positions with matching edition letters
     C agreed on 9, abstained on 2; D agreed on 6, abstained on 5. #12 may
     be clipped or tilted and was left in as an abstention. Letter set and
     case order in questions.json and letters.py: each record is the
     zero-based region index, x, y after rotation in pixels, then the
     one-based f57v locus and raw alphabet position within that row after
     stripping word separators. This is an exploratory visibility check on
     an alternative already known in two editions, not virgin validation.
4. Analyst alone followed the two automatic recurrences to their location:
f77v.26 first term at (905,2032)–(1072,2089), using Ryan Allen's glyph-map
word f77v.26.w1 as locator and the Yale 1006213 scan, viewing xyxy
855,2010,1245,2110. For the second term the analyst inspected the outer band
of Yale 1006197 clockwise and a rectangular crop 3970,2405,4345,2675 turned
-154°. These are not additional blinded votes.

Image credit: Beinecke Rare Book and Manuscript Library, Yale University,
MS 408. Only the randomized glyph contact sheet is retained here. See
SOURCES.json for the complete images. For the glyph-map locator see the
prior study ../round2-units/prepare.py; the source code does not need this
third-party locator because native pixel coordinates suffice for review.
