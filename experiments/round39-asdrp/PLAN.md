# 39 | ASDRP frequency-rank experiment: precommit

Question: can this exact untrained *rank* rule recover the published before/after
word forms on the source transcription, separately from real Latin readings?
Outcome thresholds and raw sources are fixed before computing frequencies or
looking at the four source lines for this test. These data were used previously
for other work by this team. This is a forward *replication*, not a new held-out
manuscript transcription or a novel prediction of Shah's gloss.

Evidence trail (Academia author text, references by title and section, not AI summaries):
- 2019 Shrivastava et al., method, alphabet and five explicit exclusions (https://www.academia.edu/40504861);
- 2020 Shrivastava (https://www.academia.edu/42941517), source for v101 and Latin frequencies, WordCreator, sample size **157,918** (do not optimize to this count);
- Upadhyay et al., 2020, mapping/order and f1r PIRE (https://www.academia.edu/44018083),
  supporting the historical provenance, not fitting a key to this form;
- Rhea Shah and Robert Downing, 2021-10-16 date on manuscript (https://www.academia.edu/59376525):
  V101 morphology inferred from the prior papers and their matching example,
  as Shah v1 does not specify a file digest. Paper numbering from supplied text:
  f4r.3.1, f5v.5.4, f9r.5.8, f13r.5.7. Four claims = lowercase ok1oe as a
  unit at each of the four indicated folio.line.word places (one-based).
  Exactly 32 stated, and illustration proximity claimed directly at f5v and f9r.
  Test the companion 4ok1oe separately (conclusion).
  Five distinct targets o k 1 e 4, literal outputs imtis and cimtis vs
  proposed expansions immitis and cimmitis. Distinguish literal from blank,
  substrings from full words, and expansions from rank output.

Input v101, SHA256 f278a451d873c520f7ab509c4af12152698a1d3efd2353924e177a565c17ba7e:
https://www.voynich.nu/data/voyn_101.txt . One byte = one symbol, case preserved.
Drop exactly the initial <...> locator and CR/LF, remove the five specified
punctuation marks .?,=- from letter counts (period, question mark, comma, equals
and hyphen). No fills. Sensitivities: ASCII casefold, retain all file characters
including locators except specified delimiters and CR/LF. Report rank interval for
ties. Compare alphabet size 74, frequencies o 15.82 and k 5.38 (stated for k in
prose; distinguish Latin m). Target Latin facts I=1, M=10, T=5, S=6, C=11, from
the source cited by earlier papers https://www.sttmedia.com/characterfrequency-latin
and checked by the *Latin* column of Yaxin Hu, final Adelaide project,
Appendix 2 pp.44–45 (Takahashi column NOT the target manuscript transcript).
Do not republish the frequency table or impute any other Latin rank as a fix.
Locations use literal locator first, split period and comma as the list of
spaces in 2019, break at terminal - or =, keep ? as unknown. Also compare
soft comma joined, and exclude units adjacent to comma in a strict view.
Count raw substring matches as a ceiling; check f1r separately as the first
few lines (incl ok1oe at f1r.7) were sighted when validating the format.
Crosswalk via GC2a-n (adapted version) to ZL3b-n and IT2a-n by unambiguous
shared row locations and visible distinguishing geometry if possible, never
replace source failures with these versions. Compare known locations to Yale
manuscript directly; at the two spatial claims ask readers blind to expected
meaning to check orientation and placement if positioning is reliable.

Latin controls: first the securely located positive form Horace Carm. II.5.10,
immitis, at source or paired witness (Perseus XML and Latin Library);
second, separate 1507 Canon Latin files, Arabic and Latin Corpus v0.4.0
Avic_Canon_la.xml, five books separately, lexical unit NFKC/casefold continual
letters, preserve u/v and i/j, join only marked word continuation, remove note
and sic and use corr, fix before search. Record imtis / immitis / cimtis /
cimmitis, allow explicitly labelled inmitis and imitis in a separate report.
No translations of clinical content. With the same five Latin letters counted
on the Canon as well as on Horace, test if any of the actual ranks are stable.
For a calibrated **positive**, build one fixed bijection swapping case of
the printed Latin lowercase letters and mapping i,m,t,s,c onto the published
v101 o,k,1,e,4; other letters get their own unique symbols. Test rank
recovery on all forms in the same text (construction check; report ties),
then a *different* book as held-out text with the other books' Latin ranks,
plus Horace vs Canon. The latter are honest real-language sensitivity tests,
not evidence for or against a different language in the manuscript. Never
tune ranks on the proposed reading. Rank equalities/inequalities, permitted
sequence, morphology and semantic evidence answer different questions.
No inference about medicinal effects or plant identity from color.

