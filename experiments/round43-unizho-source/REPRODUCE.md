# Reproduction of input provenance, not a translation

Requires the sibling **round42-unizho** package. Use Python 3.12.16 with lxml 6.1.1 and Pandoc 3.1.11.1 (built-in commonmark, sandbox, standalone local subprocess with no plugins). No third-party R or author code is loaded or executed. All analyses are read-only; the scripts print JSON. Do not disable Python assert.

1. Follow the R42 setup for six public inputs using its SOURCES.json. Supply absolute environment variables as below. To reproduce the original historical test exactly, use the full web response hashes locked by R42. Metadata-only response differences on a refreshed Zenn page can be checked using R42's fresh_check.py (R42 reproduction only).
2. Put the five files in CORPORA.json in VM_ASC under the listed local names. The original filenames in the two directories are identical; keep the two local identifiers separate. They come from commit [decc4caaa6515b86e42a219d1da8d81114736f2e](https://github.com/chirila/Voynich-public/tree/decc4caaa6515b86e42a219d1da8d81114736f2e). The paper retrieved at https://www.lukelindemann.com/docs/voy_entropy_wp_2020.pdf had SHA-256 be6dd1c9607023a25d95fb0e4c466025fb055c2a88004b643afccb4fc07d8f50. It was used to identify the repository, not as a machine input.
3. In this package's directory:
```bash
export VM_ROOT=/path/to/parent-of-round42-unizho
export VM_ASC=/path/to/article-and-corpus-downloads
export VOY_MARG_DATA=/path/to/parent-of-text16e6.evt.gz
sha256sum -c SHA256SUMS
set -eo pipefail
sha256sum -c LOCK;sha256sum -c METHOD;sha256sum -c DLOCK;sha256sum -c GLOCK
python3 -B chains.py | cmp - report.json
python3 -B display.py | cmp - display.json
python3 -B gaps.py | cmp - gaps.json
python3 -B peer-table.py "$VM_ASC"/42japi.json "$VOY_MARG_DATA"/text16e6.evt.gz "$VM_ASC"/43pubwords.txt "$VM_ASC"/43words.txt | cmp - peer-table.json
```
When historical source packs are copied to the same parent, VM_ROOT also contains ZL3b-n.txt and calendar/*. The R43 scripts use R42's parser and primary result and do not require the alternate modern transcriptions. The second implementation uses its own HTML parser and imports the first half of our local peer.py via Python source prefix. It executes no article or downloaded source. The extra peer check of 158/169 by restoring em boundaries was run as a one-off, not part of the peer's original direct table output.

## Chronology and arithmetic

- PLAN.md and chains.py (METHOD) are primary. 43pubwords.txt = Corpora, 43words.txt = R-code version. Only eligible 4-face records are compared, including 45 empty words and three noninteger line-number entries in the ordered-column audit and excluding those 48 from the aggregation. The two versions have identical word-position sequences there. Per-face failures are in report.json. H alone still stacks separate placement sections.
- DISPLAY_PLAN.md was written after observing the literal mismatches. The first implementation asserted no nested em; that stopped before a result because twelve emphasis tags contained others. display.py walks them recursively, performing exactly the same start/end restoration on every tag. It tests equivalence with a fresh CommonMark rendering, not unique source Markdown. Public references: [Zenn Markdown guide](https://zenn.dev/zenn/articles/markdown-guide), [CommonMark emphasis and strong emphasis](https://spec.commonmark.org/0.31.2/#emphasis-and-strong-emphasis). Controls replace tag boundaries with underscores or omit them. Cleanup of exterior * for input scoring follows R42. Counts including the marks are separate.
- GAP_PLAN.md is postdiagnostic. The assignment relation in gaps.py is a function, not required to be injective. Every literal must agree exactly with the corresponding source token. Rows of equal length provide a fixed output relation; on an overlong row each possible location of one unexplained source slot induces a partial function. If this contradicts an existing value, it is inadmissible. If two partial functions contradict each other they cannot both be extended. Conversely a consistent union of all partial functions extends to a function by arbitrary values on the unobserved types. Thus pairwise compatibility of the options suffices; separately, directly building each merged function gives exactly the same enumeration. The 81-type screen allows 1,440 gap vectors, full matching lines leave 324 candidates if checked separately and 180 jointly; stripping exterior markup gives 540 and 252. This is an ambiguity count, not the probability that any option is true. No reassignment of the 99th ordinal, star trimming within [ ], or linguistic scoring is allowed.
