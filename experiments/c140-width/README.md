# C140-W | How many of the eight equalities force long spellings?

**Seven pairs fit even under a cap of eight letters per non-marker position. A single conflict between two required pairs forces the 40-letter cap when all eight are enforced.** This holds for ZL, IT and RF. It qualifies, rather than replaces, [C139-J](../c139-joint/README.md).

Use the same two posted examples, chosen marker spans, eight candidate cross-item spelling links and strict coverage constraints as C139-J. Here, retaining a pair requires exactly the same nonempty letter string on both sides. Removing it frees both occurrences independently without skipping either. The cap applies to every non-marker position in both items. We do **not** constrain the numbers of boundary changes or intact words in this diagnostic. Ignoring comma breaks changes neither the letter stream nor the marker and slot constraints, so each transcription is reported once.

## Results

All three 256-entry width tables agree, including the order of the subsets. There is one way to keep seven links at cap 8 and two ways at cap 12. No pair on its own forces a high cap.

|Maximum length|Feasible subsets out of 256|Most links retained|Subsets with that many links|Sizes of minimal obstructions|
|---:|---:|---:|---:|---|
|8|188|7|1|2 and 5|
|12|192|7|2|2|
|39|192|7|2|2|
|40|256|8|1|none|

The one obstructing combination at cap 12 consists of two links. All 64 supersets of that combination require cap 40. Dropping either link suffices at cap 12. This does not establish which link, if any, should be dropped.

With all eight links, spellings at linked positions can be kept at 39 or less if free positions may use 40. The reverse is impossible. At the optimal cap of 40, at least one **unlinked** non-marker position therefore needs 40 letters. This concerns a constructed partition of two previously selected passages. It does not identify a real 40-letter word, a transcription error, a language or a meaning.

## Verification and replay

We first reproduced both C139-J lines. Feasibility for each subset follows by retaining only its required pairs as linked vertices; removed vertices become free slots of the same capacity as other non-marker slots. Subset inclusion bounds the minimum cap from below; the C139-J joint witness bounds every subset from above. Search checks the first feasible cap and impossibility immediately below it, with the length bound of 8 and the full witness of 40 as endpoints. For the two mixed-cap checks, the search counts remaining linked and free capacity separately on both sides of every newly placed substring. Before opening results, an independent implementation also froze the full digest and summaries. Both implementations agree.

From this directory, Python 3.10+:
- `python3 -I -B equality_drop.py --toys` checks 4,920 small cases against direct enumeration.
- `python3 -I -B equality_drop.py --aggregates` checks the digests and summary identities.
- `python3 -I -B equality_drop.py IVTFF_DIR ROOSTER_HAN_FILE BEE_HAN_FILE` replays from authorized inputs per C139-J and the sibling scripts. No downloads or writes. The in-memory study and the local-file adapter are distinct; the latter has not been run against redistributed source texts.

The first JSON line records the two C139-J commitments. Each second-line record contains: the digest of all minimum caps in subset-mask order (bit order follows occurrence in the rooster passage); nine rows by number of links [subset count, minimum, maximum, feasible at 12]; summaries for caps 8, 12, 39 [feasible count, maximum links, ways to reach that maximum, common links among maximum subsets, links absent from all maximum subsets, counts of minimal obstructions by size, common links among obstructions]; and existence flags for [free cap 40 / linked 39, free cap 39 / linked 40]. No original text, alignments, site-specific solutions or private auxiliary inputs are included.
