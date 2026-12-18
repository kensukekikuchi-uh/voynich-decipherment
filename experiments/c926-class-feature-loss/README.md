# C926–C929: how much replication can the manuscript's only class-additivity check have?

This is a new bound on face counts in the existing illustration metadata design, not a new manuscript observation or a fitted classifier. The archived strict held-page comparisons and the additive class/cell design use different rules. Previous C520–C523 and C615–C617 established the single structural cycle and the limits of strict pairs. This follow-up asks how many faces could actually support each side of that cycle, and whether the strict hold-out trains the same contrast when arbitrary cell-level offsets are allowed.

## Inputs pinned without opening original sources

- `experiments/c257-illustration-support/README.md` SHA-256 `b8b6e5fd453dc6ae52f58fe1f3d61171854be827841ae769283ccf68fd71d871`; `expected.jsonl` SHA-256 `dcab9680cd2753466672e4a09c404c98d0c5b8ff6698dc8e9e705447b57ed9c9`.
- Prior boundaries: `experiments/c520-contrast-support-and-anchor-gaps/README.md` SHA-256 `cc810dfb0fc252d5ae24c7310b1dac7e0d1439a3878fe4623213167abc6d10c9`; `experiments/c615-additivity-falsifiability/README.md` SHA-256 `0e8d33e57ff5844db4b4127686a04f0cc81f4e1402058490ba614985503bc6af`.

## C926–C927: two HT supports, only six T faces in the whole design

The three editions report the same margins over 194 eligible faces: illustration classes B/C/H/P/S/T have 19/2/127/16/24/6 faces. Cells are keyed by quire, editorial hand, and Currier category. As found in C615, the five mixed cells correspond exactly once to BT in M, CT in N, HP in O, and HT in A and H (a note that class H and quire H are different labels). The remaining 16 cells are single-class. None of the counts for the four individual HT class-by-cell groups is supplied.

Each of the four mixed cells mentioning T requires a distinct T face. Therefore the two HT cells have between two and four T faces in total, and their ordered T counts can only be (1,1), (1,2), (2,1), (1,3), (3,1), or (2,2). These are attained for the stated anonymous margins, not necessarily with the original identities, lengths, or training assignments. A constructive completion puts one T face in CT/N and all other T faces outside the specified HT counts in BT/M. Assign B and C to their respective mixed cells, P to HP/O, distribute H over its three mixed cells, and divide the 24 S faces over 16 single-class cells. This fits the reported aggregate class sizes and cell occupancies without fixing any actual face assignment, feature value, or strict-match training set.

Only two of the four T-containing mixed cells can each have two or more T faces. If both HT cells do, both have exactly two, the BT and CT cells have exactly one T each, and there is no T-only cell. The CT cell, the sole mixed cell for C, could have either one or both of the two C faces, but C-side count alone cannot provide T replication there at the same time as replication on both HT sides.

## C928: leave out a known quire versus losing just one feature value

The only between-cell additivity check is whether the H–T difference agrees between the HT cells in A and H. It requires at least one scored face in each of four class-by-cell groups. With a feature available on all faces, the fewest individual feature-value omissions that can eliminate this check equals the size of the smallest of these four groups. The bounds from the archive are exactly **one to two** under the stated margins. The value two is possible only at the T-count corner (2,2), and requires at least two H faces on each side as well. It is attainable as an anonymous assignment with those H counts. Robustness to *any one missing face value* is therefore possible but not assured by robustness of class connectivity to losing a known quire. These statements do not allow unknown incorrect feature values or treat faces as independent.

## C929: a frozen design question for the strict H/P comparison

C257's ZL strict matched comparison has three qualified H/P pairs held out in quire O. Its training criterion calls for at least two faces per class with the same hand and Currier category outside O, not for a training cell with both classes in one quire. In the additive class-plus-cell model, removing O removes the only mixed cell involving P. Even if the P faces needed by the strict training criterion are present elsewhere, P has no path to class H on the training side. Thus an H/P contrast controlling unrestricted cell means is not identified from that training side. This does not rule out learning an H/P score under some different pooling assumption. No feature classifier or held-out performance is supplied by these archives.

## Replay

`node replay.cjs | diff - expected.jsonl`

The new replay uses only anonymous constants from the pinned records, and enumerates counts of T in the four mandatory mixed cells before assigning any leftovers. It neither calls older code nor loads any manuscript material. To turn the face-loss bound into a determination would require only the frozen H/T group totals and valid-feature exposure for those groups, not their spellings. None were recovered here; neither an illustration referent nor a manuscript reading is established.
