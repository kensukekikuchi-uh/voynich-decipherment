# Suffix-channel check, 2026-12-15 UTC

Exploratory follow-up. Having already seen the aggregate shift across matched contexts
of m/r/iin, **do not** infer equivalence from a small combined difference. Test whether
a model allocating context-dependent mass from r and iin to m actually predicts the
seven categories of terminal endings, not merely an aggregate frequency.

Filter as in end_m.py, per-panel exact base matching, 5-fold whole leaf hash as previously.
For each ending predict the terminal outcome using regularized NON-final proportions
of the same panel and base. These covariates may look at interior words on the held-out
page but never that page's line ends. Pool toward base-specific non-final frequencies
of training leaves (pseudo-count 4), those toward Currier and preceding vowel-like sign
(a/o) rates (pseudo-count 10), those toward training overall (pseudo-count 10,
Jeffreys 0.5 for each of seven outcomes). Compare:
* No adjustment; a single channel r->m or iin->m; shared channel {r,iin}->m;
  free six channels; any non-m->m with a shared rate; a constant rate conditioned on
  a/o and Currier, without local counts; and a baseline seven-way odds tilt.
* Fit rates on training terminal outcomes only. Compare mean out-of-fold bits per
  ending and per binary m indicator, paired by leaf with bootstrap (4999 draws).
  Treat any sensitivity analysis as post hoc and never transfer a Latin sound.
* Controls simulate m at the end by marking 40% of r or 40% of iin or 40% of both
  in a draw from a known predictor; these evaluate discrimination of these channels
  by the scoring implementation, not the real scribe or a hidden plaintext.
* Repeat on other IT and RF transcriptions; they transcribe the same physical work.
A direct alias channel does NOT model differential underlying vocabulary at line ends;
the fitted channel probabilities are not estimates of actual historical usage.
