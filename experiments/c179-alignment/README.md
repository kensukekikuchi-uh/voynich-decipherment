# C179-P | What the vertical-similarity summaries leave out

**A word close in horizontal position and a word at the same ordinal position can win in opposite directions under identical stratified summaries.** This is a constructive counterexample on invented lines, not an estimate for the Voynich manuscript. No manuscript text, locations, images, or input retrieval are used here.

## Two different comparisons

Earlier design C25-V compared a pair of words on adjacent lines with similar left coordinates to a pair farther apart. Its strata could fix a page and the distance in reading order (A), or the upper line and the difference in ordinal position (B). That does not in general compare two alternatives *for the same upper word*. For a shared upper word at index i, a lower word at i+1 and a lower word at i have different ordinal offsets and thus cannot be in the same A or B stratum on this line pair.

Here P asks: if just one lower candidate is close but at a different index, while the lower candidate at i is far, which candidate more often resembles that **same** upper word? Each P comparison uses one upper word. Every P candidate in this construction also survives *all eight* old stratum filters. This is not a demonstration that discarding single-sided strata can destroy information, although that is also possible.

## Construction

13 synthetic groups each contain one sheet with two faces. Each face has four paragraphs of two lines, with no intervening breaks. Each line has 18 nonempty tokens; all unused tokens are short fillers, which count in indices but are excluded as candidates. Row pair r is numbered 0 through 3. An upper token in column c=0 through 3 has ordinal i=3+4c and x=700+800c. All candidate boxes have width 100, height 60 and manual placement, with the lower line offset by 100 vertically. The lower positions in most cells are the same index i at x and i+1 at x+160. In the top-left two-by-two block i+1 is instead at x, and only the diagonal cells have an eligible lower i at x−160. The off-diagonal i is a filler. Cross-column comparisons cannot enter. Thus a near pair (horizontal difference at most 60) is distinct from a far pair (120 to 300). Only the two diagonal cells per face enter P.

The artificial one-byte symbols 0,1,2 stand for any three distinct non-ligating lowercase letters, e.g. a,b,d. Upper strings consist of four 0s. A hit is identical on face 0 and changes the last symbol to 1 on face 1. A miss consists of four 2s. For the same-index candidate the only hit per face is at r=c=0. For the different-index candidate the two hits per face are the two diagonal cells of the block in world 0 and the two off-diagonal cells in world 1. This preserves row and column hit totals. Filler boxes can be placed in order between the candidates; their precise positions are irrelevant.

## Reproduction and limits

From this directory, Node.js with standard libraries only:

```
node alignment.cjs --toys
node alignment.cjs --full
```

The second command regenerates both rows in expected.jsonl and checks the digest and exact serialization. Inputs are generated in memory. No network or writes. The first row gives the number and digest of eligible positions [group, face, r, i, lower index, signed horizontal difference], the eight sets of [strata with both sides, near, far, Cartesian comparisons, paired-prefix comparisons] and the number entering P. Order is group, face, row, i, lower index.

For the second row each world gives [distance digest, old summaries, P summaries]. Flags U/X/M/T/R are Levenshtein distance ≤1, =0, =1, ≤2 and byte-string distance ≤1. For each stratum family A–H then each flag, use the full Cartesian product, then pair the first, second etc. in original order until either side runs out. With h=18+(lower index−i) and lengths 4,4, A fixes face, h and lengths; B fixes line pair and index offset; C adds i to A; D adds index offset to A; E/F/G/H restrict A to unbroken paragraphs, non-auto boxes, lengths at least 4 and non-auto-placed boxes, respectively. These last four restrictions do not further filter this toy. A diagnostic digest compares per-stratum denominators, hits and signed comparison counts within the run. The 80 aggregate rows agree across worlds. The five P rows follow the same flag order.

Each summary gives [comparisons, positive, negative, tied, sum, nonzero groups, upper, lower, equal, minimum and maximum leave-one-group-out sum]. Compare near minus far; tails include ties over all 8,192 group-sign assignments. These are finite arithmetic checks, not probabilities of real events. The repeated groups were constructed, not sampled.

For U the A/B Cartesian sums stay at +312/+52, and the paired-prefix sums at +26/+26. But among the same 52 upper words P gives 26 wins, no losses and 26 ties in world 0 versus no wins, 26 losses and 26 ties in world 1. Individual distance digests differ. The two independent calculators agreed byte for byte on positions and results. This is a general non-identifiability result for summaries of this form; the examples do not match or bound the observed manuscript counts or digests. No physical copying, reading direction or meaning follows. For an empirical comparison one would need at least population/admission counts and the four paired similarity outcomes per sheet and quire, or a recomputation from authorized paired observations.
