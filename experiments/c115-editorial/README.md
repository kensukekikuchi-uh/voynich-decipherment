# C115-E | What does an optimal matching cost in paragraph starts?

**One cannot retain the paragraph starts shared by the two annotated transcriptions merely by adding starts.** Even allowing every source entry to move freely and every unmarked Han character to vary independently, at the [C111/C113](../c111-c113-assignment/) optimum one must forgo at least 150, 163 or 147 of the 276 common starts, depending on transcription. These minima are attained within the model. An omitted start is a row that is no longer first in a segment, not an omitted row or a lost passage.

## Fixed comparator

Source: [Chinese Wikisource contributors, revision 2490492](https://zh.wikisource.org/w/index.php?title=%E7%A5%9E%E8%BE%B2%E6%9C%AC%E8%8D%89%E7%B6%93&oldid=2490492), [CC BY-SA 4.0](https://foundation.wikimedia.org/wiki/ToU). The main runs checked the revision and content projections independently of the HTML wrapper. C115 wrapper: 140,669 bytes, SHA-256 4fcc454bc9a6d050fde08ee89c20d802fe40023f3cf336724b5b420690d74f59. This digital edition is a comparator, not a verified copy of [Stolfi's edition](https://www.ic.unicamp.br/~stolfi/EXPORT/projects/papers/voynich/2026-02-10-sps-is-sbj.pdf). For the [three transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw) see [C100](../c100-cohort/) for attributions and normalization: first alternatives, P0, the same 23 faces ending at f116r locus 30. They are not independent manuscripts.

Use the W1 comparison defined in [C102-B](../c102-capacity/): 359 first blocks with headings, possibly including annotation. Require **every** 主治 in a matched block to be rendered as one of the three strings daiin, dair or laiin, choosing afresh each time. Every other Han character can cover any 1–8 letters regardless of the character or its other occurrences. In other words, the lengths of all portions before, between and after these markers must simultaneously fit that one block. Further accidental marker-shaped substrings need not correspond to source markers. V counts each normalized unknown (#) as a letter but never uses it inside a marker. Sensitivity U declares an entire segment containing # eligible for **every** block.

Within each face read the P0/Pc/Pr stream in file order. From each tagged paragraph (including both opening and closing lines) keep the first P0 if any. Use the exact pair (face, integer locus) and intersect the ZL and IT sets, 283 starts each. All 276 shared addresses occur in each of ZL, IT, RF, including all 23 first rows. RF projects a mark, not an independent vote. Locus numbers do not certify identical physical lines, and editorial marks do not certify star positions or original divisions.

Partition every P0 row once, into 330 segments of one to seven consecutive rows confined to a face. Use distinct source indices and attain H matches, the established maximum. Count even the one unmatched segment in IT V when scoring starts.

| Mode | Transcription | Required H | Max retained J | Min missed (276 − J) |
|---|---|---:|---:|---:|
| V | ZL | 330 | 126 | 150 |
| V | IT | 329 | 113 | 163 |
| V | RF | 330 | 129 | 147 |
| U | ZL | 330 | 168 | 108 |
| U | IT | 330 | 128 | 148 |
| U | RF | 330 | 139 | 137 |

The conclusion is conditional on requiring H. It does not measure the cost of giving up matches, test another edition, establish that 330 was the physical count, or establish any interpretation of MS 408.

## Integer certificates

Give entry j a nonnegative integer price p_j no higher than λ. Take D positive, t a signed integer. For every eligible segment e define

    r_e = D [e starts at a common mark] + max({0} ∪ {λ − p_j : j eligible for e}).

Let Z be the sum, over faces, of the highest path value for weights r_e − t, without constraining the number of segments. Each used price occurs once or less. Hence any legal 330-part partition with H matches satisfies

    D J ≤ B = sum(p) + 330 t + Z − H λ.

A real-valued LP only proposes prices and search hints. After rounding, check eligibility and bounds as integers; recompute Z by forward and backward dynamic programs. This gives U = min(276, floor(B/D)). Here U in a ledger's numeric field denotes an upper bound, distinct from the sensitivity mode U.

For a lower bound, seek a cover using integer hints and Hall cuts, independently check a matching without reusing an entry, and verify each match on original normalized strings as well as masks. Check all row boundaries, H, and the retained marks. A search failure supplies no negative evidence. The primary and a second independent solver each attained their integer upper bounds on every branch. The initial independent attempt attained only ZL in U and left the other five open; its unchanged record is included. The two exact witnesses or price vectors need not coincide.

## Offline replay

Keep the sibling [C102](../c102-capacity/) and [C111/C113](../c111-c113-assignment/) folders intact, including C102 expected-b.jsonl. From this folder with local originals as in C102, CPython 3.12, NumPy, SciPy/HiGHS, lxml and assertions enabled:

```sh
sha256sum -c SHA256SUMS
python3 -I -B starts.py --toys
python3 -I -B starts.py --aggregates
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B starts.py "$WS_HTML" "$IVTFF_DIR"
```

The full calculation ran in memory with source and preflight checks, then regeneration before scoring. The offline adaptation exercised nested imports in memory, 1,260 artificial upper-bound checks and 84 constructive checks against enumerated optima, and all stored aggregate arithmetic. The directory CLI was not separately run on local originals. Discovery uses up to 360 integer solver calls overall, 10,000 branch nodes per call. Solver versions may affect prices and witnesses. The full comparison requires matching certainty; a different run that cannot reach an upper bound has not reproduced the result. The hashes do not replace the need to reconstruct the certificates.

The four ASCII JSON lines of expected.jsonl are: preflight [C111 preflight SHA, [ZL, IT, shared] counts, per transcription [three projected counts, shared face-first count, ordered three-flag matrix SHA]]; primary score; second independent score; initial independent score. Each score row is [H, marks, D, λ, sum(p), t, Z, B, upper, lower, min missed, max missed, exact, full retention impossible, prices SHA, rewards SHA, face maxima SHA, witness SHA]. A missing lower bound or max missed is −1, and the missing witness digest is null. Hashes use compact sorted-key ASCII JSON and one final LF. No original texts, row-level matches or keys are distributed.
