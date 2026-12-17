# C230-Q | How many entry ends must conflict, even without an alphabet?

**For any assignment of 330 distinct entries to distinct row ends, some comparisons between entry ends must fail.** In ZL at least four conflicting pairs can be chosen with no entry in common. The corresponding numbers in IT and RF are ten each. Even after giving every entry a free choice to skip its last transcribed symbol, the lower bounds are two, eight and six. These are *minimum numbers* of disjoint conflicts, not identified pairs. The conflicting entries can change with the proposed assignment or transcription.

## Model and a weaker test than a fixed code

Use the 359 comparison entries of [C117](../c117-endpoints/) and only the one-row Q bounds in [C125](../c125-wildcards/). Those pages give source credits, licenses, transcriptions, conventions and restrictions. The comparator is **not** verified as the proponent's edition. The three transcriptions are of the same object. This is a post hoc mathematical implication of checked aggregates, not an independent reading of the manuscript.

Assign any n distinct entries to any n distinct transcription rows. Ignore order, row interior, location of the other edge, entry length, minimum character output length, paragraph marks and stars. From the specified row edge look only up to but not including the first placeholder or the opposite edge, retaining all literal symbols in the row if there is no placeholder. Ignore anything farther in. Up to s rows may first drop one symbol of this retained stretch (empty stays empty). The decision to shift a row is fixed across comparisons. At the corresponding source edge, take the length h of the longest sequence of identical Han characters shared by a pair of entries, looking inward. Call it a conflict only if the two observed row strings disagree at a position no farther than h into **both** strings.

This test is implied by a stable nonempty output for each character at a properly aligned edge. But the test itself demands **no** shared alphabet or fixed encoding: alone, a repeated internal character imposes nothing. The opposite output direction and the other source edge are separate rows of the file, not extra evidence.

|Source and row edge|n|Max skips per entry|Lower bound on entries that must be removed to leave no conflict, ZL / IT / RF|Lower bound on disjoint pairs, ZL / IT / RF|
|:--|--:|--:|--:|--:|
|End to end, with or without titles|330|0|8 / 19 / 19|4 / 10 / 10|
|End to end, with or without titles|330|1|3 / 15 / 11|2 / 8 / 6|
|End to start, with or without titles|330|0|22 / 25 / 24|11 / 13 / 12|
|End to start, with or without titles|330|1|0 / 0 / 0|0 / 0 / 0|
|Start to start, **without** titles|243|0|56 / 58 / 58|28 / 29 / 29|

Zero means no information from that bound. The last row draws **any 243 of these same 359**, not the author's later comparison layer or an observed 243-item list. With titles, the corresponding start-to-start bound gives no restriction even at 330. Graph deletions are not manual corrections, scribal errors, or counts of missing lines.

## Proof

For a selected independent subset of the bad-pair graph, assign the letter at depth j to each shared source-edge prefix g of length j. Among members in the subset for which the observed prefix reaches j, all jth symbols are identical: each pair shares g, and the graph has no edge on the subset. If no member reaches j, choose a sentinel there. Descendant groups never require a later symbol in that case. As a result, inherited node words extend one letter at a time; each node word is an actual observed option cut short, or a longest known option on the inherited path padded by the fixed sentinel. If an empty subtree needs a completion, follow any representative descendant of the inherited prefix; it contributes zero selected items. Here the possible padded path may come from a different descendant of the last ancestor with observations reaching that depth. The root always exists. Individual item spellings may contradict each other arbitrarily outside shared prefixes. This is not a cipher key.
The C125 Q bound B permits these choices. For each reservation threshold j, omit all assigned rows reserved by the old analysis (their count cannot exceed its global reserve). Every nonreserved selected member of node g has a distinct compatible row available to it, since Q uses an interval of exactly one row with a free continuation, not the length restriction in F. For every length threshold at g the shorter entries cost at most their number, longer ones have at most the number of such rows, so A(g,t) is an upper bound. The disjoint tree groups then obey the B inequality even after ignoring competition for rows. Add reservation back once, minimize over the old j. Thus the largest independent set has size at most β1 (or β0 when no shifts). Deleting the at most s shifted items also bounds this size by β0+s.
Let a=min(ceiling,n). At least n−a vertices are needed to meet every bad pair. Endpoints of any maximal matching are a cover, so every assignment has a collection of at least ceil((n−a)/2) disjoint bad pairs. Removing any maximal independent set from an n-vertex graph with independence ≤a accounts for at least n−a edges to the remaining vertices when n>a. Iteration gives sum_{j≥1} max(n−ja,0), attained for a balanced union of `a` disjoint cliques as a graph-only bound, not a row assignment. A clique of n−a+1 with isolated vertices shows the separate matching bound is also sharp on arbitrary graphs. Bounds are after any given s choices not common identities under all possible choices.

## Files and reproduction

In this directory with the checked C125 sibling, no network:

```sh
sha256sum -c SHA256SUMS
node check.cjs --toys
node check.cjs --full
```

The check paths ran in a V8 harness with in-memory files. They test all 33,867 simple graphs on one through six indexed vertices, along with small prefix, placeholder, cutoff and shift cases. The full path verifies the C125 ledger, recomputes each threshold minimum and verifies all new bounds. It does not reread the manuscript. The single JSON array in expected.jsonl has one row per W0/W1, version, source edge and row edge. Fields are key, depth, two Q upper bounds, then blocks for n=243,330,359. Each block contains n, the results for s=0,1,n and a SHA-256 over the full s=0..n compact array with final LF. Each result lists the untruncated ceiling, removal lower bound, disjoint-pair lower bound and total conflicting-pair lower bound. No character strings, row identifiers or textual assignments appear.

Both independent calculations read the same aggregate inputs. All 24 input pairs and all 72 size blocks matched, including the digests for intermediate shift budgets. The independent bound for total pairs used the complement graph; the primary argument above counts edges directly. The number of removed entries and disjoint conflicts need not be simultaneous optima on the same unrestricted graph. Neither procedure identified an alignment.
