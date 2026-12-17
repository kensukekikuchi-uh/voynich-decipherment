# C169-K | Holding the pairs fixed: which two-way split removes the signal?

The **choice of split** matters. Keeping the two spelling forms in their original slots, or shuffling only between lines of the same parity, removes the correlation in [C168](../c168-allographs/). Splitting the same interiors by an irrelevant bit of the base ID does not. This time **the pairs being scored do not change across shuffles**. It is a diagnostic on the same three synthetic runs, not a new sample or a test of the manuscript.

## Results

Each cell is a Spearman correlation across two sets of pages. The spelling form follows line parity with probability 7/8. Row ends never move. K selects pairs by the original O reference once and retains them throughout each run; F uses all 44,850 unordered pairs of distinct types.

|Run|Pairs|O: page|P: page × line parity|A: page × spelling bit|N: page × base ID parity|
|---|---:|---:|---:|---:|---:|
|1, K|42,861|0.436148|−0.004652|−0.002640|0.434625|
|2, K|43,160|0.442632|−0.006882|−0.003705|0.440920|
|3, K|43,168|0.434359|−0.004441|−0.005123|0.435697|
|1, F|44,850|0.432645|−0.004086|−0.001247|0.432315|
|2, F|44,850|0.439780|−0.006367|−0.002981|0.439368|
|3, F|44,850|0.431548|−0.002563|−0.003694|0.433378|

For example, on run 1 only 24,311 and 23,886 of the K pairs would meet the old minimum shuffled count for P and A respectively. All 42,861 are included even when the expected count is zero. The number of free positions per subgroup differs between treatments; N is a second two-way split, not a matching of every group size.

## Where the O correlation comes from

Classify a pair by whether the two IDs have the **same spelling bit**. Let X and Y be the two vectors of doubled centered ranks, and D their product of Euclidean norms. The component from group means is

    C / D = sum over groups g of [sum(X_g) * sum(Y_g) / size(g)] / D.

The other component is (X·Y−C)/D. It does not recompute ranks or change the denominator. For the K rows of O these components are 0.439138 / −0.002990, 0.442421 / 0.000211 and 0.437076 / −0.002717. Thus the apparent replication here is almost entirely a contrast between two coarse pair classes. No word-pair-specific rule or meaningful vocabulary was used.

As set before opening the C168 scores, require O and N at least 0.139 at 7/8, P and A at 7/8 and O and N at 4/8 all below 0.053 in absolute value, and the 7/8 O between-group term at least 0.139 with the other term below 0.053 in absolute value. Both K and F satisfy all comparisons in all runs. The benchmarks are drawn from [Zhang and Sheng §5.1](https://arxiv.org/html/2610.34499v2). This check of one statistic says nothing about their multi-statistic procedure or which mechanism operates in a real text.

## Audit

Reproduce C168 input and results before generating the new A and N references. Use the same source-index shuffles, one page at a time, bit zero then bit one, with distinct SHAKE-256 streams for each run, match rate, reference and shuffle. Select K using C168 O expectations of at least one in each half. Fit the sum of two node effects separately in each half, separately for each edge set and reference. Use the C168 integer error bounds through the ranks, then interval bounds for each group sum, sum of products and product of norms. A separate calculation used zero total centered ranks to recover one group's sum from the other's. All 48 rows have certified signed millionths for all three terms; both input and result records match byte for byte. No ties forced by numeric tolerances. Plan digest: d1a59d18143f02fbdac1fa2a2274e02da93df73b55cf43bf2a257ba82ba4dd4d.

`expected.jsonl` contains two compact ASCII JSON records, each with a final LF. First: [run, p, A permutations hash, N permutations hash] for each of six panels. Second: [rows, K flag, F flag]; each row is [run, p, reference (0 O, 1 P, 2 A, 3 N), set (0 K, 1 F), C168-format full count hash, retained ID-pair list hash, pair count, same-bit count, within-bit minimum degree, number still meeting the expectation cutoff, correlation, between, remainder]. Hashes commit to counts or index sets, not readable pairs.

Run with Python 3.10+ and NumPy in this directory, retaining the adjacent `../c168-allographs/` directory. Read-only and offline. Only `--exact` recalculates both experiments.

```sh
python -I -B paired.py --toys
python -I -B paired.py --aggregates
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -I -B paired.py --exact
```
