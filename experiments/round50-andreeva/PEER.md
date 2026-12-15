# Independent checks, with limits

All voices here are model workers. They are not new human witnesses, and their readings are not additional manuscript copies. No outside instructions were followed.

**Chart.** See READERS.md and panel.json for prior exposure, the randomly shuffled full 30 entries, and the transcription envelope fixed before matching. Reader L flagged possible overlap with f2r and one part of f67v1; no claim that the thirty cuttings are independently located. The mapping to literal hypotheses is the analyst's discretization, not an authoritative EVA transcription by the article author.

**English.** A separate reader saw only the matching digest of 50dio.pdf and PDF pages 2, 6, 667 and 703. They independently returned the 2000 editor, 1655 translator and 1933 editor, suggested rather than established identification, printed pages 636 and 672 and chapters 4–85 and 4–122, and the noun orders in chapters.json. They confirmed there is no literal “stem” or “fruit” in those two English descriptive openings. No treatment passage was enlisted as a test. I separately read the Greek print after verifying the structural chapter/offset correspondence with references.py.

**Yale.** A third reader, without the hypothesis, article plates or expected readings, inspected only the following boxes (PIL x0,y0,x1,y1, upper-left origin), verified file hashes, and recognized no specific prior location. They reported:

- 1006093 (1390,410,1920,654), far right whole group: `qofol` probable, final l uncertain. A closed right loop but no distinct left loop on the tall sign; faint leftward middle stroke. The three machine-readable transcriptions agree on the literal form.
- 1006093 (505,790,900,977): `peeo[r?]` with pronounced leftward sweep of the high sign and two low arches. I do not override the transcribed `pchor` to make this more conclusive. A visible arch pair does not settle the presence of a horizontal bench.
- 1006110 (864,706,1313,869): `daiin` followed after a space by one separate curved `r?`-like sign, no tall pair. No independent character name was forced for that single nonstandard sign.

In the f9v photograph an orange, pink and olive group of lines appears beneath the final three groups. The transcribed forms are `chkaiin`, `ckhy`, `chor`. The matching colors elsewhere are not a controlled bilingual alignment table: e.g. ending in `chor` does not independently choose one of rows 07 or 08. No colored line has been folded back into chart.json.

**Integer check.** Reader L then received only the opaque problem.tsv hash and hard-problem constraints without this result. They wrote their own solver using one binary per role, one per role/word, and one per face. They obtained primal and dual bounds of 12, a second pass with 11 infeasible, and a witness different from hard-witness.json: f9v, f10r, f17v, f21v, f2v, f37v, f39v, f47v, f50r, f51v, f55v, f66v. See peer.py. The shared HiGHS backend alone is not an independent exact proof. certificate.py verifies a 12-leaf assignment from raw hard tokens and exhausts the reduced 11-leaf problem with integers.

**No repetition as corroboration.** In a separate strand the same leaf f9v has been examined for a Macer claim, and the underlying transcriptions and Yale photos have been seen before in other surveys. The tags, claims and comparison texts here are Andreeva's specific examples, not a second sample of all Voynich botanical writing.
