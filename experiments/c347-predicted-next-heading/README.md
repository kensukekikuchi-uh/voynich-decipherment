# C347–C349: locating known headings is easier than predicting the next one

**With four clean prefix headings, all 45 selected locations can be found uniquely, but only four of the 45 following headings can be fully predicted.** This is a known Latin edition with artificial, consistent writing changes and no noise. It demonstrates why a uniquely aligned section should not be called deciphered.

## A real reference, a planted comparison

Read the 77 indexed chapter names of the same [pinned Macer digital edition](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer_complete.json), with the same normalized one-word headings as C346. For a controlled test, rename ASCII letters by one fixed nonidentity alphabet permutation and reverse the letters in each test word. The solver cannot use the inverse; word order across headings is preserved. The task asks what a fixed set of *known reference words* can determine, not whether this is how the Voynich was composed.

For each test prefix, search all candidate consecutive prefixes of the required length that have a next word in the reference. A prefix matches under global injective relabeling and arbitrary rearrangement within each heading exactly when the multiset of its per-character word-count vectors matches. A uniquely selected prefix lets us pair a letter only if its vector corresponds to a single character on **both** sides of the training comparison. Where several letters have the same vector, none is guessed. Freeze the candidate and these forced assignments before viewing the next encoded heading, and compare only inferred letters with the *bag* of its actual next reference word. Do not use a dictionary to fill missing letters or pick among tied reference prefixes. The experiment also measures an oracle that is simply given the correct prefix location, to separate retrieval from incomplete letter information.

## Find the place, then actually predict (C347/C348)

Across all possible starts at each prefix length, one known name uniquely locates 11 of 76, while two names locate 73 of 75. Their next-word bags are fully predicted in **0** and **1** cases respectively. Three and four names locate all 74 and 73 prefixes respectively but fully predict just 2 and 4 next words. Those denominators shift because each true query needs a following word, so use a separate common-target comparison:

| Prior names supplied | Unique reference prefix, out of the same 45 | Next heading bag fully predicted | Held letter positions fixed, of 325 |
| --- | ---: | ---: | ---: |
| 1 | 8 | 0 | 5 |
| 2 | 44 | 1 | 58 |
| 4 | 45 | 4 | 188 |
| 8 | 45 | 20 | 277 |
| 16 | 45 | 36 | 316 |
| 32 | 45 | 41 | 321 |

The last column counts forced positions only where a prefix was uniquely selected. Correct full predictions equal full coverage in this noiseless known-permutation condition. Under the known-location oracle, letters already forced at any shorter prefix remain forced when more preceding words are added. The four incompletely predicted cases at the largest prefix length each still contain a position whose letter had not occurred in its prefix. These 45 targets are the same across the rows and remain in one edition.

## Pick four informative anchors instead of four recent ones (C349)

Take the same 45 following names. Give the solver true alignment between historical reference and synthetic written names for any four out of the preceding 32 indexed titles, so this is an **oracle-anchor** control with no location guessing. Greedily select four before unblinding the next word: at each step maximize the number of observed letters individually identifiable from the selected plaintext vectors; break ties by more observed letters, then the earliest index in the pool. Learn the letter mapping only from those selected pairs.

Compared with taking the nearest four true anchors, this raises the number of fully predicted next-name bags from **4 to 9 of 45**, and forced character positions from **188 to 262 of 325**. By target, forced coverage improves in 33, ties in 10 and worsens in 2. Better designed anchors help, but four letter-rich anchors still leave many next words unpredicted. Actual Voynich anchors would first need independently justified reference wording and attached written loci; neither similarity of an illustration nor a fixed word count supplies those pairs.

## Offline reproduction

With Node.js 18+, Bash and sha256sum:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
node replay.cjs "$MACER_JSON" | diff - expected.jsonl
```

The replay requires the exact pre-verified 127299-byte source and emits no names or candidate mappings. In C347/C348 score arrays are [tested, fully mapped token, exact bag, forced positions, correct forced positions, ambiguous positions, unseen positions, partially mapped tokens]. Unambiguous queries and known-location oracle totals are kept separate. C349 arrays are [fully mapped, exact bag, forced, ambiguous, unseen], and comparison [more forced positions, same, fewer]. The wrapper ran through in-memory input/hash/stdout adapters. These are simulated relabeling results on known Latin metadata, not a field experiment on manuscript grammar, sound, or independently solved unknown words.
