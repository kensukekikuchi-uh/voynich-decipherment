# C158-A | A directional motif need not come from a branching process

**Synthetic counterexample, not manuscript evidence.** The local statistic below can pass all six of its tests even when each new word is made only from the immediately preceding word, by changing just one character, and the entire sequence admits the reverse construction too. A word can be close to two later words without having generated both.

For 10,800 distinct 16-character binary words, split at floor(10,800 g/23), examine each within-group triple of distinct words in time order. Connect two if they differ by one single-character edit. Here that is Hamming distance one; there are no triangles. Count only triples with precisely two edges. F, M, B count the common endpoint of those edges at first, middle or last position. The basic W test allows span at most 24. A and L use spans 8 and 64; S, N, R are W limited respectively to equal-length words, at least two index steps between each adjacent pair of positions, or words occurring once per group. Thus **S and R are identical to W in this construction**.

A pass requires F+B at least 100, at least 12 groups with F unequal to B, F at least 55% of F+B, a nominal right-tail binomial sign fraction at most 1/100 (ties omitted), and total F−B remaining positive after dropping any one group.

## Witnesses

A block starts at z[0]=0. Flip the listed low-bit numbers, least significant bit numbered zero, to obtain the remaining z values. For position i with (q,j)=divmod(i,m), use the 16-bit binary word with high twelve bits q XOR (q shifted right one), and low four bits z[j] XOR ((q mod 2) times z[m−1]). The high prefix takes a Gray-code step at a block transition; the low suffix stays the same across that transition. No full word repeats.

* At block size 5, flips 0,1,0,2 (fourth path), W passes with F=11,066, M=28,096 and B=7,910. A ties on every group.
* At size 7, flips 0,1,0,2,1,3 (22nd path), W gives 9,830 / 22,818 / 5,304. Even N gives 4,526 / 1,479 / 0. F exceeds B in all 23 groups for every variant. Reversing each group exchanges F and B; reversing the **whole** sequence, separately, still allows every next word to be generated with one substitution.

These are the first passing W and six-way witnesses in the registered order, not minima over all possible strings. Enumerate m=3 through 16, lexicographic flip lists, first flip zero, each new bit number at most one above the largest previously used and at most three, skipping revisited suffixes. Stop at the first six-way witness. The screen counts pairs of neighbours on each side without using middle-centre counts. A one-bit Gray prefix change reflects the block index by XOR with a low mask of ones, so every such neighbour uses the same offset within its block. Direct scoring and reverse checks follow screening.

## Replay

Python 3 standard library only. No downloads or manuscript inputs.

```sh
sha256sum -c SHA256SUMS
python3 -B chain.py --toys
python3 -B chain.py --aggregates
python3 -B chain.py --exact
```

The synthetic tests compare 1,020 counts with triple enumeration and 68 screen outputs with direct counting. The second command mode checks both witnesses; the third repeats the ordered search. All were run. A separate implementation reproduced the full result byte for byte (SHA-256 2dd794c5af133c71f2156a473374d77c217cb642fbfb96682f2ad4279bc43ba6). Registration: bd5256669fa6712ef88dca3a96593a95ce981115c542df1e6c0de6fe4e5ca1d4. The one JSON line contains first W and first joint witness, each [m, flips, rank, six rows W/A/L/S/N/R]. Rows give F,M,B, positive/tied/negative group counts, nominal upper numerator and denominator, minimum leave-one-group difference, digest of the 23 F/M/B triples (compact JSON + LF), eligibility and pass.

The sign fractions are **not** random probabilities for this deterministic, searched construction. No inference about a historical author, the Timm–Schinner generator or MS 408 follows. C148-D remains unmeasured.
