# C1157–C1162: minimum zero-error sample counts for locating a single fixed-length change

C1151–C1156 (`experiments/c1151-change-localization-limits/{README.md,expected.jsonl}`, SHA-256 `e48090f56ccc6f1ef8d44747ea71f7d8704457f65487c25923a3b65141cd1028`, `50063b3aa749e6c7fac37de4a68ae52c4e4e9935c35f67f1077320390362ecc4`) gave a graph condition for exact localization of one known-length changed interval. Here solve the minimum fixed, nonadaptive set of observed sites under zero errors. The length L is known, the grid contains N independently registered interior sites in order, and 1≤L≤N. Nothing in this calculation identifies a real sequence.

## C1157–C1158: form residue chains and attain the vertex-cover budget when possible

Require coverage of each adjacent-interval difference pair {i,i+L}; these pairs form a path for every residue 1 through L. Let B be the sum of floor(chain size/2) across these L paths, the exact cost of a minimum vertex cover. Additionally every length-L window must be seen if static is allowed, or at most one may be left empty if an interval is known to exist.

For L≥3, break the grid into consecutive blocks of L positions, numbered from zero, with a possibly incomplete last block. If some **interior** residue between 2 and L−1 has even chain size, select that residue in all even-numbered blocks and all other residues in odd-numbered blocks. This costs B, since the flipped chain is even. The even blocks have a selected interior site; the odd full blocks have both extreme residues selected, so every gap between observations is at most L and every leading or trailing unobserved segment is shorter than L. With a truncated last even block the previous odd block's final residue is selected; with a truncated last odd block its first residue is selected. Thus no length-L window is empty. If no interior residue has even chain size, the same construction at any interior residue costs B+1 (flip one odd chain) and still hits every window.

## C1159: when spending B would leave empty windows

Let N=qL+R with 0≤R<L. If there is no interior residue of even size, then either q is odd and R is zero or one, or q is even and R=L−1. On an odd-size path the minimum cover is uniquely the odd zero-based block positions. On the sole even-size path, if present, a minimum cover has an initial sequence of odd-block selections followed by even-block selections after at most one switch. To see this, encode the complement's independent sets of size k in a path of 2k vertices by subtracting 0 through k−1 from their increasing positions; it is a choice of k ordered positions out of k+1, and the sole omitted position determines the switch.

- When q is odd and R=0, every even-numbered full block is empty at budget B, exactly (q+1)/2 windows. When R=1, the flexible path is residue 1. Its early even blocks are fully empty, and each later even block lacks all sites after residue 1 and meets the unobserved first site of the next odd block (including the possible one-site tail); this still gives (q+1)/2 empty windows.
- When q is even and R=L−1, residue L is the flexible path. For a minimum cover its early empty even blocks, the missing residue L immediately before a later even block after the switch, and the possible empty window ending in the tail together give q/2 empty windows. Specifically, if s odd-block selections precede the switch and s<q/2, these contribute s, q/2−s−1, and one, respectively; if s=q/2 only the first group contributes. Odd-block observations separate these blank stretches.

Accordingly, with L≥3, locating the run **and allowing a static alternative** costs B when the interior even chain exists and B+1 otherwise. **If a run is already known to exist**, B also suffices when the inevitable number of empty windows in the remaining cases is at most one; otherwise B+1 is necessary and sufficient.

## C1160–C1162: short windows and limits

When L=1 the minima are N if static is allowed, and N−1 if a run exists. When L=2, unobserved points cannot be at distance two (the cover constraint). With static allowed they also cannot be adjacent, so their largest count is ceil(N/3). If a run exists and one empty window is allowed, at most one gap between unobserved points can have length one; all others have length at least three, giving largest count floor((N+4)/3), attained by the pattern starting 1,2,5,8,... . Subtract from N for the respective budgets.

These exact counts depend on zero error and known interval length. They do not restore uniform robustness to wrong observations, do not establish a real order or run in the manuscript, and do not claim any substantive result from an unobserved trial. The replay checks synthetic intervals and sample masks only.

`node replay.cjs | diff - expected.jsonl`
