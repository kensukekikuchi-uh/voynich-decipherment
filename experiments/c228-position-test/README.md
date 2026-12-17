# C228-P | A test of order even if the starts are unknown

**Knowing how often each label occurs in each zodiac sign would not be enough.** A two-part index also predicts that the *positions* of the repeated spellings line up across different signs. This provides a way to test an order chosen before seeing the spellings. No such comparison to positions on the manuscript has been made here.

## What would have to line up?

Retain the strict, provisional family C assumptions in [C225](../c225-repetitions/). Ten distinct sign codes and 26 position codes are necessary. In one complete 30-place sign there must be 23 unique spellings, two pairs and a triple. It is not enough that **some** two pairs and a triple be present. The two pairs and the triple use the same respective sets of positions on all ten signs, apart from omissions and additions. Spelling names themselves can differ across signs.

Suppose that one full order of all the labels has been specified within each sign, including a prior rule for split signs and multiple rings. Without reading the label strings, fix how signs are defined, which labels count, which units constitute one spelling and how uncertainty is handled. A possible test would ask whether **any** of the following alignments works:

1. Pick eight or nine extra labels in total and set them aside, allowing them to be anywhere in the order. The numbers need to leave 29 or 30 retained labels per sign.
2. Choose a starting point and a direction independently in each retained order. If there are 29, choose any one of the 30 nominal positions to be empty.
3. Look for a single equality pattern on the 30 positions which agrees with the retained labels in every sign. A gap hides one position, not the comparison of any two remaining positions. A full test must also satisfy the original cross-sign and count constraints.

This assumes a circular order within each sign, **not** an arbitrary rearrangement or independent rotation of every small group on a page. The irregularities and drawing scopes in [C221](../c222-separation/) are reasons to specify the order, not grounds for choosing the most favorable one.

## Conditional benchmark, not a measured result

In the benchmark, hold each sign's entire inventory of spellings fixed. Independently shuffle the individual occurrences within each sign. We upper-bound the probability that even one alignment could pass. Ignore constraints on spelling identity **between** signs, and retain only the possible column and vacancy multiplicity profiles from C225. Sum the bounds for every permissible alignment, including unsuccessful or duplicated choices where applicable. This makes the bound conservative under the specified shuffle, not under other writing processes.

|Allowed change of each retained order|Largest upper bound over all possible sign sizes (approximately)|
|:--|--:|
|Fixed order|5.678 × 10⁻³⁵|
|Any start|2.389 × 10⁻²⁰|
|Any start and either direction|2.446 × 10⁻¹⁷|

All three maxima occur when one sign has 29 labels and the other nine have 30. Under the most permissive of these three modes the maximum is exactly **2,129,002,496 / 87,042,640,707,203,055,697,265,625**. Multiplying this upper bound by 204,421,180,507,632 still gives less than 1/200; one more would exceed it. That arithmetic is a sensitivity check on a union bound for prespecified complete orders under the same null, not permission to fit an order to the spellings.

**These are not probabilities that this manuscript is or is not a code.** We have no observed fit, no tested position list and no demonstration that a historical scribe's order was exchangeable within signs. A predictable pattern could have causes other than a code for degrees. Failure would concern the tested model and position convention only.

## Derivation

Let p_k count the column classes of size k. The number of partitions of n indexed places into unlabelled classes of profile p is

```
P(p) = n! / product_k [p_k! (k!)^p_k].
```

The full template p=(23,2,1,0,0) gives 213,759,000 choices. After a gap in a class of size k, use p^(k), obtained by replacing one k with one k−1, dropping zero. Every fixed subset and chosen rotation or reflection of retained occurrences has a uniformly shuffled order conditional on its retained multiset. A specific equality pattern has probability zero if the profile is wrong, and otherwise 1/P of that profile by permutation symmetry. Distinct choices of subsets, templates and rotations do **not** have to be independent. Independence is used only across signs for fixed choices.

Let D=30, m_i=29+t_i be sign lengths, with nonnegative t_i summing to nine. Let z_k be the number of gaps affecting a class of size k, v their sum and q=10−v. Let A(n)=1,n,2n respectively, and e_q be the elementary symmetric sum of products of q different t_i. For fixed p,z, the union bound is

```
P(p) × [product_i binom(m_i,D−1)] × e_q(t)/D^q
     × v! / product_k z_k!
     × [A(D)/P(p)]^q
     × product_{k:z_k>0} [k p_k A(D−1)/P(p^(k))]^z_k .
```

The e term chooses the full rows because binom(m_i,D)/binom(m_i,D−1)=t_i/D. The multinomial assigns vacancy classes to the other rows. A gap in a k-class has k p_k possible positions. Sum over the four distinct (p,z) templates and clip at one. No multiplicity for alternative descriptions of the same event is needed.

There are 30 sorted vectors of lengths to check. In fact e_q equals either 1 or 9 since q is 0 or 1. The only length dependence that remains is the binomial product. Its successive ratio in one t is (30+t)/(1+t), strictly decreasing: moving a unit from the larger of two t values to the smaller strictly increases the product when the two differ by at least two. This proves the maximum at the most even lengths, consistent with the full enumeration.

## Offline reproduction

With sibling C222 and C225 aggregates present, use Node.js 18+:

```sh
sha256sum -c SHA256SUMS
node check.cjs --toys
node check.cjs --full
```

In V8 the toy suite tested partitions for widths 3–5, 157,440 order permutations including repeated elements, and 489 aggregate role-count checks against explicit enumeration. Both modes were checked with in-memory files. A separate implementation gave identical output.

The JSON line records the four distinct [p1,…,p5,z1,…,z5] cases, the thirty sorted length vectors each followed by three reduced upper-bound fractions, and three summaries [maximum numerator, maximum denominator, zero-based indices attaining it, floor(denominator/(200 numerator))]. Large integers are serialized as decimal strings. No label strings, individual coordinates, photographs or transcriptions are used.
