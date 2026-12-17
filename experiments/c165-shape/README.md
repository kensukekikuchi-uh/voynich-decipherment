# C165-S | A shape mismatch in the spatial clustering of word types

**No single nonnegative rescaling and offset fits any of the ten reported copy-transform streams to the manuscript curve.** Even allowing a different favorable choice of stream at each scale, the largest discrepancy must be at least 46,199/1,052 ≈ 43.915 millibits/token. This concerns these finite simulations only, not all copy processes.

Source: Petr Chunaev, [arXiv:2612.21159, §§4.6, 5.8 and Table 7](https://arxiv.org/pdf/2612.21159#page=27), 13 December 2026. The paper already notes higher mean clustering in the simulations. This post-hoc check asks whether the shape discrepancy is forced in **every** reported trial. It is not a claim about the author's intentions or an independent corpus.

## Two reasons the shape matters

- Splitting the same 39,128-token prefix into eight parts rather than four raises the manuscript's shuffle-corrected word-location information by at least 48.5%. Even the most permissive upper bound for either generator is below 43%. The exact ratio bounds are 551/371 versus 1345/941.
- From 4 to 256 parts the manuscript gains at least 69 millibits/token. Every generated stream loses at least 3. This is the only forced reversal across the 28 scale pairs using the pooled bounds. It precludes even an arbitrary nondecreasing vertical calibration. The prefixes here differ: 39,128 and 38,912 tokens, respectively. The first comparison avoids this issue.

## Finite-sample guarantee

Each of two generator settings has five reported runs. If a run is distance d from their mean, the other four deviations sum to its negative, hence contribute at least d²/4 in squared deviations. The population SD is therefore at least d/2; the sample SD is larger. Allow ±0.5 for rounding each reported integer. Widen each generator mean by 0.5 + 2(SD + 0.5) and take the hull of both intervals at each scale. No independence or distributional assumption enters.

For slope a ≥ 0 and free offset, comparing the residual at 256 parts with those at 2 and 64 gives two lower bounds on the maximum absolute error: (364 − 418a)/4 and (−110 + 634a)/4. They intersect at a = 237/526. The other constraints allow this optimum in the relaxed boxes. Without an offset the lower bound is 1933/44. The box optima need not be achieved by real trials. They apply to convex combinations of the **statistics**, not to mixtures of words or new runs. Neither component fit, topic effects, language nor meaning are adjudicated.

## Reproduce

Python 3.11+, standard library, offline from this directory:

```
python -I -B shape.py --toys
python -I -B shape.py --aggregates
python -I -B shape.py --exact
```

Two implementations agreed byte-for-byte. The single compact JSON line records the input digest, retained lengths, doubled endpoints (real, fitted, topic, pooled), reversal pairs with doubled margins, equal-length ratios, then [error, first slope, last slope] for each reference box with offset fixed at zero then free. Fractions use numerator/denominator. Registration SHA-256 ebfd2eae2e694ba69cbe73ee8a95ce3135e7719eab705221ad5b636f8ba8e03e.
