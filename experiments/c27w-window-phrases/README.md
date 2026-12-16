# C27-W | Repeated word types with a fixed one- or two-word reading inside each window

**Local fits exist in A, not in M. No translation is inferred.** This is the window search only; it does not test reuse of a selected dictionary in the surrounding text.

For a manuscript interval containing K distinct recurring pure types, each pure type must always consume the same ordered tuple of one or two consecutive Latin words in that interval. Different types may share a tuple. Each impure slot independently consumes one or two arbitrary words. No omission, reordering or crossing a source chapter/book end is allowed. The target source is searched in forward and reverse word order within each unit. The lexicographically first successful width string represents each start, not necessarily the only solution.

There are 12,830 inclusion-minimal intervals across three transcriptions and two cutoffs, each tested against the two sources in two directions. Any valid longer solution meeting K contains a valid minimal interval. Empty branches therefore exclude such a longer solution for **this source, segmentation and model**. Positive starts use a separately chosen dictionary in each window. They overlap and are not independent trials. Having a two-word value in a selected representative is not evidence that it was required.

| Source | K | Window × start opportunities | Successful starts | All-pure successes | Representative with a two-word repeated type |
|---|---:|---:|---:|---:|---:|
| M | 11 | 107,647,008 | 0 | 0 | 0 |
| M | 16 | 66,878,710 | 0 | 0 | 0 |
| A | 11 | 13,428,285,270 | 284,948 | 99,777 | 244,553 |
| A | 16 | 11,202,994,710 | 16,093 | 5,708 | 15,360 |

All 12 A branches have a fit. At K=16 the all-pure counts for IT are 2,901 forward and 2,694 reversed; RF has 57 and 56; ZL has **no all-pure windows** at this cutoff. The large differences in pureness are properties of the transcription conventions. M contributes 13,978 tokens in 77 chapters, A 960,420 in five books. The two search spaces and vocabularies differ sharply.

## Numerical reconciliation and provenance

- The registered C27-W specification SHA-256 is 17732a263a01cef58497279d09d7ab9952e27bf9c55c5ae8ebc015f254e5410d. The aggregate table uses exact integers; use a reader supporting arbitrary precision. Its start denominators were checked against all twelve registered pairs of directional denominators. The counts above include all six transcription/cutoff combinations and both directions where applicable.
- Two implementations originally disagreed on 1 of 24 branches. A single 64-window frame differed: IT, K=11, A forward, book 5, window ranks 2,433 through 2,496. The initial empty frame was preserved. A targeted repeat of the original validator, a separate repeat of the other implementation and a third independently coded frame solver all found 863 successful starts, in 10 windows, all pure. Their 16-field row streams including representative-width hashes agree. The historical cause (original computation versus initial receipt) is unresolved.
- Frame stream: 9d225520fb14cc9aac74d04ba4fc1170a2f32fa58ea0588cec529b4d9ad3ed73. The affected branch changed from 43,545 to 44,408 starts, with 574 distinct successful windows in both counts. The other 204 frame summaries were retained; this branch was reconstructed directly from them and the repeated frame. Its reconciled digest is 90e3f4866584c55576cbc50ba542cfc8747f94f9e6d398f057d5346aa4c5f974.
- The archived second implementation's full numerical stream checksummed to db1c0b9629d84b9362a5b673a47f7538b8131a56160a1f9848955569b1e3b6af (301,041 rows). Omitting just these 863 rows reproduces the original validator's 300,178-row stream ddc20f9856e2773f83ce229fad06e983179bc338aeb081829ee3cb7ca8db6f7b, all 24 original branch hashes and six checkpoint prefixes. The 23 unaffected branches were checked by digest, not all newly re-run. The original validation manifest was 27080b6194eed063f4f7fa611603080c968d420d49e4f8f1cf0c6f8854364c73; the separate reconciliation manifest was 5a980cfde754d5198b5074ebe2d8e22222828c18f94abe24d5937096a8f0bcae.
- The original second implementation's branch TSV digest, not its large per-start stream, is retained inside branches.json. No lexical outputs or candidate assignments are included. The third solver's registered frame scope has SHA-256 0693c0ce0b2e2451ed0c1f8197b597034d5a892b18b745d0776ab0560dd687a4.

## Reproduction

[Transcriptions, pinned revision](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw); [M, Macer digital JSON snapshot](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer_complete.json); [A, AlCorpus 0.4.0](https://zenodo.org/records/21065898). Use only authorized unmodified copies, not a similarly named alternate edition. See the Japanese reconstruction specification in W-SPEC.md for the five byte digests, sampling, search, ordering, exact pruning and full stream format. The full 24-branch exercise is specified for reimplementation; **the included executable reproduces only the disputed frame**.

Bash in this directory, Python 3.12 standard library, no optimization and no network. Set ALCORPUS_ZIP and IT2A_N_TXT to the paths of the respective files. No position-by-position outputs are written.

```bash
set -o pipefail
sha256sum -c SHA256SUMS
python3 -I -B frame39.py "$ALCORPUS_ZIP" "$IT2A_N_TXT" | cmp - frame39.expected.json
```

The first result array records toy counts, window and Latin input signatures, frame count, total length, minimum and maximum lengths, pure window count. The second gives hits, nonempty windows, canonical row digest, numerical digest and per-window summary digest. The frame search was run over byte-checked RAM inputs. The local-file version preserves the solver, removes position-level reporting, and locks the input/output checks. Its syntax and 400 small forward/reverse enumerations were checked separately; the local-file command is not a claim of an additional full execution.
