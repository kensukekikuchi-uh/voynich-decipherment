# Round 42. Can the published 169-row concept map be generated, and from what input?

Published 2026-10-09, 西住玄 (unizho), Zenn article 70b267c87d4c9b.
Do *not* execute downloaded code. Retrieve the public body using Zenn API and
compare to the official article HTML. Zenn API response hash
6d24acd00e2fdeb5c7947bc5287221916fc7f8c34078c02ab1987d5f3f2e55fd,
UTF-8 article.body_html hash 046975aaf2f2596f036936fc75d46a2c9d9b05c354c4896923dd2b8f1677faba.
Test public input candidate Stolfi EVA interlinear 1.6e6 text16e6.evt.gz
SHA256 d29491a847529ff0b5fcff8b51e707b59e093c9629ce0cf2e179c6c8d65d52da.
This is a hypothesized sufficient pathway, not a claim the author personally
read or processed a particular file in this way; more recent corpora can
descend from it. The visible article does not specify version or input parser.

Scope: f75r Lines 1–6 are calibration only. General portions of the article
including headings, the number of published lines, method, claims and examples
may be known. A discovery read has shown exact support for the following
reader-aggregation on the calibration data, with 81 distinct tokens. This
is conditional transfer of a source reconstruction; the corpus and these
folios have been digitally processed under unrelated hypotheses before.
Scores on f75r remainder are same-face results, f75v separate face but
same leaf, f76r/f78r separate leaves (primary). Score entire faces, no
moving line numbers or cherry-picking. No semantic values invented here.
Independent validation of an analyst-proposed preprocessing step, not
independent verification of the author's lexicon or deliberate procedure.

1. Extract each h3 Line N under the four folio h2s and the concept row as
white-space-separated strings following 概念マッピング:. Strip leading/trailing
* only, keeping each 【class】 opaque; [literal] is an exact identified
input spelling. Measure any exceptions (line absent, markup, literal syntax).
2. Read .evt ISO-8859-1 lines in file order with
^<(f...)[.](word-segment)[.](decimal);(word-witness)> and the payload.
Replace {label:...} with a dotted break at either end retaining the interior;
remove other {...} comments. Delete non [a-z.,= -], then split on one or more
of period, comma, equals, space or hyphen deleting empty results. Keep each
token first seen at the same (face, decimal, index within that source row,
exact token), in file order, discarding segment and witness identity in the
key. Thus a different reading at the same printed word position is appended
in the cross-reader stream, and e.g. .P.1 + .L.1 contribute to a single line.
Do not pick a permutation or switch normalization on held-out lines.
3. Negative/baseline controls: first .P.;H alone, .P. alone allowing
cross-reader differences but no labels, all readings and segments without
the deduplication, and the proposed merged input but with all brace comments
removed (including labels). Optionally break out individual other source rows.
Positive controls: the training examples, plus artificial planted mixed
lines with known positions or the original input identity checked in the
source archive. Geometry check of pilot f75r.P.4 vs .L.4, and if feasible
an independent manuscript line on the earliest different leaf (f76r then
f78r) where a predicted [literal] from the opposite segment matches a line
also containing .P. Otherwise inspect the first independent fully ordered
multi-witness example with a forced difference. Do not use reading variants
on held-out data to repair outputs. Keep local numbers and modern physical
numbers separate.
4. A pass requires identical length plus all [literal] at exact positions;
also report separately rows with ≥1 literals to avoid crediting unconstrained
layouts. Stronger frozen dictionary test: learn only from aligned first 6
rows, including echoed spellings, and require every corresponding covered
slot on held-out rows to show exactly the learnt output after stripping *.
Report eligible slots, inversions and mismatches. A literal outside the
training set is not a semantic prediction. As a counting control on full
input-matched informative lines, compute exact fraction of within-line
permutations (all occurrences distinguished) producing all the specified
literal matches, conditional on each line's number and multiset of tokens;
this is opportunity under random order, not a p-value of decipherment.
Audit reversibility of any learned many-to-one classes without selecting a
preferred meaning for a class.
5. Separately check author's deterministic edge and minimum prefix claims.
On unmerged physical paragraph loci P0 in ZL3b-n and IT2a-n (RF1b-er as
dependent editorial sensitivity), and the hypothesized reconstructed
sequence, ask two directions: what fraction of lines have final word ending
in dy, and of all dy-ending words what fraction are at line end? Likewise
literal fachys, o-initial words and am/am-ending as scoped in article.
Count their exact code prefix set qo,ch,sh,ok on every eligible word. No
empty lines. Physical readings: boundaries at . and <-> (figure gaps are
within a physical row, not a new paragraph line), split or merge commas,
retain unknown or bracketed words in their positions, leaving exact
[a-z]+-only words usable and reporting the most favorable case for unknowns.
If obvious publication-locus ambiguity, address by reporting both the four
printed faces and all remaining text-bearing biological faces f75r–84v as
a disjoint check. Inspect at least one clear violation or confirming endpoint
in the original Yale source. A true machine-readable fixed counterexample
to an absolute is enough; no inference about all codes, language, purpose,
plumbing or instructions. Positive toy with all edge and ratio constraints
satisfied; compare rejection of a single altered ending and inspect real
code's literal computations, rather than assuming a full solver.
No raw copyrighted translation output redistributed. Publish scripts, source
checksums, coordinates, narrow observations and occurrence-level diagnostics.
