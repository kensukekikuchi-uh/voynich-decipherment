# C150-H | Can the spacing objective recover even the nine gap counts?

**No, if the counts are inferred by minimizing distance alone.** At the same eight chosen markers, moving a single Han slot from one intervening gap to another can lower all three errors strictly. At least nine of the 72 such moves lower squared error. This result holds even without knowing the order of the errors. It is not an invitation to change a source text.

## The direction of the test

[C149-C](../c149-layouts/) fixed the Han gap sizes and changed the layout of the candidate marks. Here the selected target spans are fixed; we ask the inverse question. [C144-J](../c144-connect/) related two posted tables with one selection attaining all three [C126-B](../c126-selection/) cost minima: squared error 106, absolute error 20 and maximum error 7. A successful **forward** comparison is not enough to recover the **input** from the output. The alternatives below are simply integer allocations of the same number of positions. They need not be witnessed readings or even parts of any natural text.

## Argument using only totals

Write r_i = gap letters − 5 × Han count. The selected marks occupy 40−q letters where q is the number of four-letter marks among the eight. The candidate pool contains four such marks. The nine signed errors therefore sum to 361−(40−q)−5×64 = 1+q. Absolute error 20 forces that sum even. Enumerating the three costs and the sum leaves five possible multisets at q=1 and four at q=3. This is a **superset**, not a reconstruction of the actual errors.

The original counts are all at least three. Thus changing each by at most two preserves positivity. For each admissible multiset, test every ordered zero-sum change d and recompute costs on r−5d. Permuting r merely permutes the change vectors. For a one-slot transfer from i to j, squared error changes by 50−10(r_j−r_i); moving from the minimum to the maximum is optimal within this family. Counts distinguish positions, not original letters, utterances or selections.

|Allowed redistribution|Alternatives|Lower squared error|All three strictly lower|Smallest attainable squared error|
|---|---:|---:|---:|---:|
|One transfer|72|9–14|1–3|16–46|
|At most one per gap|3,138|112–160|23–43|6–26|
|At most two per gap|180,324|335–385|50–122|6–16|

Ranges run across all nine multisets; different extrema need not coexist. The one-transfer move need not be between adjacent gaps. No claim is made about alternate source passages, selecting between publications, semantic interpretation or an independent manuscript.

## Reproduction

Run `python -I -B inverse.py --toys`, `--aggregates` or `--exact`. Only existing aggregate records are used. No external files or downloads. The two earlier records from each of C126-B and C144-J are followed by [family sizes, five q rows, overall row]. Each row gives a multiset count then three arrays of [min,max] pairs: strict improvements in S/L/M separately, joint strict improvements, strict S without worsening L/M, and minimum S/L/M separately. For an empty case the arrays are empty. The primary code checked 75 small samples with three change families each, reversed the residuals and compared direct enumeration. The two implementations produced the same complete record.
