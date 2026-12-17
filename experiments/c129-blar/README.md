# C129-B | Bee larvae: exact marker distances, not an exact passage

The three-marker and five-marker layouts in [J. Stolfi's 6 October examples, posts 1033, 1037, 1040](https://voynich.ninja/thread-4746-page-104.html) both occur at the named beginning f114r.4 in all three fixed transcriptions. At that beginning exactly one window in each version passed the length screen. Each strict layout had one exact choice there and **no exact choice on any other face**. None of the three transcriptions reproduced the complete posted 236-letter string byte for byte. A marker layout is not the string, and the string is not a translation.

| Transcription | Other-face windows of 199–251 letters | Strict D eligible / better | Strict M eligible / better | Relaxed A better | Relaxed G better |
|---|---:|---:|---:|---:|---:|
| ZL | 953 | 101 / 0 | 8 / 0 | 8 | 0 |
| IT | 948 | 84 / 0 | 7 / 0 | 9 | 0 |
| RF | 953 | 98 / 0 | 8 / 0 | 8 | 0 |

Better means a smaller log-distance to the source lengths, not a more exact copy of the reported target gaps. Requiring five markers leaves very few eligible alternatives. The three versions are transcriptions of one manuscript. The article selected the example; this is a reconstruction, **not** blind identification among 243 items.

## Fixed comparisons

C127's order-sensitive windows use 1 through 7 consecutive P0 rows, not an inferred author paragraph ledger. Each unknown counts as one non-marker. Overlapping possible markers are enumerated, but only ordered nonoverlapping selections are legal. Count exact assignments and independently minimize the sum of floor(10^9 × ln(e/(r h))²) over positive inter-marker and end gaps, using two decimal precisions. Neither the article's displayed residuals nor a fitted local rate determine ranks.

* D: three canonical markers, source gaps 2,25,12,2; reported target 13,131,62,15. A allows the six C126 alternatives independently. M: the three canonical markers with the additional two specific markers in their posted order, source gaps 2,12,12,8,3,2; target 13,64,63,40,17,15. G relaxes the three canonical markers and permits two more alternatives for the second marker. All use r=5.338. The strict D/M test requires an exact match at the named start, no exact match on other faces, at least one eligible competitor there and a strictly lower distance at the named start, separately for each transcription. It passes.
* F and I: two proposed short entries competing at f112v.35. Use one specific four-letter marker, h=2,5 or 1,4 with r=5, no length screen. The target 8,22 is **inferred** from the proposed length 34 and lead gap 8. No width at that start reproduces it. F is closer than I there in all three, but one or more other-face windows beat even F. This does not settle which, if either, entry is present.

## Reproduction

Python 3 with NumPy, lxml and the checked C127 sibling plus its dependencies. No network:

```sh
sha256sum -c SHA256SUMS
python -B markers.py --toys
python -B markers.py --aggregates
python -B markers.py BLAR_236 IVTFF_DIR
```

BLAR_236 is the single ASCII string formed by joining the four lowercase terminal sequences after the 236-letter entry in post 1033, inserting the canonical marker at the three joins. The digest pins this edition; do not mix with earlier lengths. Use the same three untouched input files as C127. The first two CLI checks were run in memory. Expected line 1 per version [window count, prior window digest or empty, new digest, [target B count,digest],[target F count,digest]]. Line 2 per version and test [digest of ordered exact-count and minimum-cost pairs, three aggregate rows, number of full posted-string copies at the named start or −1 for short cases]. Rows: named start, all other starts, other faces. Fields are total, length accepted, windows with exact hits, exact choices, distance eligible, best cost, better/equal/worse relative to target. Missing cost or comparisons use −1. P is the author string alone. No raw data, solution keys or individual assignments included.

Registration SHA-256 `bcd3c553085e948eae10f9b44aeb9e1e0b0b55f57afd0163b5e8e809ce427b48`; independent comparison `d59ece1a29657e73bfc4aa1a2ad9ee6dad49e8084a9cbbe039e12c6711451ae4`. Both ledgers identical, including all 22 score digests. Primary synthetic checks cover 456 comparisons against direct enumeration.
