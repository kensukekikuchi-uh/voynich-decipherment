# C1846–C1851: the number of short binary anchors needed depends on the pooled frequency profile

Use C1798–C1803 manifest dc4efd93c1130c98b1972952b78b43b47b3033009e2e611093e23c9bb16b1173 and C1840–C1845's anonymous anchor-margin setup. Fix one pooled-compatible printed slot case and the same two fourteen-type alphabets. A new exact anchor is a separately justified pair of known corresponding word bags written under the same unknown pooled key. The following counts are theoretical capacity if one can design anchor incidence arbitrarily. They do not supply a corresponding word pair or assume an anchor inventory available in the manuscript.

C1846. For a five-character anchor allowing repeated types, each pooled frequency class splits by the count of each type inside that anchor (0 through 5), not just membership. If source and target match on all these subcell sizes, the number of remaining exact keys is the product of factorials of the subcell sizes. Assigning five characters by their multiplicity shape to distinct types in the anonymous frequency classes yields the following sharp minima over compatible histograms and exact anchors with that shape:

| Shape of the five-character anchor | Minimum remaining pooled keys |
| --- | ---: |
| 5 | 960 |
| 4+1 or 3+2 | 192 |
| 3+1+1 or 2+2+1 | 96 |
| 2+1+1+1 or 1+1+1+1+1 | 48 |

A word that is infeasible in the first place may reject all keys; these are lower bounds for an exact compatible anchor, not estimates of an actual chance match. The replay checks all seven shapes over the anonymous completions.

C1847. When each additional five-character anchor has five **distinct** types, its information per type is one bit of membership. Some compatible profiles allow unique determination using three such anchors, and two always leave ambiguity, as C1840 showed. Three are not sufficient for **every** anonymous profile even if suitable anchor memberships can be freely designed. One compatible profile has frequency-class sizes six and eight (base c=2, with the other seven base counts all three). On eight types, distinct three-bit patterns must use all eight patterns (sum of their bit weights twelve). The six cheapest distinct three-bit signatures have total weight seven. Thus any simultaneous unique refinement of these classes needs at least nineteen anchor memberships, while three five-type anchors provide only fifteen. This is a capacity obstruction, not a study of actual word availability.

C1848. Four such anchors always suffice **as an abstract design** for any compatible pooled frequency profile. The base class of seven types at frequency c leaves exactly six at c after filling the slot. Give those six the distinct signatures 0000, 0001, 0010, 0100, 1000, 1111, with two memberships per anchor bit. Give the other eight the signatures 0000, 0001, 0010, 0100, 1000, 1110, 1101, 0011, with three per bit. Within each set the signatures are distinct. The second set may itself contain several different frequency classes and the repeated codes across the two sets never share a frequency class, so signatures are distinct within every pooled frequency class. Each of the four columns has five memberships. Assigning these synthetic matching patterns on both alphabets refines every candidate frequency class to singleton types.

C1849. Therefore the smallest number of such five-distinct-type anchor words needed for a **universal hypothetical design** across the anonymous frequency profiles is exactly four, while three may suffice in a particular profile. This is not a guarantee that any actual collection of four matched words separates the types, or that one can choose needed words from an independently documented vocabulary. The bound also does not apply when treating an unverified slot value or unknown language simultaneously: the register and fixed slot branch precede anchor scoring.

C1850. The single-anchor table counts label-map possibilities, not distinct sensible translations. The multi-anchor construction uses supplied exact correspondences as inputs; obtaining trustworthy correspondences at actual physical labels is a separate unresolved part of the research. A post hoc anchor choice by lexical plausibility is not an independent validation of what it was chosen to fit.

C1851. The new replay calculates the finite anonymous one-anchor lower bounds and checks the capacity example and universal four-bit construction. No original word, glyph, old executable, actual alphabet assignment or reading is used. Run node replay.cjs and compare stdout to expected.jsonl.
