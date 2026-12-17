# C130-X | Do the letters **before** the markers repeat too?

**No.** The source table in [post 1033, 6 October](https://voynich.ninja/thread-4746-page-104.html) places the same two characters immediately before each of the three primary markers. If those two characters always emit the same respective nonempty strings, each of the three gaps must end in the same concatenation. For the reported layout, no two of the three endings even share the last letter. This holds in the posted target and in ZL, IT, RF. The previous exact match of marker gaps is real; extending it to a fixed spelling of this repeated noun is not possible in this model.

## Coverage

Retain the single length-qualified interval from the specified beginning in each C129 source. Preserve marker order and try all placements, not just the reported positions. A gap of h characters must contain at least h letters. The two repeated characters occupy the whole first gap of e₀ letters. In any later relevant gap of e letters they can occupy a suffix of at most e−(h−2) letters, leaving space for the other characters. A common suffix of length e₀ is therefore both necessary and sufficient for the pair: split it at any common interior boundary and distribute the rest among singletons. There is no upper length limit and different characters need not have different spellings. Variable output on the marker itself is allowed.

With three canonical markers, all four sources each have 14 feasible placements by length; with five strict markers there are 12. Allowing variations gives 82/82/97/97 and 59/59/76/76 respectively (posted/ZL/IT/RF). **No placement in any mode** permits both repeated characters to remain fixed. In the relaxed comparisons a one-letter suffix sometimes survives, but the first member of the pair cannot be fixed even if the second is left free. These checks do not rule out contextual variants, reordering, other source texts, a different boundary or an unrelated writing system.

The first protocol S stopped before scoring (primary non-letter guard, independent missing import). A separate X registration handles the one unknown in ZL. For the lower bound no unknown can count toward a confirmed identity; for the upper, it can be any single letter in each position, comparing all three suffixes simultaneously. Markers are not created by filling unknowns. The bounds agree here.

## Reproduction

Python 3 with the hash-checked C129 sibling and its dependencies, from this directory, offline:

```sh
sha256sum -c SHA256SUMS
python -B endings.py --toys
python -B endings.py --aggregates
python -B endings.py BLAR_44 BLAR_236 IVTFF_DIR
```

BLAR_44 is the 44 Han characters from the left column (A) through (C32), including bracketed markers, excluding (A1) and not extending into (A5) or (A6). No normalization. BLAR_236 and the three transcription files follow C129. Replay must match the entire C129 position and score digests before checking this case. No raw data, readings or positions are included.

Expected line 1: Han digest, digest of the ID representation, two old C129 ledger digests, then per version [length,unknowns,raw digest,marker ledger digest]. Line 2 keys combine L (lower) or H (upper), source P/ZL/IT/RF and C129 mode D/A/M/G. Each has all-feasible / exact-reported arrays: count, maximum common suffix among three, maximum suffixes for 1–2,1–3,2–3 separately, counts permitting the final member alone, the first alone, both, both with identical primary markers too. Maxima may occur in different placements. Exact reported interval lengths are held fixed only in the second array.

S registration `7453f06f839ead5738184dfb56b43eba7066fff02906c1fd0868193014e0e170`, X `cf76445687d261c0b0b6086ab0085102d2b71099f48bd28fcb7c7a6ef5ffdcb7`. Both X files matched the second implementation byte for byte: comparison SHA-256 `79a6af69176bdf51463be2b4110ef78770bafebc7ad87e8d3d2167f0334772b0`. The primary implementation checked 424 explicit partition comparisons and 650 synthetic completions; the independent one enumerated 1,483 synthetic completions. Both CLI smoke paths passed after correcting a summary-only inequality across separately maximized suffix lengths. No scored file changed.
