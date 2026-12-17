# C175-O | A directional gap made using only sentence positions

A finite **artificial** corpus can reproduce three particular printed statistics simultaneously, with no content-based rule connecting one word to another. It has the specified numbers of words and sentences. Its symbol types, sentence lengths and other statistics are not a reconstruction of the manuscript.

**A second result is conditional on comparable measurements.** If the three reported figures use the same sample and plug-in statistics, at least about **26%** of the reported gap is the difference between two target entropies. That term depends only on which sentence endpoints were omitted. This does not imply that removing endpoints would leave the rest of the effect intact: the other term can change too.

Source: C. Parisel, [arXiv:2604.19762v2](https://arxiv.org/html/2604.19762v2), §§3.1–3.2 (sample, definitions), §4.1.2 Table 3 and paragraph (v) (forward MI and ratio), §4.2 Table 4 (real-data row). The primary review read all three numbers. The second review confirmed the sample, definitions and Table 3, and treated the ratio and Table 4 value as supplied premises. There was no new corpus extraction.

## Decomposition and a lower bound

Let F use original and R reversed word order within each sentence, **without reversing individual words**. At an adjacent pair let X be the last symbol on the left and Y the first symbol on the right. Work at one symbol on each side. In bits, define

    D = H_R(Y|X) − H_F(Y|X)      (negative of the paper's signed gap)
    A = H_R(Y) − H_F(Y)
    B = I_F(X;Y) − I_R(X;Y)
    D = A + B.

With forward MI .230, forward/reverse ratio 4.5 and signed gap −.2431, allowing half the last printed unit either way, B ranges from .17792697 to .17984066 bit and A from .06320934 to .06522303 bit. A/D ranges from .26006723 to .26824196. These are rounded extrema over the box, not statistical confidence intervals. If the estimators, tokenization, populations or orders differ, these inferences need not hold.

For 37,016 words and 5,820 nonempty sentences there are N=31,196 transitions. F targets omit each sentence's first word, R targets omit each last word. Thus half the L1 distance t of the **integer** target counts is at most the number of sentences with different first and last initials. For at most 131 possible initials, at least **121** unit moves are required by the lower bound on A.

To see this, let g(n)=n log₂ n with g(0)=0. The entropy gain times N is the decrease in the sum of g over donors, minus the increase over recipients. For t deletions the first term is at most g(N)−g(N−t), by monotonicity of the first differences. For t additions the second is at least the sum obtained by distributing t as evenly as possible over 130 initially empty recipients, by the same monotonicity. At t=120 the resulting upper bound is .06296573 bit; at 121 it is .06349035 bit. This is a necessary condition, not an assertion that the other figures are jointly feasible with only 121 changes.

## One deliberately fitted counterexample

Use words made of one of two initial symbols and one of three separate final symbols. In each sentence, the penultimate word has final symbol 1, the second word of a five-word sentence has final symbol 2, and all remaining finals are 0. Initial symbol 1 is allowed only in the first and last word; other initials are 0. The numbers below were selected using the published summaries, not predicted in a blind test.

| Words | Sentences | Initial 1 on first word | Initial 1 on last word | Both |
|---|---:|---:|---:|---:|
| 5 | 733 | 406 | 329 | 182 |
| 6 | 2,258 | 1,250 | 1,015 | 562 |
| 7 | 2,829 | 1,566 | 1,271 | 704 |

The last column rounds the product of the two preceding counts divided by sentence count. Lay out both, first-only, last-only, then neither. No rule inspects a neighboring word. Conditional on sentence length and the left position, X is deterministic; the conditional MI there is exactly zero in either direction.

Forward MI .23033795 bit, reverse MI .05103840, ratio 4.51303262, signed gap −.24309987: all three round to the specified figures. Removing both endpoints of each sentence before taking transitions makes both MIs and the gap zero **in this example**. The interior has been made deliberately simple. This is not a fit to the 131-type profile, the shuffled results, within-word perplexity, bootstrap uncertainty, or any of the other language samples. The different construction in [C174](../c174-residual/) is not combined with this one.

## Replay

Node 22+, in this directory, offline, no writes:

    node endpoints.cjs --toys
    node endpoints.cjs --full

Small tables check the entropy identity and 58,758 pairs of count vectors check the integer upper bound. Full replay compares generated adjacency counts against direct formulas. Two independent implementations agreed on input, four count tables, the inverse calculation and all rounded results.

`expected.jsonl` has input then output, compact JSON+LF. Input: word count, sentence count, alphabet cap for the bound, targets in last printed units, then the three sentence frequency columns before the overlap. Output: B,A,A/D lower and upper endpoints in pairs; t and the two neighboring entropy ceilings; overlap counts; four rows F,R,trimmed F,trimmed R, each [counts by X then Y, target entropy, conditional entropy, MI, MI given length and position]; [ratio,signed gap,A,B,D,A/D,trimmed gap]; and joint match. Real numbers are rounded at scale 10⁸. No raw manuscript or simulated sentences are included.
