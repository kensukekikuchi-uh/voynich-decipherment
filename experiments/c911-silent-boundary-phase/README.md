# C911–C917: one silent nonterminal and the difference between source-symbol cuts and output phase

Scope is the same anonymous f68r group-label contrast from C896–C905: two distinct recorded forms P+x and P+y, with four different glyphs in P, x repeated from ordinal j, and y not in P. No physical word start, true repeat rank, external spelling, or referent is known. These tests concern one shared memoryless letter-to-string map, not an actual reading.

## C911: exactly one silent codeword, while different input types still have different codewords

The two fixed forms contain the same four prefix types. Cancel their output-character multiset even when the model can independently reverse or rotate each source word. The two terminal codewords must have equal multisets. Since they are distinct, neither can be silent and each has length at least two. Thus an optional/required silent codeword in this model must belong to one of the other three prefix types. We impose **exactly one** silent type here; it is not a model giving two types the same empty codeword. The shared output has length at least six, from two copies of a codeword of length at least two and two other nonempty prefix codewords.

With the original linear ends fixed and the two source directions chosen independently, the earliest outputs by j=1/2/3/4 have lengths impossible/8/6/6. For the impossible j=1 case, in mixed directions the equal-length codewords x and y occupy the same compared endpoint, forcing them equal; in the same direction the entire common prefix/suffix cancels. These minima are for artificial maps across all allowed output alphabets, not a guess about a known target word. The illustrative Latinized target exclusions in C903 still hold: the repeated nonempty codeword contains at least two different output characters, which would both repeat in the output.

## C912: exactly one silent type and a codeword length cap of two

For each j enumerate positive/zero length choices summing to the common output length. An output length-vector counts once if any compatible codebook and phase under the chosen rule are feasible. Every rank has only lengths six, seven or eight to consider under the cap.

| Rule | j=1 at lengths 6,7,8 | j=2 | j=3 | j=4 |
| --- | --- | --- | --- | --- |
| Fixed ends, independent source orientations | 0,0,0 | 0,0,0 | 1,0,0 | 3,0,0 |
| Independent direction and circular cuts at source-symbol boundaries | 3,3,0 | 1,5,0 | 1,5,0 | 3,3,0 |
| Independent direction and arbitrary relative output phase | 3,3,0 | 1,5,0 | 1,5,0 | 3,3,0 |

The source-direction choice reverses the input sequence, not the inside of each codeword. Knowing these tiny enumerations does not supply a code or fix a physical orientation. In particular neither silently dropping an arbitrary source **occurrence** nor silently aliasing both disputed types is what this table tests.

## C913: a minimum feasible output length is not a monotone permission

Return to the C899 contract with distinct positive codewords, fixed ends and independent source direction. When the prefix repeat is at the third position, one length vector is feasible at output length eight, none at length nine, and three at length ten. Thus the minimum eight is not a guarantee that every longer exact spelling could work. These are full length-vector checks, not unique decoded strings or the number of codebooks.

## C914: arbitrary output phase can diverge from source-symbol cuts

Keep all codewords positive and distinct again. For any one alignment along a cyclic output of length m, each of the two forms has five distinct source-symbol boundaries in the aligned circle. If m≤9 there must be a common boundary (five plus five exceeds m), so any particular matching codebook can be made to work with a source-symbol cut in both forms. This counting argument is for positive codewords; a silent symbol can collapse a boundary.

For length ten and eleven we enumerate every positive code-length tuple, j, direction choice, and relative output phase. Equality constraints give a canonical code via union of the output positions; it uses distinct names for different still-unconstrained components. Any actual code satisfying the same alignment is a coarsening of this canonical assignment. If the canonical code has a collision, further coarsening cannot fix it; if it already has a common source-cut fit (testing both directions), coarsening cannot destroy the equality of that fit. Thus a phase-only counterexample can be found or excluded in each enumerated alignment by testing its canonical assignment.

No codebook needing an interior cut exists at length ten for the exact symbolic forms in this model. At length eleven, the canonical test finds an artificial example with repeat rank 1, codeword lengths (3,1,3,1,3) and an interior offset of two, which has no source-boundary match under either choice of direction. So eleven is the first length at which the two cut rules differ in **admissible codebooks** for this shape. Needing a mid-code cut for that *specific codebook* does not say the same length vector admits no other codebook with a source-symbol cut. The recorded alignment counts are counts of finite test cases, not frequencies, probabilities or a count of all dictionaries.

## C915–C917: reversing a source order is not mirroring the entire output

Use fixed ends again. Let U be the concatenated codewords of P in its recorded order, V those of the same source prefix in reverse *source* order, and a,b the codewords of x,y. They are distinct and must be equally long in any equality. If the source orientations agree, a relative reversal of the whole output cannot help: in the forward case equality of U·a and reverse(U·b) identifies b with the reversal of the first |a| characters of U, then identifies a with the same string at the other endpoint. The backward case is the corresponding argument with common suffix V. These endpoint comparisons are valid because the repeated source x appears within P and so the common fragment has length at least |a|.

If the source orientations differ and there is also a relative output reversal, one direction comparison has U·a = reverse(V)·reverse(b). The initial fragments have the same length, so U = reverse(V). This aligns the reverse of each of the four codewords with the original codeword at the corresponding slot, forcing all four to be palindromes, including a. The remaining equality a = reverse(b) then forces a=b, impossible. The other direction comparison gives the same contradiction. A simultaneous mirror of both output strings changes no equality. Therefore adding a relative whole-output mirror to the independent source-orientation rule creates no new exact equality with distinct codewords at fixed ends. It does not remove the agreements already possible without that mirror.

There is a related necessary condition even when only source orientation can vary: if all four codewords of P are palindromes, then V=reverse(U) and opposite source order equality would again force b=reverse(a)=a by the endpoint argument, whether or not y's codeword is palindromic. Therefore some prefix codeword must be nonpalindromic for the original mixed-orientation mechanism. The repeated glyph's own codeword need not be the nonpalindrome: there is an artificial length-ten example with repeat index two and a palindromic repeated codeword. These are properties of modeling transformations, not evidence of reversed actual glyphs or a manuscript direction.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c896-terminal-codeword-contracts/expected.jsonl > observed.jsonl
cmp observed.jsonl expected.jsonl
```

The previous file supplies anonymous scope only. The solver does not read original star labels, a target name, a manuscript, or an earlier executable.
