# C1045–C1050: maximum matching and retention of editorial starts need different partition comparisons

Static sources: C115-E fixed commit `131461fe82c3c619a0ff017d89bd562e9f241cbd`, its existing README scope and its anonymous readout (relay UTF-8 SHA-256 `4220e9003caabfb680b84aa1b8790c781375902669da691b5a8448dea26a3a63`), and C790 in `experiments/c787-contrast-and-lookup-limits/{README.md,expected.jsonl}` at `fa6c083cfbf618ccd5d439697af13bd7ca536bd0f507a7ab7766b42ddb6710c2` and `2c9ae592c416cc6f918d401c045a1ce5413e820161dc098b59d621265c1c8e2a`. The previously read C115 README confirms that *within each edition* U and V use the same 23 faces and the same P0 rows in the same order. Both partition all these rows into 330 nonempty within-face intervals of 1–7 consecutive rows, with 359 named comparison indexes used at most once. This audit does not run the old solver or read manuscript data.

## C1045–C1046: how much does the higher retention require changing a fixed-edition partition?

Compare **any** partition attaining V's maximal number of matches with **one that also attains U's maximal shared-start retention among maximum-match partitions**. Both compare to the same pre-existing set of 276 editorial starts, not 276 independent manuscript observations. Maximum V retention is 126, 113 and 129. Maximum U retention is 168, 128 and 139. Their increases are at least 42, 15 and 10 in ZL, IT and RF, respectively. Calling a start “not retained” means it no longer starts a segment; the row is still covered.

For an edition take the two full interval-start sets S and T, each of size 330, and the fixed reference set A of size 276. The improvement in |T∩A| over |S∩A| by at least d requires at least d starts in T that were not in S. Since both sets have the same size, at least d starts in S are also absent from T. The removed starts need not themselves lie in A.

In every face include the end sentinel and cut the ordered row sequence at the starts shared by S and T. In a block between consecutive shared boundaries, if either partition has private internal starts, no interval wholly in that block has the same endpoints in both: an identical interval would need both endpoints shared. With x old and y new internal starts, all x+1 old and y+1 new intervals there are nonshared. Add across affected blocks. As there is at least one affected block, at least d+1 old and d+1 new intervals lack a counterpart with the same endpoints. A synthetic face with alternating old and new internal cuts attains the d+1 bound even at interval lengths 1–2. This does not count affected physical regions, determine actual interval identities, or prove the lower bound is attained on the archived data.

| Edition | Min. starts added and also removed | Min. differing start bits | Min. nonshared intervals on each side | Min. assigned interval–reference pairs lost / gained |
| --- | ---: | ---: | ---: | ---: |
| ZL | 42 | 84 | 43 | 43 / 43 |
| IT | 15 | 30 | 16 | 15 / 16 |
| RF | 10 | 20 | 11 | 11 / 11 |

For the last column, deduct at most one old nonshared interval in V/IT because V/IT matches 329 of 330; all other compared solutions assign 330. A previously used index may be reused at a different interval; the counted entity is the ordered pair with the same interval endpoints, not a reference word or a manuscript reading.

## C1047: the matching optimum alone need not move boundaries

When a segment contains the archive's unknown character, U makes all reference items eligible for that segment. Other eligibility is unchanged. Thus every V-feasible assignment remains U-feasible on the same fixed partition. In ZL and RF the V and U matching optima are both 330, so **every V-maximal partition can already attain the U match count without any boundary change**. The lower bounds above arise from making the additional retention objective maximal, not from attending to unknown characters alone. In IT the archived match optimum rises from 329 to 330, but that does not tell whether taking a different set of assignments on the same V partition would achieve the extra match.

## C1048–C1049: what would settle the fixed-IT question without searching more partitions?

Fix one IT partition attaining V's maximum 329. Let r of its intervals contain an unknown and become universal in U. On the other 330−r intervals let m be the maximum number that can be matched using the unchanged eligibility. Then U's maximum on this **same fixed partition** is exactly m+r: the other intervals cannot contribute more than m, and after assigning those m, the universal intervals can use distinct remaining reference indexes because 359≥330. Thus the partition reaches 330 precisely when all nonuniversal intervals can be matched. Their deficiency is zero or one, since restricting an old size-329 V matching to them already leaves at most one unmatched. The archive does not report which case holds. Simply having a universal interval is insufficient if, for example, two nonuniversal intervals share just one eligible reference.

Equivalently start from the single interval unmatched by an old size-329 matching on that partition. Follow ordinary V alternating paths (unmatched allowed edge from an interval to a reference, its matched edge back to an interval). If a now-universal interval is reachable, its U edges can end that path at an unused reference and increase the matching by one. If U could increase the matching, it must have an augmenting path, whose first edge unavailable under V leaves a reachable now-universal interval. There was no old augmenting path, since the old matching was maximal in size. This is an anonymous eligibility question, not a test of physically visible boundary locations or reference meaning.

## C1050: scope

Comparing arbitrary U maximum-match partitions that do not maximize retention would not give the start-change lower bound. The result also does not compare partitions across editions or treat the anonymous synthetic checks as additional historical data. No hand, word, text, physical boundary or matching index is newly verified.

`node replay.cjs | diff - expected.jsonl`

The replay uses fixed anonymous capacities and small artificial interval and graph checks. It reads no original input or source-dependent solver.
