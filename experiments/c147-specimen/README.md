# C147-D | Pinning a known self-citation output

This checks **which reference specimen** was counted. It does not compare the unknown manuscript with the specimen or infer a generation process from a resemblance.

Torsten Timm and Andreas Schinner, [A possible generating algorithm of the Voynich manuscript](https://doi.org/10.1080/01611194.2019.1596999); Timm's [repository, section 2.2](https://github.com/TorstenTimm/SelfCitationTextgenerator#22-analyzed-text) links a [generated text](https://github.com/TorstenTimm/SelfCitationTextgenerator/blob/master/graphs/GeneratedText/generated_text.txt). The author supplies the specimen, not an operation log linking tokens to their actual parents. Its relation to manuscript examples and to the study's design makes it a calibration source, not an independent manuscript.

The linked TXT matched the prior C08-LK SHA-256 exactly. Its 1,235 lines consist of 35 comments and 1,200 nonempty word lines. The fixed letter-run extraction returned 10,832 tokens and **2,228 distinct strings**. Do not substitute the README's 2,229 graph nodes or assume the one-unit difference identifies a mistake; the graph-input pipeline is not audited here. No newly executed generator, original source line, image or token is provided. No separate reuse authorization is inferred from the repository's [MIT license](https://github.com/TorstenTimm/SelfCitationTextgenerator/blob/master/LICENSE).

## Version controls

The [v1.0.1 tag](https://github.com/TorstenTimm/SelfCitationTextgenerator/releases/tag/v1.0.1) was separately checked at the file-list level. At commit `9e98c9122a0f490905e8b66f3911fc7ce095fd26`, a different name, `executable/generate/vms_generated.txt`, has the **same size** but a different Git blob ID (`8caf9f97ac82dd583138e7bb9c9a771d3a04dfb6` vs `31b5f847097d6c31e210d1ebc23ea9878f456607` computed from the linked TXT). The tagged file's contents were not fetched. A master listing check stopped, so the current TXT is pinned by content rather than a dated master commit. The published TXT itself and the directory listing are distinct resources.

## Checks and limitations

The primary program hashed and counted the actual source. A second implementation checked the frozen aggregate manifest and histograms only, **not** the file bytes. No chronological or manuscript outcome is reported. Follow-up C148-D stopped before a scored comparison.

Use `python -I -B receipt.py` for aggregate integrity checks. To replay the primary extraction, append the path to your own original TXT in UTF-8. The script does not download or write files. It skips lines beginning with # after left trim, normalizes NFKD, drops nonzero Unicode combining classes, lowercases, and extracts ASCII a-z runs. Array signatures use compact sorted-key ASCII JSON plus final LF. The first record is [bytes, SHA-256, tokens, distinct, flat digest, row-list digest]. In the second record, the first array repeats the first record. Its supplement contains [bytes, SHA-256 and SHA-1 over the Git blob framing, lines, classes, consecutive word-run length counts, row-size histogram, normalization checks, tokens, distinct, flat and row digests, row-class digest].
