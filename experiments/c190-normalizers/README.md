# C190-R | Two scoring rules fit the same public examples but make incompatible predictions

**The two millet examples cannot identify the scoring rule.** Two explicit functions reproduce every displayed gap component as well as both subtotals and totals after rounding. Increasing a particular source count from two to three would force the two families into disjoint ranges. That is a proposed diagnostic input, **not an observed third example**.

We used the numbers previously checked in [C163](../c163-dominance/) from [Jorge Stolfi, post 854](https://www.voynich.ninja/thread-4746-post-91270.html). Cases A and B use the same five source counts. Scores here are in **thousandths of a point**. No new texts, code from the author, or manuscript images were read. Both models were chosen *after* inspecting these examples. This is a counterexample to identifiability, not a claim to have recovered the author's formula.

## Inputs and rules

Distance is the printed signed integer δ, obtained here by truncating e − r h toward zero. Use h = (4, 2, 6, 2, 7). The outside marker penalties are held fixed.

| | r | Observed gap lengths e | δ | Gap scores | Subtotal + markers = total |
|---|---:|---|---|---|---|
| A | 5.400 | 18, 12, 34, 10, 41 | −3, 1, 1, 0, 3 | 52, 34, 12, 0, 46 | 143 + 300 = 443 |
| B | 5.449 | 17, 12, 34, 14, 53 | −4, 1, 1, 3, 14 | 97, 34, 12, 258, 761 | 1162 + 350 = 1512 |

Both rules give P = 1000 δ² / D, with a positive denominator at the observations and diagnostic. First, internal and final gaps have weights w = 4, 1 and 2, respectively.

* **T:** D = w(a e + b) + c δ. Use a = 2.38, b = 0.85, c = 0.25. The sign as well as the size of δ can matter.
* **U:** D = α e + β, with separate coefficients for the first, internal and final gaps. To specify the three lines, set D = 1000 δ² / P at these two observations per class, then interpolate **D**, not P. First: P = 52 at e = 18 and 97.3 at 17. Internal: P = 33.6 at 12 and 258 at 14. Final: P = 46 at 41 and 761.3 at 53. The rule then depends on e and class but the denominator does not depend on δ.

Both fixed rules match all ten components, two subtotals and two totals **strictly inside** their ±0.5 intervals. These are not 14 independent observations. The unrounded subtotals are 143.173 and 1162.282 for T, 143.214 and 1161.814 for U. Rounding the individual scores before adding them instead gives 144 for A. The printed discrepancy can therefore arise without any change to a component or to the printed subtotal.

## A test that would separate the two

Keep the rate and internal gap length e = 12 fixed. Move one ordinary source slot here from another gap that can spare it, making h = 3. In both A and B, δ changes from +1 to −4. Request **only this component**, not the new total. This does not require a new text to be accepted as authentic.

| Model family | Enclosing range before rounding | Enclosing integer range, ties allowed | Fixed example |
|---|---:|---:|---:|
| T, all real coefficients fitting the components | 558.7687–564.9337 | 559–565 | 563.182 |
| U, all real coefficients fitting the components | 536–540.5 | 536–541 | 537.6 |
| Any fixed positive D(e, class) | 536–552 | 536–552 | — |

For the last row the old interval [33.5, 34.5] is multiplied by 16, since only the squared error changes. Within T, c must lie between approximately 0.212451 and 0.266906. Thus **setting c to zero fails within T**, but U shows that signed dependence is not generally needed. A new value outside both ranges would challenge both rule families under the stipulated conditions. A new value in just one range would not prove that model or identify a language.

## Verification

For a nonzero residual and displayed component p, each rule must satisfy

    2000 δ² / (2p+1) ≤ D ≤ 2000 δ² / (2p−1).

These are pairs of linear inequalities. Spanning normals bound the parameter set in every direction. Intersect all independent triples of bounding planes for T and all independent pairs for each U class. Keep only feasible points and remove duplicates. The common T set has eight vertices. Each U class has four. Extrema of an affine function occur at vertices. For the zero residual check positivity separately; for the diagnostic first bound D and then invert. The displayed ranges use **components only** and allow both ties: demanding the subtotals as well can only shrink them. The explicit witnesses do satisfy those extra requirements.

An independent implementation agreed on every input and result byte. The first primary run stopped at serialization because some fractions have numerators beyond the exact integer range of a JavaScript Number. Only the serializer was changed, to emit exact decimal BigInt digits, and the input and toy record were rechecked before repeating. Use arbitrary-precision JSON integers if reading the ledger. The program compares exact text.

Offline in this directory, Node.js 20+, no dependencies, network or writes:

    node check.cjs --toys
    node check.cjs --full

Both code paths were checked in a V8 harness with the ledger supplied in memory. Registration 2dbb1a7268d9c34bf83e62643327c5f2dae10e1bdc1b7b8779f81cf74d27a194. Result 7c6f6ceab76584e0cf8103831a5ad9556f44bbc33d9055ff3ae9378816ef2186.

The two JSON lines record [h, rates × 1000, inputs A/B, weights] and [T vertex count, T ranges for a/b/c/zero-gap D/test D/test P, zero c feasible, U vertex counts, U zero-gap D range, U test P range, unrestricted fixed D test P range, integer ranges, witnesses]. Each input row is [e, δ, components, subtotal, marker penalty, total]. Each witness contains both sets of components, subtotals, totals, inclusive and strict match counts, and test P. Exact fractions are [numerator, positive denominator].
