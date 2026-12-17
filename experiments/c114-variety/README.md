# C114-K | How much spelling variation would be necessary?

Under the [C112](../c112-variants/) length and marker conventions, **a fixed output per two-character gap forces at least 108, 111 and 106 exceptions in ZL, IT and RF**, respectively, out of 318 relevant entries. These are now global lower bounds across all nonempty spellings of the first marker, not just the pool already satisfying a necessary occurrence threshold. They exceed the allowance of 29. Even allowing the later marker to choose among three spellings, some two-character gap would have to allow **at least 8 / 9 / 8** different spellings. This does not show that permitting that many works.

## Data and model

Source: [Chinese Wikisource contributors, revision 2490492](https://zh.wikisource.org/w/index.php?title=%E7%A5%9E%E8%BE%B2%E6%9C%AC%E8%8D%89%E7%B6%93&oldid=2490492), [CC BY-SA 4.0](https://foundation.wikimedia.org/wiki/ToU). Both main attempts checked the same revision and content projections. Their HTML wrapper was 140,669 bytes (SHA-256 4fcc454bc9a6d050fde08ee89c20d802fe40023f3cf336724b5b420690d74f59). This digital edition is a comparator, not a verified copy of [Stolfi's edition](https://www.ic.unicamp.br/~stolfi/EXPORT/projects/papers/voynich/2026-02-10-sps-is-sbj.pdf). For the [three transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw) see [C100](../c100-cohort/) for attributions and normalization: first alternatives, P0, the same 23 faces ending at f116r locus 30. They are not independent manuscripts.

As in C112-A, isolate the first 味 and first subsequent 主治 in each W1 entry where both occur. There are 318 such entries out of 359. Commit to one literal first-marker spelling t. Allow daiin, dair or laiin independently for each designated second marker. Each other source character may have any width 1–8. Check prefix, gap and suffix widths against one and the same source entry. Match within 1–7 consecutive complete P0 rows on one face. A gap output G may include the normalized unknown #; marker spellings may not. V permits 29 missing entries; sensitivity U permits 29+u, with u=61/8/9 extra exemptions, one per row with #, without discarding uncertain supports. This is not automatic acceptance of a segment with #.

Of those 318 entries, 225 have a two-character gap (16 distinct types), and 93 have a gap of some other length. Here variation is allowed for the **whole two-character phrase**, independently for each of the 16 types. This is a follow-up on a reused sample, not a new independent discovery. These additional assumptions are not attributed to the cited draft as its decoding procedure.

## Why the bounds hold

Let f be maximum line-disjoint interval count, obtained by earliest finish. Exhaust all t with f(t) at least 180 over the same within-face 1–7-row intervals as before. The longest in this pool has length 6 in each transcription; no length cutoff is imposed in advance. A spelling outside has f(t) at most 179, hence forces at least 318−179 = 139 exceptions even before considering gaps. The C112 pools are subsets. Therefore taking the lesser of 139 and the best lower bound within the extended pool gives a valid bound on every t.

For a fixed t, let d[g] count the source occurrences of a two-character gap type g. Let I[g,G] contain all intervals supporting the same type, spelling and compatible flanking lengths as in C112. Define c[g,G]=f(I[g,G]) and F[G]=f(union of I[g,G] over g). With at most h different G per g:

* Q(h) sums over g the smaller of d[g] and the sum of that g's h largest c values. This upper-bounds the number of matched two-character entries, possibly counting an interval more than once. No need to choose more than max d[g]=37 outputs per type.
* P(h) maximizes over i=0..16 the sum of the i largest d values minus the sum of the i×h largest F values, padding with zeros. A set of i types can use no more than i×h spellings in total, regardless of whether their choices coincide.
* Keep the C112 bounds r (maximum supported segments in a single complete 330-segment partition), f(T) and f(O) (maximum disjoint supports of the two gap-length classes). Then

      delta(h) = max(318−r, 225−f(T), 93−f(O), 225−Q(h), P(h)).

  These are lower bounds on exceptions to the two-marker test. They are not disjoint; do **not** add them. Each bound may be attained by a different hypothetical partition.
* To bound the **sum** of the required numbers of spellings over types, take the marginal increases of each capped per-g sum used for Q. They are nonincreasing. Sorting all increases together therefore maximizes this optimistic count for any total number of (g,G) pairs: the top increments can be taken in prefix order within each type. Count the smallest number m needed to reach 225−29−u. Discard t if it fails even at h=37. A shared spelling in two types counts twice here; this is not a vocabulary size.

## Results

| Version | Extended pool | Global fixed-gap bound | V: necessary h | V: necessary m | U: necessary h | U: necessary m |
|---|---:|---:|---:|---:|---:|---:|
| ZL | 202 | 108 | 8 | 19 | 3 | 10 |
| IT | 198 | 111 | 9 | 23 | 8 | 18 |
| RF | 205 | 106 | 8 | 19 | 7 | 17 |

The minimum h is the first with at least one t not excluded by delta(h); m is minimized separately. The minimizing choices need not agree. The three fixed-gap minima also exceed the larger allowances 90 / 37 / 38. If each character can use at most b spellings and a gap merely concatenates its two choices, the number of distinct gap outputs is at most b². Thus b must be at least **3 / 3 / 3** under V and **2 / 3 / 3** under U, conditional on this model. The calculation does not recover the spellings, establish sufficient variation, or determine a language.

## Reproduction

Keep the hashed sibling fixed.py from [C112](../c112-variants/) and its pinned C105 dependency. Use the same CPython 3.12 and lxml inputs described there. From this directory:

```sh
sha256sum -c SHA256SUMS
python3 -I -B variety.py --toys
python3 -I -B variety.py "$WS_HTML" "$IVTFF_DIR"
```

The main calculation first stopped after input verification, in summary construction, because a math import was absent. A separately recorded retry added only that import to the study script, reacquired the volatile inputs under the same checks, and reproduced the preflight bytes before scoring. The separately implemented check matched both preflights and the entire final score byte-for-byte. Both rebuilt the prior C112 results. Small synthetic checks include 24,512 subset choices and 445 target counts. The offline dependency chain and synthetic checks were exercised in memory; a separate invocation of the packaged CLI on local copies of originals has not been verified. Nothing here retrieves data or includes individual spellings, witnesses, or originals.

expected.jsonl contains two compact ASCII lines:

1. [prior C112 input and score digests, per-version [pool size, spelling-list digest, support-count digest, maximum length]].
2. For each version [ordered-row digest, minimum delta(1) within the extended pool, ties, global lower bound, V summary, U summary]. The digested row per t consists of its original C112 record, Q/P/delta sequences, and both m bounds. Each summary is [u, counts not excluded at h=1..37, first h, corresponding necessary b, minimum m]. A missing h, b or m is coded −1.
