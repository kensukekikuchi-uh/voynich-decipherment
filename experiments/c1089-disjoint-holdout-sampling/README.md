# C1089–C1093: selecting a maximum-size disjoint test does not automatically sample held targets fairly

| Fixed aggregate archive | README.md SHA-256 | expected.jsonl SHA-256 |
| --- | --- | --- |
| `experiments/c479-provenance-group-repair/` | `9fc6361697b7bdd98c0e3736e8ecf97ab750e9457d710682ef3e7c8d5e22cf71` | `cb988562cb8d26dc91982757eb15e994ed92117e51603c579cef037fabe56bfd` |
| `experiments/c1076-unique-false-dictionary-matches/` | `1e4c89272df87610e2d225df43823ecc204886c12cdc36ef79825b08aed912f9` | `f6b1166606a85d4ee78077c0340481f23f71e1f8901c2f2652c79cab5e868da2` |

C482 established that the controlled known-Latin design has 45 consecutive held targets, each with a block of four immediately earlier heading positions and one held position. A fully position-disjoint subset contains at most nine blocks. The previous archive did not score any such subset. C1076–C1082 found from anonymous margins that the original clean, exact D2 lookup has one to three false singletons and four wrong-only cases, but did not locate them. This audit derives sampling consequences without obtaining their indices. The underlying experiment is one edition and one artificial transform, not an unknown writing system.

## C1089: a clean-looking maximum subset need not contradict the known errors

Number the 45 held targets abstractly from 0 to 44. Each residue class modulo five gives nine targets, with disjoint five-position blocks inside that phase. The five phases partition the held targets. One to three false singletons can occupy one to three phases, so **two to four of the five phases have no false singleton**. The four wrong-only queries can occupy one through four phases, so one through four phases can have no wrong-only query; an error-free phase under that broader definition is also false-singleton-free. These counts do not identify any phase or describe the success count within it. At least two phases have a true-in-dictionary case, and some phase has at least two, because there are ten exposed truths and only nine queries per phase. The exposure and error masks need not align: these margins do not guarantee a phase with both a true exposure and no false singleton.

If one of these five predetermined phases were chosen uniformly and only its nine cases were scored, its chance of showing no false singleton lies between 2/5 and 4/5 in this particular fixed control. This is a statement about random sampling of a fixed, partially summarized table. It is not an estimated probability of a wrong reading for the original manuscript or a new accuracy measurement of any sampled phase.

## C1090–C1091: uniform among all maximal subsets can greatly favor some positions

A maximal-cardinality subset is an increasing list of nine start indices x_i with successive gaps at least five. Put y_i=x_i−4i, with i starting at zero. Then the y_i form a strictly increasing nine-element subset of integers 0 to 12. The correspondence is reversible and gives `choose(13,9)=715` maximal layouts.

If one draws uniformly from all 715 layouts, the first or last target appears in 495 layouts, while the fifth from either end appears in only one. In particular the worst location has inclusion chance only **1/715**, despite selecting nine among 45. The position names here are just indices in this artificial grid; none is identified as a false candidate in the archived trial table.

Exhaustively overlaying possible sets of m false singleton target positions gives:

| m false singletons | Min. layouts hitting at least one | Max. layouts hitting at least one |
| ---: | ---: | ---: |
| 1 | 1 | 495 |
| 2 | 2 | 660 |
| 3 | 6 | 705 |

The denominator in every row is 715. A layout hits if it contains any of the specified false singleton positions; counts are unions, not sums over the false positions. These are bounds on a finite hypothetical randomization with unknown fixed positions, not recovered scores. No random subset was drawn.

## C1092–C1093: balance position inclusion if this is used as a sampling design

Every distribution over nine distinct targets has average target inclusion 9/45. Its least-covered target therefore has inclusion no greater than 1/5. Choosing uniformly from the five fixed phases attains exactly 1/5 for every target, which is maximin when a single unknown false target is allowed. It also guarantees at least that much chance of including some false target when more exist. It does not give a best practice for arbitrary other target or loss models, or make the different phases independent. Within a phase the heading positions do not overlap, but dictionaries, edition and transform are still shared. Choosing a partition after inspecting true or false answers would no longer be the declared sampling policy.

`node replay.cjs | diff - expected.jsonl`

The replay enumerates only artificial index grids, layouts and all size-one through size-three sets of hypothetical bad indices, using the anonymous counts from the audited control. It has no original text, correct headings, false candidate strings, or manuscript readings.
