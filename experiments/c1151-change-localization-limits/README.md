# C1151–C1156: detecting a change and recovering its exact location need different observations

C1145–C1150 (`experiments/c1145-held-excursion-test/{README.md,expected.jsonl}`, SHA-256 `515b8f0bec1978d5c831e73a64d72f15d5fce4283fcace9bd2f6b5e762faf83a`, `f4144ad6ed887e667f1b5eb87471817834a18319eaf0e968775f3c6286de4c04`) addressed detecting a departure from baseline on an independently registered grid. Here suppose one nonempty contiguous block of changed states exists, and ask to recover its two endpoints exactly. Use N eligible ordered interior sites and a minimum length L between 1 and N. The observed state is binary, the prescribed baseline is 0, each site can be observed once, and selection is fixed before opening the held states. This is a prospective mathematical model only.

## C1151–C1152: variable length at least L

All permitted blocks contain the common core from site N−L+1 through L if that interval is nonempty. The core cannot distinguish their ends. Outside it, every site is essential: for t≤N−L, the runs [t,t+L] and [t+1,t+L] differ only at t; for t≥L+1, the runs [t−L,t] and [t−L,t−1] differ only at t. Thus the exact necessary and sufficient observation set with no errors includes **all sites outside the common core**. Its minimum size is min(N,2(N−L)). Other sites never change state across the permitted runs. If L=N there is only one possible run under the known-presence stipulation.

When L<N at least two legal positions or lengths differ at only one site. So uniform exact localization is impossible in this model even with full observations if one unknown sampled state may be wrong or if one arbitrary sampled site is later known missing. This does not contradict C1145's feasibility of detecting some change under those fault budgets: the target question is different.

## C1153: exact known length L under no errors

Adjacent length-L runs starting at i and i+1 differ at the two sites {i,i+L}, so every such pair of sites must be hit. Observing a cover of these pairs also distinguishes any two **overlapping** runs: their symmetric difference contains one of those full pairs. Two disjoint runs can have the same observed pattern only if both have no observed site, since a positive observation cannot be shared between them. Equivalently, exact localization requires and suffices to hit every adjacent difference pair and to have at most one empty observed length-L window. If two overlapping windows were both empty they would already violate the adjacent-difference cover. If a static trajectory is also admissible, no length-L window may be empty, since all-zero observations would otherwise confuse that run with static.

## C1154–C1156: a known erasure differs from an unknown wrong state

If exact length and existence are both stipulated and multiple placements are possible, neighboring runs have full distance two. Hence one arbitrary wrong state cannot be uniformly corrected and two known erasures cannot be uniformly tolerated. To tolerate **one** known erasure every adjacent difference pair must have **both** sites observed. That is also sufficient: overlapping runs then differ at two observed sites, and if two disjoint length-L runs are possible, L≤N/2 and those endpoint-pair requirements already force observation of every site, giving distance at least two. This condition in the erasure case does not compare runs against the additional static alternative.

These results do not determine any actual ordering, state, glyph, event or word. An event may be detectable without an exact location, and a disagreement between recorded interpretations is not itself an independently verified response.

`node replay.cjs | diff - expected.jsonl`

The replay exhausts small synthetic run placements and observation masks. No data, images, calibrated time series or source-dependent replay are opened.
