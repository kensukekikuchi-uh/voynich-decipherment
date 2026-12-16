# C80-C | Direction along a closed word path

**The primary three-transcription criterion did not pass.** Across the eligible loops, the order-three model trained on different material from each transcription preferred the observed order in the aggregate. But in ZL the direction agreed in only 11 of 13 quire groups. Its one-sided sign fraction is 92/8,192, above the fixed 1/200 cutoff. This is not a shortage of eligible groups or pairs.

| Actual closed segments E | Pairs | Changed four-grams m | Positive groups | Bits per m at order three | Decision |
| --- | ---: | ---: | ---: | ---: | --- |
| ZL, grouped units | 165 | 922 | 11/13 | +0.4446 | No |
| IT, grouped units | 249 | 1,583 | 13/13 | +0.4488 | Yes |
| RF, grouped units | 233 | 1,453 | 12/13 | +0.4107 | Yes |
| MA control | 181 | 1,242 | 27/32 | +0.2031 | Yes |
| GA control | 226 | 1,747 | 55/72 | +0.1407 | Yes |

## What changed, and what did not

The earlier C79-W reversal changed which words sat next to the ends. Here we select the most frequent word in each previously held run, breaking ties by its sequence of training indices. If it occurs at least twice, keep its first and last copies in place. Reverse just the order of the words between them. Require at least two internal words; avoid one-unit anchors on the outer edges of the run. Drop unchanged runs and reversals already in training. No search for an alternative anchor.

This reversal preserves both end words, every word spelling, the entire multiset of **unordered adjacent word pairs**, and all unigram and bigram counts of the encoded units. It is its own inverse. At a contact p→q the order-two contribution depends only on the last unit of p, the separator, and the first of q. Order three adds one unit of context on either side. The two contact costs computed edge by edge reproduce the total cost differences. Any additive effect of p alone plus q alone cancels on a closed path, but the actual contacts of terminal and initial symbols need not match. A positive difference favors the observed direction. Neither physical reading direction nor semantics follows.

The three grouped-transcription excesses over order two were +0.1438, +0.1126 and +0.1138 bits per changed four-gram. None independently passed its group rule. As a sensitivity analysis, C closes runs of three words or more with one **artificial** last-to-first edge and includes reversals even at ties. Both order three and its excess passed on all three grouped transcriptions and both controls there. That extra edge was never observed and cannot rescue E.

Each decision requires at least 100 pairs and 100 changed four-grams, at least 12 nonzero groups, a positive total after removal of any one group, an inclusive one-sided sign fraction ≤ 1/200 and a total gain of at least 0.05 bit per changed four-gram. The sign fraction assumes exchangeable group signs; it is not an established historical sampling probability. Transcriptions and repeated tests on the same runs are not independent evidence. MA/GA are known German control sequences routed through the existing C79 procedures, not tests of the manuscript language.

## Offline verification

Use CPython 3.12.16, standard library, no optimization flags, Bash, one CPU. Place authorized copies outside this directory, with INPUTS containing ZL3b-n.txt, structure/IT2a-n.txt and calendar/RF1b-er.txt; source copies as in the [pinned tree](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw). For M use the complete [Giessen Promptuarium medicinae HTML](https://www.uni-giessen.de/de/fbz/fb05/germanistik/absprache/sprachverwendung/gloning/ch/1483pm.htm) including its header (Seidensticker transcription; personal non-commercial research). The page wrapper varies: check the preformatted body, lines and sections. For G use the [TextGrid TEI](https://hdl.handle.net/21.11113/4gssq.0) of Grimmelshausen, Simplicissimus, from the Borcherdt edition; [metadata](https://textgridrep.de/browse/4gss0.0). See C56 for provenance and terms. Raw inputs and per-position assignments are not included.

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
python3 -I -B cycle80.py "$INPUTS" "$PROMPTUARIUM_HTML" "$TEXTGRID_TEI" | cmp - expected.jsonl
```

The first line contains synthetic checks and ordered E/C position receipts per target, each with pair count, m and digest. The second verifies C79 inputs, prior costs and all 44 old comparisons. The third contains E and C, each with a digest of ordered row differences and three summaries (order two, order three, excess). Each summary gives positive, tied and negative pair counts, then [positive, tied, negative groups, total, minimum after one deletion, upper numerator, denominator, decision]. Costs use 65,536 units per bit. Use arbitrary-precision integers for counts.

The original stages were frozen separately. The offline replay checks internal digests before scoring. All 7,582 output bytes were reproduced on verified inputs in memory. Independent checks matched all 22 position receipts, all three replay hashes, 22 row digests and 66 score series. No raw text, per-position values or fitted key is supplied.

Rule, pretest, prior replay, results and independent comparison SHA-256:
```
c0154ea0ac75ebba781b9704f6fcf01a6a991c19b25bfb24bd7f007246fdf53d
fc2703dd2b00759a328cbd899b067470786c6e35c0bc74e96b45094d263cca88
58b01a14a4b70833986c9257b70902926a393c8ded280c58bc466a4d4898622a
a991c998e9a6d6eb16dcf0d03b393794e61144d32fb9fe711fc21f645f5ddee4
ce93f3e28258cadaa5771a0d82666532a6a63dec089806b6f0ebaede3975102e
```
