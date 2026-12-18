# C539–C542: when separately counted alignment opportunities overlap and when they cannot

These are new deductions from the frozen C385–390 aggregate and its exact method file, not a new manuscript or Latin comparison. No original text, names, fitted key, window address or raw transcription is read. The prior method is hashed, not executed.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c385-lexicon-size-and-extension/expected.jsonl ../c385-lexicon-size-and-extension/replay.cjs | diff - expected.jsonl
```

The four historical word slots and the two separate withheld phrases use the earlier whole-entry agreement and internal padding rules. The reference is the same known Latin edition; none of the aligned words is externally established to correspond to a manuscript word.

## The two tested four-slot orderings admit different position tuples (C539)

C389 enumerates the same 362,853 in-chapter increasing four-position tuples in either case, with each of three gaps between one and three tokens. The orientation switch reverses the four source slot signatures, not the domain of candidate reference positions. The local gate compares the word-internal repetition-count signature at each slot before requiring one injective map shared by all four. It admits 22 position tuples in one ordering and 10 in the other. If the signature vector were a palindrome, both local tests would admit exactly the same positions. Since the totals differ, the two exact shape vectors differ. A fixed increasing reference tuple has only one shape vector, so no tuple passes both. Thus there are 32 different eligible position tuples across the two orders.

The C390 replacement counts combine across distinct tuples: 8 need three replacements, 10 need four, 11 need five, two need six and one needs seven under that fixed common-map rule. This is not a count of independent tests: windows may share reference tokens, spans or chapters. It does not identify a reading direction on the original manuscript.

## This is not every ordering of the slot signatures (C540)

There are four source slots and the signature vector is not palindromic, so there are at least two different individual slot shapes. Permuting a four-entry multiset with at least two shapes gives 4, 6, 12 or 24 distinct shape orderings, depending on multiplicities. Only forward and reverse were evaluated in the described window search. At least two other shape orderings are untested, but none is assumed to be historically permitted or to pass. This deduction concerns the local signature patterns, not distinct underlying injective assignments or the full word order of a text.

## The two withheld phrases also have disjoint local opportunities (C541)

Each withheld phrase is tested on the same 13,824 within-chapter adjacent two-token positions. Its local gate checks lengths of the two slots and the archived encoding of the multiset of character-specific paired slot counts. The 17 versus 7 accepted positions imply that the two gates differ on the fixed domain. A target window has one such signature, so it cannot be admitted for both phrases. The same is true for the ordered pair of letter bags, not its written spelling order within either bag. The two matched sets therefore supply 24 distinct position windows and 18 distinct ordered bag pairs (11 plus 7). This does not distinguish neighboring overlapping windows or prove distinct chapters. As in C388, the already-tabulated extension with any existing active map has zero outcomes; that is not a test of an externally established meaning or a new study.

## Position tuples, spans and token-disjoint opportunities (C542)

With three increments of 1–3, the number of choices having the same total increment from the first to the last token is at most seven (attained at total six). Therefore the 32 eligible four-position tuples occupy at least five different (chapter, start, end) spans. This gives no chapter count or token-disjointness. For the 24 adjacent two-token windows, use a graph with token positions as vertices and eligible adjacent pairs as edges. The graph is a union of paths within chapters. Alternating edges along each run guarantees that at least 12 eligible two-token windows can be retained without reusing any token position. This is an existence bound without actual positions or a promised allocation between the two queries. Disjoint tokens would still be from the same known reference and are not independent historical or semantic attestations.
