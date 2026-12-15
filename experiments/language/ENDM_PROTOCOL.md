# Context transfer test for terminal m, 15 Dec 2026 (UTC)

Exploratory after finding f99v and inspecting the overall frequency of terminal letters
and examples. Before fitting the transfer models use the following fixed setup.

* ZL3b EVA. Primary endpoint: predict whether a paragraph line's final word, if it has
  the form (base ending in a/o) + (m/r/l/s/n/in/iin), terminates in m.
  The selected line ends cover am and om (most -m tokens); do not generalize to -im.
  No reconstruction of unclear glyphs. Remove final-word uncertainty and locate
  the original line boundary before removing unclear tokens. Keep base literally;
  treat ch, sh and gallows benches as units only for length.
* Five held-out folds by SHA256("voynich.glyph.408."+numeric leaf) modulo 5. Same
  leaf's all panels held together. For each test leaf, suffix profiles and the logistic
  regression must use other leaves only. Train/test on line endings; build profiles from
  non-final words of training leaves only. Secondary transfer: IT and RF on same folios.
* Baseline logistic regression C=1 standardized features: a/o, Currier, packed base length,
  overall nonterminal base count (log1p), and nonterminal -m propensity. Smooth the
  suffix probabilities by 5 observations distributed as the pooled train-nonterminal profile
  conditioned on a vs o. Alternatives: add each of the six non-m suffix probabilities
  individually, or add all. Report average log-loss improvement in bits per selected final word.
  Check signs, leave-one-section-out sensitivity if warranted. Seven candidate tests:
  4999 leaf bootstrap samples, fixed out-of-fold predictions, one-sided 0.05/7 lower percentile.
* Synthetic injective positive controls: replay the same comparison on
  line-final -r vs other non-m suffixes, changing those -r to -m at line end and
  dropping actual line-final -m from that benchmark. Repeat substituting -l and -iin.
  Expect the corresponding transfer feature to help; the full model can also help.
* A possible relationship in a conditional distribution is NOT a translation, sound
  equivalence or proof of an allograph. In particular -m can be a layout marker, an
  abbreviation, a normal language suffix or a feature of an artificial encoding.
