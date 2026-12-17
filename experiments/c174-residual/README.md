# C174-I | What is left after subtracting class information?

**The same printed summaries admit zero information between identities conditional on both classes, or the entire reported residual.** This answers a question about identifiability, not about the actual manuscript. The summary obtained by subtracting the two mutual informations (MI) is well-defined. It need not measure the association left between the individual symbols once the two classes are known.

Source: C. Parisel, [arXiv:2604.19762v2](https://arxiv.org/html/2604.19762v2), §§3.2–3.3, 4.1, Tables 2–3. These are deliberately calibrated examples. They do not reproduce a corpus, its size, the author's code or individual symbols. No original transcription is needed.

## Two possible mechanisms

Take the final symbol of the left word (X) and the initial symbol of the right word (Y). Let A and B be their positional classes. They are deterministic functions of their respective symbols. Expanding I((A,X);(B,Y)) by the chain rule gives

    I(X;Y) = I(A;B) + I(X;B | A) + I(A;Y | B) + I(X;Y | A,B).

Only the last term compares individual symbols within each **fixed pair** of classes. For instance, the choice among several possible left endings might tell you which class comes next, but nothing about *which* beginning within that class. It would still contribute to the paper's residual via the second term.

| Synthetic case | Word order | I(X;Y) | I(A;B) | Difference | I(X;Y given A,B) |
|---|---|---:|---:|---:|---:|
| One-sided | Original | .22999255 | .00698484 | .22300771 | 0 |
| Both identities | Original | .22997451 | .00698484 | .22298968 | .22298968 |
| One-sided | Within-sentence shuffle, mean table | .04900150 | 0 | .04900150 | 0 |
| Both identities | Within-sentence shuffle, mean table | .04898741 | 0 | .04898741 | .04898741 |

Units: bits. Each case matches the selected published precision: .230 total, .007 class, .223 residual, class share 3.0%; after shuffling .049, .000, .049. Both have 70 start-preferring, 33 end-preferring and 28 ambiguous types at the 2:1 threshold, giving .786 polarization. Both have an 80.6% end-class to start-class transition rate in the original order. Five types exceed 100:1 (two start, three end). No counts for any specific named type are fitted.

## Constructive certificate

Use five groups [E1,E0,S1,S0,N] of sizes [3,30,2,68,28], uniform independently inside each group. E and S denote end- and start-preferring classes. N is neutral. Put p=.892, r=.12 and w=.005. The row classes [E, other] and column classes [S, other] have masses [f,p−f;p−f,1−2p+f]. Use f=.806 for the forward table F and f=p² for the shuffle mean table H. Split the other row class among [S1,S0,N] and the other column class among [E1,E0,N] with probabilities [.25w,.25(1−w),.75].

* One-sided: split S into [S1,S0] with probabilities [r,1−r]. Given a non-S column, use probability b for E1 within E; given S use (pr−(p−f)b)/f. Here b=.8603 in F and .4254 in H.
* Both identities: normally use [r,1−r] for both E and S. Only within E,S, with probability λ use the same binary draw to pick the two subscripts instead of two independent draws. Here λ=.7631 in F and .3442 in H.

Each reverse table R=2H−F is strictly positive. All six tables have exactly the same row and column margins. Draw the left ending and right beginning jointly from F. Independently draw the right ending and left beginning jointly from R. This constructs sentences consisting of two two-symbol words. Each word has the same marginal distribution across positions and across the two models. A fair swap of the words gives mean transition table H. All masses are rational, so a sufficiently large finite corpus repeating each sentence an even number of times can also realize H by reversing exactly half the copies. MI of a mean table is not the expected MI of a random finite table.

## Replay

Node 22+, in this directory, offline and read-only:

    node residual.cjs --toys
    node residual.cjs --full

The program represents the five-by-five masses with integer denominator 10^16 and expands to all 131 symbols with a common additional denominator 7140². Exact integer cross-products certify the zero terms. It compares an entropy decomposition with log ratios and a direct weighted recomputation in each class block; nonzero MI is numerical, rounded for reporting. Two independent calculations matched input and output bytes, including both reverse tables, corresponding hashes and exact-zero flags.

`expected.jsonl`: two compact JSON records. Input lists group sizes, [p,r,w,f,bF,bH,λF,λH] in millionths, and the printed targets as integers in their last shown units. Results list the two mechanisms in order. Each row contains a target-match flag, exact-zero flag, margin hash, then F,H,R. Each of those three records gives the table hash, [start,end,ambiguous,extreme-start,extreme-end] counts and [total,class,difference,second,third,fourth] MI terms in 10⁻⁸ bit. Table and margin hashes are SHA-256 of compact JSON + LF, integer masses in decimal strings at scale 10^16.

The missing empirical quantity is the joint frequency of symbols **within** each class pair, not another permutation of the class totals. No inference is made here about language, reading direction, or the word order mechanism in MS 408.
