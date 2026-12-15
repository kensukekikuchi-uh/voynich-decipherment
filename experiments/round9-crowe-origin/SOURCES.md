# Sources, file preparation and reproducibility


- Fletcher Crowe, “The Voynich Manuscript: Decoded,” *Journal of Historical Archaeology and Anthropological Sciences*, 7(3), 94–131 (2022), [DOI](https://doi.org/10.15406/jhaas.2022.07.00262); [reference PDF copy on ResearchGate](https://www.researchgate.net/publication/368991190_The_Voynich_Manuscript_Decoded/fulltext/640338ca574950594563d3e8/The-Voynich-Manuscript-Decoded.pdf). DOI destination and publisher endpoints returned 404 on this attempt, so the test applies to that PDF, not necessarily another edition. This is not evidence of a notice of retraction. Name the 38-page PDF `sec0`, SHA-256 40e0ef441dc5221d58fd3822c27b7c17fe572bce235578f44ebaa5ce26fa7827. Test figures are on printed pp. 95, 96 and 98. No article copy required to rerun audit.py.
- [Yale, Beinecke Rare Book and Manuscript Library MS 408](https://collections.library.yale.edu/catalog/2002046), [1006200, f70v2](https://collections.library.yale.edu/iiif/2/1006200/full/full/0/default.jpg), [1006205, f72v1](https://collections.library.yale.edu/iiif/2/1006205/full/full/0/default.jpg), save by native ID with .jpg. Original dimensions 3945×3772 and 2979×3712. Local crop coordinates start from the top-left. Plot on f70v2, 1200×1200 at x1384 y1166. Points on f72v1 use figure 13 displayed at twice native PDF image width, Yale crop x260 y400 width2700 height2100 displayed at 40%; conversion details in points.json.
- [IVTFF ZL 3b, Takahashi IT 2a](https://www.voynich.nu/transcr.html), hashes asserted by audit.py. Both are evidence of published transcriptions, not statistically independent tests of a medieval writer's intended units. EVA strings are not Latin transliterations here. Only each ring's ordinary Lz rows counted. In the outer ring's marked ZL strings, a whole bracket, brace or question mark is allowed to match anything as an explicit permissive sensitivity. No such marks on the ten inner labels.
- [Voynich Explorer 1.3.1, f72v1 positional data](https://simoneresearch.com/research/voynich/explorer/data/v1/folio/f72v1.json), SHA-256 9001f4de05160f80705a549d99ec2dbc695ea14eca6cda36ae65da76de64ac00; only the locus boxes are used, not proposed label-association scores. As in [earlier spatial study](../round4-zodiac-layers/sources.json), `boxes.json` consists of this mapping of lines from that snapshot: `{id.split('.')[1]: box for id,ty,_,box,*rest in source['lines'] if ty=='L'}`. These coordinates are approximate, especially on circular text. Their independence is from the Crowe word-identity match, not independent human authentication.
- Supplemental visual positive only: [Bodleian Library MS. Marsh 144](https://digital.bodleian.ox.ac.uk/objects/c1caa84c-f6d2-483f-9eb4-2439cccdc801/#0a220cab-b5a1-4d83-bbed-78a28383f1a1), [p.305](https://iiif.bodleian.ox.ac.uk/iiif/image/0a220cab-b5a1-4d83-bbed-78a28383f1a1/full/1250,/0/default.jpg), sha256 50bc9c13fc8685bd5bd780867f82d6052982dc3a98b0056781efba5c34be533b, provided by © Bodleian Libraries, University of Oxford under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). No source image redistributed here. `ox1` denotes the [Bodleian manifest](https://iiif.bodleian.ox.ac.uk/iiif/manifest/c1caa84c-f6d2-483f-9eb4-2439cccdc801.json). The written page number, not the final digits of a Wikimedia filename, identifies the page. We do not infer whether the date written in the colophon is the date of this drawing.

## Reconstruct chart packets and compare hashes

In a copy of this folder with the three specified original files, and optionally the Bodleian manifest, use Poppler pdfimages 25.03.0, Python 3.12, Pillow 13.0, system DejaVuSansMono and NumPy 2.3.5. The full article and photographs are not copied into this directory. These checks create local crops; they do not perform image recognition. Different font, libjpeg, or PNG versions may change output hash.

```
pdfimages -png -f 2 -l 3 sec0 diag
pdfimages -png -f 5 -l 5 sec0 libra
python3 -B packet.py
python3 -B native.py
sha256sum -c LOCK.sha256
sha256sum -c GEOMETRY.sha256
sha256sum -c images.sha256
python3 -B audit.py
python3 -B positive.py
python3 -B corollary.py
```

`packet.py` composites the embedded source image and transparency mask, masks protruding answer text wherever practical, preserves overlaps with the tall shapes in the chart, and shuffles the 18 cells using fixed seed 191270. Chart readers saw magnifications only. A few fragments of headings remained; the names, positions and proposed pronunciations were not given. `native.py` uses seed 621907 and makes a deterministic crop, rotation, contrast and resize, not a learned model. Answer files are the fixed reader inputs; replicating the calculation does not reproduce a separate reader’s judgement. `LOCK.sha256` and `GEOMETRY.sha256` include external evidence hashes, while `SHA256SUMS` contains only files delivered here.

To inspect the geometry residuals, compare results.json → geometry and slots. Label-to-ordinal assignments are global, without reversal or skipped labels. Their sensitivity tests concern leave-one-landmark-out placement, not transcription or proof that every nymph necessarily “owns” the label. No statistical significance is inferred from within-figure transcriptions. See [reviews.md](reviews.md) for the line traces and uncertain alternate readings.
