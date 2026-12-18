# C741–C743: anonymized cue structure versus identifying a particular gap

Use only the pinned C433–C435 aggregate and C736–C740's verified scope. The H/F shared editorial cuts are the old labels, not a physical or semantic truth. The artificial examples deliberately omit all historical spellings and original positions. The analyzed scores use all internal gaps of eligible streams, including those with no two-character lookahead. Editing or deleting the last such gap would change the logic below.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c433-matched-editorial-roles/expected.jsonl ../c736-cue-cost-and-gap-identity/expected.jsonl | diff - expected.jsonl
```

## C741: the archived cues constrain only anonymous symbol identities

Call the first symbol of cue B **x**. If the full cue B2 were a repeat of x, every maximal run of x that produces a B2 prediction would have a last x that is in the scoring scope. The last x predicts B1 but not B2, whether because the run ends before a different next character or because there is no next character. R2 has eight B2 positives and no B1-only positives, contradicting the repeated-symbol hypothesis. R1 independently rules it out. There the three B2 positives would all have to be consecutive in one maximal repeated-symbol run, since there is only one B1-only positive. Two of the three B2 positives are editorial cuts, which are separated by at least four characters because every accepted word has length at least four.

The first symbol of A is different from x, since A1 has no positive prediction on either panel and B1 does. It also differs from the second symbol of B: at a B2 positive, the immediately following character is present and it is the right character at another scored internal gap. If that character began A, A1 would fire there. Thus the first A symbol and the two B symbols are three distinct anonymous recorded symbols. In the scored right-character positions there are exactly four and eight occurrences of the first B symbol in r1 and r2, and at least three and eight of the second B symbol, respectively. These are properties of the encoded cues and the eligible recorded stream, not an identification of the original glyphs, an empirical pronunciation or a reading.

## C742–C743: same gap across normalizations does not locate it

C739 establishes that the one r1 B1/B2 disagreement is the same editorial gap in both normalization arms, but does not give its location. The old r1 summary has five accepted words totalling 31 characters in one chunk, with four editorial cuts. The replay generates artificial five-word chunks having exactly the old all-gap confusion tables. In its first word there is one internal B2 cue, a shared false positive. Two later words begin with the complete cue, one begins with its leading symbol but not its second, and one with neither. The word with the leading symbol only can be placed after any of the four cuts; the aggregate scores remain fixed. All artificial symbols are independent of the actual cues.

Within this anonymous layout, the offset after the first through fourth word can respectively be anywhere in 4–15, 8–19, 12–23 and 16–27 counted characters from the start of the agreed chunk. These are intervals from the minimum four-character word length and the observed total, not physical distances. The artificial placements can attain each of those offsets while preserving all four cue scores for the eligible chunk. They do not reproduce the full role-type tables, lengths of the actual words, or rejected archival fragments. The archived scores and parse logic are therefore insufficient to identify even which of the four editorial cut ordinals distinguished the cue predictions. A future adjudication would first require authorized registration of the particular agreed run and decision offset, then an independent judgment of the specified physical or linguistic endpoint. Neither is currently observed.
