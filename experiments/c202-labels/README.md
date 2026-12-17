# C202-L | Can we expect a drawing's label to recur in the text?

**A reported 9.9% same-page exact match rate is not a general label-to-text dictionary.** The comparator was 8.8%. Permitting a difference of up to one sign raised *both* rates substantially. A separate report of shared labels compares two sets of drawings, not labels against prose.

## Within the same page

[Project Zero1, Voynich Statistical Tests, section 17](https://project-zero1.com/voynich/en.html) reports 849 label words of at least three glyphs on 45 pages with both labels and running text, drawn from the astronomical, biological and pharmaceutical sections. We do not read 849 as the number of distinct spellings.

|Rule|Same page|Reported comparison|Difference of printed rates|Reported p|
|---|---:|---:|---:|---:|
|Identical word|9.9%|8.8%|+1.1 percentage points|0.08|
|Within one glyph|40.0%|37.4%|+2.6 percentage points|0.03|

For the exact comparison the other page is in the same section. The second comparison is described as chance. The author also reports page preference among ordinary words in running text and does not infer a special link for the labels. We did not reproduce the resampling, weights, precise edit rule or p values. These are not tests pairing a particular small drawing with a different herbal illustration, as in [C200](../c200-herbal/).

**Why we do not report raw counts.** Assume for illustration that every percentage is a simple integer count out of 849, rounded to the nearest 0.1 percentage point. The first row would permit only 84 and 75; the second, 340 and **no integer** for 37.4%. The two adjacent rates, 317/849 and 318/849, round to 37.3% and 37.5%. The rates need not all be unweighted raw fractions with a common denominator. This is not evidence of an error by the author.

## Across the entire text, or across sets of labels?

[René Zandbergen, Some special properties of labels](https://www.voynich.nu/extra/labels.html), definitions, frequency discussion, overlap and notes 6–7:

* A label occurring once **among labels** can occur repeatedly in the text. The author states that many label words do occur in running text; [his label word model](https://www.voynich.nu/wmod/s-d_labels.html) also distinguishes the two groups. No precise probability of recurrence anywhere in the text follows from this statement. A model-specific division of a word into blocks does not give an exact word match.
* The analysis counts a multiple-word label as a single label and ignores uncertain spaces. The pharmaceutical set includes vessels as well as plant drawings. The two label sets are not interchangeable with the sample of 849 above.
* The comparison of zodiac and pharmaceutical labels reports **13 shared types**. Seven occur once on each side; three occur once on only one side. Combining the two lists therefore removes 17 singleton occurrences: 238 + 207 − 2×7 − 3 = 428, consistent with the reported merged count. These are shared types **between sets of labels**, not 13 textual identifications.
* The pharmaceutical discussion uses 234 and note 6 flags an error in the earlier 233 and combined total. The overlap paragraph still gives 299 + 233 = 532, with 469 distinct types. Substituting 234 would give 533 arithmetically; we have not established what the corrected combined data or type counts would be.

## Verification

At least two independent readings of the specified prose support each retained source claim (17 December 2026). We did not inspect images, individual examples, transcriptions or data tables to recalculate the research. Neither source here supplies a verified rate for recovering a name by splitting or joining the label. We assign no botanical identity, text meaning or individual reading.

From this directory offline, using modern Node:

    node check.cjs

Checked in V8 with in-memory file input. This verifies the recorded arithmetic, not the reports themselves. The three JSON lines are [rule, same-page and comparison rates in tenths of a percentage point, published p in hundredths, gap in tenths] rows; [pages, label words, conditional counts in row-major order]; [zodiac, pharmaceutical, earlier pharmaceutical, printed total, printed types, shared types, zodiac singletons, pharmaceutical singletons, shared singleton on both, shared singleton on one, combined singletons]. Protocol fingerprint: c026aaa1f78498735c02f49ca4cd663bce60e9e6a153e73723cf1388ac8e8ad1.
