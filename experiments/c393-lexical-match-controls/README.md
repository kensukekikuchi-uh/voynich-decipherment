# C393: are the four short entries unusually easy to fit?

The 4,121 exact comparison matches found for the four f75r entries in C385 are not unusual among the seeded samples of ordinary-word controls that match their lengths and within-word repeated-letter shapes. This is a descriptive chance-match calibration, not evidence for or against a specific meaning.

## Fixed inputs and matching

Run `node replay.cjs F75R MACER_JSON` with the [historical f75r text](https://voynich.nu/q13/f075r_tr.txt) and the [pinned Macer edition](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer_complete.json) used in C385. The program verifies both and prints aggregates only.

Use the same four ascending numbered one-word L entries fully shared by H and V as in C385. Ordinary controls are distinct P types from strictly dot-bounded words in the same numbered row of both H and V, allowing only synchronization padding removal. Do not use any of the four L spellings as a control. For each of the four slots match its own length and sorted nonzero letter frequencies, not the four-slot letter structure. If several slots have the same shape, draw combinations of different words and put their ASCII-ordered spellings back into the slots. Target comparisons use ordered distinct reference spellings, preserving the same fixed injection and arbitrary order only inside each word as in C385.

There are 6,072 control combinations, of which 1,703 additionally match the observed L quartet's total number of active characters. Independently draw 1,024 from each finite set, without replacement within each sample, with the fixed seeds in the replay. The two samples share 175 combinations and are not independent evidence. Searches are complete at every dictionary size, below the fixed ten-million branch-visit limit per evaluated query. No relative result is reported for an arm with incomplete searches. The broadest dictionary is the primary comparison; smaller nested prefixes check sensitivity to vocabulary size.

## Count of compatible lists in the primary dictionary of 1,216 distinct types

| Source | Exact fit count or control median | Below 4,121 | Equal | Above |
| --- | ---: | ---: | ---: | ---: |
| Four observed L words | 4,121 | | | |
| Length and repeated-letter shape only | 2,388 | 673 | 0 | 351 |
| Also match total active characters | 3,225 | 613 | 1 | 410 |

The main sample spans 10–51,660 matches; the active-character comparison spans 45–24,818. A control above the observed count has more compatible lexical choices, not a better historical reading. Do not treat the rank as a p value: these are selected editorial records, finite sampled control pools, and a separate text without verified manuscript pairings. Matching the full four-slot incidence in control selection would make counts equal by construction and is not the design here.

The output contains no raw page text, vocabulary list, coordinates, or letter map. Each `byScale` row reports minimum, lower quartile, lower median, upper quartile, maximum, zeros, below, equal, and above the observed count at that dictionary size, in order 76, 152, 304, 608, 1216.
