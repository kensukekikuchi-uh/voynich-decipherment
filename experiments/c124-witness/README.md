# C124-H/J | Count the printed layer before evaluating a proposed source

**The large reversed print has 85 frames including the heading, not 72.** Two independent readers obtained the same 13 bands, eight occurrences of the single marker 主, no adjacent 主治, and nine gap lengths. A specific sequence of omissions reproduces two public sets of target **lengths**. This is a measurement of one known printed witness, not evidence that any Voynich passage encodes those words.

## Witness and counting

[National Library of China, rare book 09374, fascicle 17, scan and public-domain statement](https://commons.wikimedia.org/wiki/File:NLC892-412004000785-401957_%E9%87%8D%E4%BF%AE%E6%94%BF%E5%92%8C%E7%B6%93%E5%8F%B2%E8%AD%89%E9%A1%9E%E5%82%99%E7%94%A8%E6%9C%AC%E8%8D%89_%E4%B8%89%E5%8D%81%E5%8D%B7_%E5%B9%B3%E9%99%BD%E5%BC%B5%E5%AD%98%E6%83%A0%E6%99%A6%E6%98%8E%E8%BB%92%E8%92%99%E5%8F%A4%E5%AE%9A%E5%AE%97%E5%9B%9B%E5%B9%B4%E5%88%BB%E6%9C%AC_%E7%AC%AC17%E5%86%8A.pdf), 張存惠 revision, 1249, 重修政和經史證類備用本草, scroll 19, 禽上, 丹雄雞. Use the file with 16,444,076 bytes and SHA-256 `0db0144b89b2c9c01563efef0979b39137666dd933117c06563d508de661f53b`. It has 44 PDF pages. No source image or transcription is distributed.

Use **one-based PDF** pages, right half first, columns right to left, top down. Page 17 and the right of 18 are earlier material. Scroll 19 starts on 18 left; the contents on 19 are a cross-check, not the counted entry. Start on 20 right after the illustration. Exclude the black illustration label and the classification. The first three large white characters on black are the heading. Count large white-on-black character frames, one each, retaining internal names and legible-size but uncertain nonmarkers. Ignore punctuation, line rules, small notes, ordinary black type and running headers. Separate bands where black text intervenes, not just because of a new column. Measure gaps on concatenated white text, excluding the markers themselves.

The first readers independently stopped at the preset limit (page 22), **without** declaring the end. A separately locked extension followed the text until a new, three-character black heading confirmed by the contents on the last column of 25 right. Pages 22 through that boundary add no qualifying frames. The two readers did not see each other's readings or the desired gap profile in advance. They saw the target name and the counting rule. One and three nonmarker identities respectively were uncertain, not the counts. A separate, interrupted inspection by the coordinator does not count as a third reading.

| White body, excluding heading | Band lengths | Subtotal |
|---|---|---:|
| 20 right | 4, 16, 7 | 27 |
| 20 left | 4, 4, 4 | 12 |
| 21 right | 5, 3, 2, 7, 6 | 23 |
| 21 left | 15, 5 | 20 |

The title and the first four letters of the body share the same background. No counted 主 is immediately followed by a black 治 either. The six-frame gate phrase in the second internal gap is ordinary black type: **subtracting it again would be an error**. Both readers saw two large unparenthesized white frames for the women qualifier immediately after the first marker. After the last marker, two terminal qualifiers are represented here by two white characters and the five-character last white band; the exact form of one glyph in that last band is uncertain. Treat these as physical counts rather than an identity claim about another edition.

## Post-reading comparison, not a blind prediction

| Rule | Gaps before, between and after the eight markers | Length including markers |
|---|---|---:|
| Counted body | 4,23,3,3,7,4,8,5,17 | 82 |
| Add heading | 7,23,3,3,7,4,8,5,17 | 85 |
| Retain heading, omit four descriptive frames and the terminal 2 + 5 | 3,23,3,3,7,4,8,5,10 | 74 |
| Also omit the two frames immediately after the first marker | 3,21,3,3,7,4,8,5,10 | 72 |

The penultimate profile multiplied by five reproduces **all nine expected**, not observed, values in [Stolfi, 9 June 2026, #566](https://www.voynich.ninja/showthread.php?mode=threaded&pid=85461&tid=4746). The last profile reproduces all nine Han gaps counted in [his 8 September 2026, #834](https://voynich.ninja/thread-4746-page-84.html). The two-frame change was explicitly entertained on [13 June, #591](https://www.voynich.ninja/thread-4746-post-85879.html). Compare the change in source hypothesis on [22 May, #530](https://www.voynich.ninja/showthread.php?mode=threaded&pid=84608&tid=4746) and the omitted heading field discussed on [#846](https://www.voynich.ninja/showthread.php?mode=threaded&pid=91043&tid=4746). Neither the identity of the author's exact exemplar nor the historical justification for the exclusions follows. Do not merge these targets with the earlier 330-paragraph test. No proportional fit to a manuscript transcription is assessed here.

## Replay and provenance

```sh
sha256sum -c SHA256SUMS
python -B layers.py --aggregates
python -B layers.py LOCAL_PDF
```

The first Python command verifies the numeric evidence, not the glyph readings. The second additionally checks file identity and pagination using PyMuPDF (1.26.6 in the inspections). Repeat the manual counts separately. The aggregate path was tested in memory.

Expected compact JSONL: the first two lines each give the initial and extension record digests, [title, 13 body bands], [body total, marker count, adjacent pair count, across-black pairs, followed by black second character], nine body gaps, [front, women qualifier, parentheses, gate, white in gate, two-letter qualifier, final band, further bands], uncertain nonmarker count. The last line gives the June expected-letter lengths and the September Han gap lengths. These are not three independent attestations.

Initial rule digest `58df18dcbcf0c8dfe17f480581c9e2a432009e0bf7fc58a65e808894134809ed`, scope extension `0b2a060f13191aeeb9a5affd8a6e258d7f38f7d1e03fa3673f872f0acb944c55`. The shape comparison is exploratory and does not adjudicate other textual layers, readings or languages.
