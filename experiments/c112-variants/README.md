# C112-A | Three variants of one marker, a stable spelling of another

**An ordered pair can fit the lines, but repeating the same spelling for a two-character phrase rules out all first markers in this model.** We allow the later marker to change on every occurrence. No single spelling for the earlier one passes in any of the three transcriptions, even with one extra exemption per row with an unknown character. These assumptions are additional to, and stronger than, a loose resemblance or a translation. They are not attributed to the draft as its actual procedure.

## What changes

We combine the later marker variants from [C102](../c102-capacity/) with the earlier fixed marker pool from [C105](../c105-double/). Unlike C105-C, the later marker may have any of the three specified spellings at each occurrence; it need not be the same across entries. We do require compatible lengths both before and after this pair, using the **same source entry** for all three lengths. Other marker occurrences are unrestricted.

The evidence is reused. Source: [Chinese Wikisource contributors, revision 2490492](https://zh.wikisource.org/w/index.php?title=%E7%A5%9E%E8%BE%B2%E6%9C%AC%E8%8D%89%E7%B6%93&oldid=2490492), [CC BY-SA 4.0](https://foundation.wikimedia.org/wiki/ToU). The main run's HTML wrapper was 140,635 bytes, SHA-256 723aeccca3d734b41e0f2b3bdc262fc694051bfb299cd2fb529be75595070edf. The pinned revision, heading and text projections are checked separately. This digital edition is a comparator, not a verified copy of [Stolfi's edition](https://www.ic.unicamp.br/~stolfi/EXPORT/projects/papers/voynich/2026-02-10-sps-is-sbj.pdf). For the [three transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw) see [C100](../c100-cohort/) for attributions and normalization: first alternatives, P0, the same 23 faces ending at f116r locus 30. They are not independent manuscripts.

## Test

Of 359 W1 entries (headings included), 318 have a first 味 and a subsequent 主治. Of these, 225 have a two-character gap, comprising 16 distinct gap types. The remaining 93 have other gap lengths. Delete any 29 entries and reorder the rest. Treat a proposed segment as 1–7 contiguous complete rows within one face, with the prescribed separators removed.

For the designated pair write x,z,y for the source counts before, between, and after. Allow each non-marker character to yield 1–8 letters independently. The first marker's spelling t is fixed but unknown. The second can be daiin, dair or laiin. A segment has support if the pair occurs without overlap in order and the three observed lengths are in [x,8x], [z,8z], [y,8y] for one of the 318 entries. Extra matches are allowed. Neither marker contains an unresolved #; the intervening spelling G may contain it, counted as one character.

V has u=0. U grants an extra exemption per row containing # (61/8/9). For U we keep all possible supports **including** those in uncertain segments and still grant u exemptions. This is deliberately generous, not the alternate U convention where every uncertain segment is automatically a match. If feasible, t must occupy at least 289−u line-disjoint segments. Recompute C105-A's exhaustive qualifying lists before testing anything else.

For each t let R be the supported intervals, T those supported by two-character gaps and O by the other lengths. An interval can belong to both. Let f count the maximum line-disjoint subset by earliest finish. Let r maximize the number of R intervals when partitioning **all** rows into exactly 330 segments without crossing a face. The DP bit at j×331+k represents j segments, k supported. Shift by 331 plus the support flag per edge, OR all incoming alternatives, and truncate above count 330. As k≤j, no carry into the next field affects any retained bit.

For a two-character source gap g require one common spelling G for all its retained occurrences. I(g,G) contains the intervals with that exact gap and compatible lengths. Let d_g be its source count and q_g the smaller of d_g and max_G f(I(g,G)), zero if absent. Set Q to the sum of q_g. Separately rank the output capacities f(union over g of I(g,G)) in decreasing order. For each i=1,…,16, the i most frequent source types have at most i output spellings; take P as the maximum nonnegative shortage of the top-i output sum against that source demand. Use zero padding. These are optimistic bounds on separate constraints; competing intervals may still overlap.

A lower bound on missed entries among the 318 for this t is

    δ = max(318−r, 225−f(T), 93−f(O), 225−Q, P).

Do not sum these terms. A necessary condition is δ≤29+u. We do not solve the full assignment problem here.

| Mode | Version | Candidates | Best r | r≥289−u | Smallest δ in pool | Allowed | Pass |
|---|---|---:|---:|---:|---:|---:|---:|
| V | ZL | 110 | 305 | 5 | 108 | 29 | 0 |
| V | IT | 110 | 296 | 3 | 111 | 29 | 0 |
| V | RF | 111 | 307 | 8 | 106 | 29 | 0 |
| U | ZL | 151 | 305 | 23 | 108 | 90 | 0 |
| U | IT | 113 | 296 | 7 | 111 | 37 | 0 |
| U | RF | 115 | 307 | 8 | 106 | 38 | 0 |

The minima apply **only inside the corresponding candidate pools**. Strings outside already fail admission at the specified budgets. These numbers are not global estimates of error if the budget changes. A test failure does not invalidate Chinese, a translation process, other segmentation, varying gap output, or alternative spellings.

## Offline reproduction

With the same lawfully obtained inputs as C105, Python 3.12 and lxml, keep the sibling C105 source at its pinned digest. From this directory, with assertions enabled:

```
sha256sum -c SHA256SUMS
python3 -I -B fixed.py --toys
python3 -I -B fixed.py "$WS_HTML" "$IVTFF_DIR"
```

Tiny exhaustive partitions, packed DP, direct pattern enumeration and collision examples are checked first. The two research implementations independently froze inputs and results. Both reproduced the same aggregate JSON, not separate historical evidence. This bundled wrapper combines those stages. No data, keys, individual locations or proposals are included.

expected.jsonl is canonical compact ASCII sorted-key JSON plus LF. Line 1: earlier input hash, digest of the 359 profiles, digest of the 16 type counts, and per-mode u, row counts per face, size and digest of t pool. Line 2: per-mode [row digest, maximum r, number passing r, minimum δ, ties, number passing all, digest of survivors] and two intersections. Rows are ordered by length and then spelling of t. Each row covers the digest of R,T,O and the I lists, r, f(T), f(O), Q, P, δ, and the digest of q_g in source type lexical order. Intervals use 8×zero-based global start row + width−1.
