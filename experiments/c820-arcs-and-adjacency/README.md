# C820–C822: intervals and positive adjacency constraints in a numeric ring

These checks are conditional on distinct values on a completely filled 30-slot ring, interpreted as cyclic consecutive numbers in the stated model. They are finite consequences of different evidence rules, not actual constraints measured on a manuscript drawing. The model uses abstract slot identifiers and natural cyclic numbers, not candidate glyph values.

## C820: an independently known interval aligns the origin but normally leaves direction open

Fix a proper contiguous physical arc of length ell on the hypothesized ring. In addition, independently establish the exact set of cyclically consecutive numeric values belonging to that arc, without specifying their order. Under C813's full order-preserving ring model there are two assignments, one for each direction. If the arc's start in fixed physical orientation is p and the first value of its given numeric interval in ascending convention is b, the two offsets in value = a+s*i modulo 30 are b-p and b+p+ell-1. The complementary physical arc and complementary value set are already implied by bijection, and cannot distinguish these two assignments.

They agree just when 2(i-p) = ell-1 modulo 30. If ell is odd, they share the same values at only the physical arc's midpoint and its antipodal location. If ell is even, their values differ everywhere. An independently known value at any other slot can distinguish the directions if consistent, or reject both if inconsistent.

If the physical arc is known but no numeric interval is established, all 60 assignments of the stipulated numeric-neighbor model remain. If instead it is independently known that the numeric interval doesn't cross 30/1, there are 2(31-ell) possibilities, 32 for a length-15 arc. If both physical complementary arcs have numerically nonwrapping intervals, with starts unknown, there are four candidates: the wrap edge is at either physical boundary and either orientation is possible. The older 15-label count is not evidence of an actual contiguous physical arc, its numerical membership, or an independent endpoint value. Never infer any of these premises from 15 alone.

## C821: some unobserved adjacency edges are already implied, others greatly widen the model

Retain all 30 separate slots and a bijection onto the 30 values. Change the evidence gate: a subset of physical adjacency edges is certified to connect consecutive numeric values, but the other edges are not observed and do not assert nonadjacency. With some edges unobserved, the known graph in this ring example has k components that are paths or isolated vertices. The r components of at least two vertices each must occupy a contiguous numeric block. A path cannot turn back without repeating a value. A singleton takes one slot; complete coverage and injectivity imply that these blocks tile the number ring.

Start a fixed distinguished physical component at one of 30 numeric block starts, permute the remaining k-1 distinct components around that cycle, and let each nonsingleton path choose its orientation. There are therefore 30*(k-1)!*2^r assignments in this case. The all-edges-known cycle is separate and gives 60. Examples:

| Certified physical-ring edges | Compatible assignments |
|---|---:|
| All | 60 |
| One edge unobserved | 60 |
| Two separated edges unobserved | 120 |
| Two adjacent edges unobserved | 60 |

With one edge unobserved, one path still spans all 30 numeric slots, so its endpoints are numerically adjacent although the last physical edge was not measured. With separated missing edges there are two nonsingleton components, and some models no longer respect the entire physical ring. Having candidate assignments is not evidence that the link rules describe the manuscript. Missing a numeric label, unlike leaving a link unobserved, changes the bijection premise.

## C822: independently certified branches and short cycles would rule this neighbor model out

If independently verified positive links form a simple undirected graph, injectivity forces every vertex to have degree at most two: two values are adjacent to a given value on the required number ring. A proper shorter closed cycle is also impossible, because assigning at least three distinct consecutive numeric values around a closed path cannot close a proper cycle in the target ring. Conversely, when neither obstruction occurs the graph has only path components (including isolated vertices), or is the whole 30-cycle; in either case a compatible assignment exists under this abstract model. The replay verifies the finite condition on all 1,096 simple graphs with three to five vertices.

Earlier descriptions distinguish figures, nearby labels, central stars, and later month names. They do not supply independently verified edges of this numerical kind. Shared picture centres, graphic adjacency and circular layout are therefore not observations of a numeric branch or of a forbidden cycle. No manuscript vertex, edge or numeric value is newly admitted by this test.

## Replay

```bash
sha256sum -c SHA256SUMS
node replay.cjs ../c811-rotation-and-numeric-anchors/expected.jsonl | diff - expected.jsonl
```

The earlier anonymous numeric condition is pinned. The wrapper checks the 60 cyclic assignments over 26,100 arc conditions, graph constraints on artificial small graphs, and the stated formulas for the model. It was exercised with in-memory file, hash and standard-output adapters. No external files, source images, manuscript letters or numerical transcriptions are read. Independently verified manuscript readings: zero.
