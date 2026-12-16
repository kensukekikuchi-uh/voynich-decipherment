# C74-D and C76-U | Which expansion fits an apparent abbreviation?

**Unlabelled frame overlap recovered the exact expanded spelling on 76–82% of the changes it made. A reversible coding rule recovered none.** This uses the same three Latin witnesses and chapter split as C71, after the earlier results were seen. It is a mechanism check and a reason to try another source, not independent confirmation on new material. There are only five registered unit slots across the three witnesses. No evidence about a Voynich expansion follows from these counts.

| Witness | Held unseen / need change | Changed | Correct S / D2 / H | H wrong (ruined) | H correct / changed | H correct / need change |
|---|---:|---:|---:|---:|---:|---:|
| B | 3379 / 1167 | 602 | 0 / 0 / 460 | 142 (0) | 76.4% | 39.4% |
| F | 3068 / 1131 | 584 | 12 / 0 / 480 | 104 (0) | 82.2% | 42.4% |
| Va | 3192 / 939 | 528 | 0 / 0 / 420 | 108 (7) | 79.5% | 44.7% |

H has the same per-position correctness and change flags as the simpler D and V in C76. Do not attribute this success specifically to a hypergeometric formula. H's count of corrections also equals the earlier labelled L0 counts, but H ruined seven previously correct occurrences in Va where L0 ruined none. These are not identical results. Correction here means complete agreement with the annotated form, not merely detecting that the original is short. The main H criterion passes all three witnesses; the D2 criterion passes none.

## What was held fixed?

Source: [Burchards Dekret Digital](https://burchards-dekret-digital.de/html/project.html), Akademie der Wissenschaften und der Literatur, Mainz, [pinned TEI](https://gitlab.rlp.net/adwmainz/projekte/burchards-dekret-digital/data/-/tree/8f8bc91e4bbe9fa931a94f047b61780a4a2f84a8/tei/mss), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). These copies of the first book of one eleventh-century canon law work are Bamberg (B), Frankfurt (F) and Vatican Pal. lat. 585 (Va), not three independent works. Use C71-A and B from commit b083e0b for aligned word slots, normalized raw spelling a, reference e and alternating chapters. Neither new predictor reads training expansions. The parser also prepares the held annotations, but the new forecasts are checked by full replay before scoring them. This is a staged dataflow, not access control.

For each witness use the 117 training chapters T and their raw vocabulary V. Only held occurrences in the remaining 116 chapters whose spelling a is absent from V are scored. Keep C71-B's S registrations and fire only on words containing exactly one registered position. S chose *both* a unit x and its replacement among eligible candidates. Separate those decisions: retain the x mask but score all possible outputs y, including those the old filter dropped.

* For a candidate y (1–4 units and not containing x), let m count different frames (u,v) of total length at least three for which both uxv and uyv belong to V. Let h and k count vocabulary types containing x and y anywhere. S took the unique top m^2/k among eligible y. This mask registers 1, 2 and 2 units. All changes use the original word only; no iterative expansion.
* C74-D uses every y with m>0 plus every other single training unit. Replace x throughout T. Encode the transformed words and a reversible side stream. At every potential y start emit 1 for a true substitution and advance by the length of y; otherwise emit 0 and advance by one. Emit nothing for a nonmatch. Reversal was checked over the entire training vocabulary for all 427 candidate pairs. Price the character stream (word endpoints included) by order 0, 1 or 2 and the binary side stream by order 0, with the upper-rounded adaptive cost ceil(1024 log2(2N+d)) minus floor(1024 log2(2c+1)) for d possible outcomes, N past events and c prior matches in that context. This is not a complete compressed file or an out-of-sample code length. D0/D1/D2 each minimize their corresponding sum. G abstains unless D2 improves the training cost; it changed nothing in B or F and ruined seven in Va.
* C76-U uses all y with m>0 for the same x. For every 1–4 unit t collect the distinct frames F_t with utv in V. Write a0 and b for the sizes at x,y, with universe N the union of all frame sets. F maximizes b, M maximizes m, D maximizes m^2/b, V maximizes m^2/k without the old filter, and H minimizes the exact upper-tail mass P(X>=m) for a sample of b frames from N with a0 marked. This is a ranking device, not a calibrated probability test. Resolve ties by the smallest code-point string. F as a method is not F the witness. The frequency rule F made no correct changes.
* Of 464, 481 and 460 strict reference answers in the old candidate pool on fired occurrences, respectively 463, 468 and 459 failed k>=2h. Other exclusions overlap. The effect of removing that one restriction alone was not tested.

## Scoring and replay

A basic pass requires C>=30 full corrections, C>=W wrong changes, 20C>=X required changes, net J=C minus ruined greater than S, positive J after dropping each chapter, at least 12 chapters with nonzero J, and nominal positive sign upper tail <=1/200 ignoring ties. Among types with a single held reference form require at least ten corrections and at least as many corrections as wrong changes. The chapter signs are not guaranteed to be independent. The primary checks additionally require D2 to beat D0 and D1 in J, or H to beat F in J, respectively. H's minimum leave-one-chapter gains were 350, 341 and 299. No reweighting across witnesses.

Use Bash, CPython 3.12.16, Unicode 15.0.0, standard library, one CPU, assertions enabled. Set BDD_DIR to a folder with the three authorized files pinned in census71.py and C71_DIR to the C71 folder at the above commit. From here:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
( cd "$C71_DIR"; sha256sum -c SHA256SUMS )
cat "$C71_DIR/census71.py" "$C71_DIR/learn71.py" code74.py frames76.py |
  python3 -I -B - "$BDD_DIR" | tail -n 6 | cmp - expected.jsonl
```

No network access is needed. The preceding five lines reproduce C71-A/B only. Combined verified stream: 10,570 bytes, SHA-256 67eaaa36b2b34c2f6c4d69ceb16656c7b0db8ea7d172f7ee22ba33316a5efe0e. Last six lines: 7,005 bytes, SHA-256 04ead7169ba42ab3255ebd2a7dddf1a445a6ffad67d49ab99acc914480179f2f. Only aggregate results, digests and code are distributed; large integers require exact parsing.

1. C74 checks and T occurrence count, raw digest, alphabet size, registrations, candidates and candidate digest by witness.
2. C74 baseline costs, candidate count and cost/table/prediction digests, with G registration counts (see learn74 for order).
3. C74 S/D0/D1/D2/G 18-field rows as in C71-B, basic flags and primary flag.
4. C76 checks and vocabulary/frame/piece counts, frame digest, registrations, candidate count and digest.
5. Exact tail, table and prediction digests plus first-choice tie counts for F/M/D/V/H.
6. S/F/M/D/V/H rows as in C71-B; [strict proposed, m<4, left neighbors<2, right neighbors<2, k<2h, 20m<h]; basic and primary flags.

Rule, input, predictions, outcome and independent comparison manifest SHA-256:

```
C74-D
5067a44b85e1f52284ea96cebbead63edf6d0a557ba695e900f1bb76723a1091
d4be8b75482d231811eb835c4640c513cfdc19bf798f3c704b6bb5a108547228
797c8cc3a9e33da1ffdcccacb4bb92fc7b3d9545dba24f1e62d1634e5fd993be
351951587175223e3653cb2b4dd6ff8d25f6ddf5d044a0e559750b7b04e29e06
ff42b7e9ac7762af63df86783f5c1fdf8c1ada5b4cb89ffdfa96c56df54b6d20
C76-U
2342892e3daeee6bca1ca2f6407c4223066824b88d53de063e87f81e4b1d11d7
5ff599cb0ab5ccd23ee8440a7bf2800cf840df7ccace1ddb270401ff547cb421
da65116eba91cbf2e642a6ec626dc14521d187612e0cb9f6e3ac2f750294c1ab
9db6b0e428fdffaacf1fcaf5a1c503147198b7c1f3e766486c8082e30f15b624
051fe84afc09379f3c7cfe0944c27ecdf633d27a437a55bdef25faf31a64df86
```

Independent comparisons agreed on all 327 shared fields for C74 and 405 for C76. The two approaches are follow-ups on the same previously examined data, not independent tests.
