# Reproduction notes

This is a finite replication and sensitivity study, not a translation or an
independent linguistic endorsement. Only the cited short forms and numeric
facts required to check claims are recorded. No scans or articles redistributed.
SHA-256 lists of all 32 sources and all source locators: SOURCES.json.
Inputs inspected locally: 27 computational sources plus 5 contextual
pages, including the author's project index. The exact article URLs are
given instead of attributing OCR flow across columns to the author.
Read claims in the article body rather than generated web summaries.
Stefan Trost Media's Latin letter page at
https://www.sttmedia.com/characterfrequency-latin is the reference identified
by Shrivastava, § references 13–14, not a raw table to be copied. The one
documentary #13 rank difference against Hu was isolated. No outside code was
executed. Raw sources that are not UTF-8 remain byte-pinned.

## Local use
Test environment: Python 3.12.16 with assertions on, Pillow 13.0.0 with
DejaVuSans.ttf, Poppler pdftotext 25.03.0, curl. File bytes of regenerated
mask sheets can change with JPEG libraries and fonts. Exact hashes, native
dimensions and query boxes are kept. Tests do not modify input text files.
Use a fresh copy of this directory on a POSIX system with a temporary
directory supporting symlinks. From this directory:

```
sha256sum -c SHA256SUMS
for f in LOCK ILOCK RLOCK C0 C1 ULOCK U2 OM; do sha256sum -c "$f" || exit 1; done
# Next command contacts the listed public archives and writes only in ./inputs
# if all source environment variables below are unset.
python3 -B inputs39.py --fetch
python3 -B replay.py
```

A credential-free local cache is equally usable. Export absolute paths:
VM_ASC for a39_gc.txt, a39_ho.html, a39_ttc.xml, a39_href.pdf;
VM_LATIN for GC2a-n.txt, IT2a-n.txt, ZL3b-n.txt;
VOY_MARG_DATA for m26alc.zip;
M39 for glyph.zip and Yale originals named by OID with suffix .jpg.
Unset variables default to ./inputs. inputs39.py alone only checks the hashes.
The optional --authors switch includes the five webpage wrappers; changing
banners/HTML can prevent their exact checksums from matching. They are
not needed to reproduce any computed count. Direct retrieval may depend
on archive availability and local permissions. Never substitute other
bytes or newer transcriptions silently. Retrieval via --fetch is fail-closed;
changed or unavailable bytes should instead be noted for separate treatment.

## Sequence and caveats

* PLAN.md and LOCK predate scoring the 39 hypotheses. rank39.py counts
  every labeled v101 row, does not blindly count locator bytes as text,
  and enumerates comma choices exactly in hard fragments. A full token
  cannot cross a permanent separator; minima and maxima of counts over
  disjoint fragments therefore add. The 25-symbol cutoff comes from the
  2021 text. The 24-symbol comparison diagnoses a different alphabet size,
  not a second confirmation. Initial additional whole-form and negative-4
  count diagnostics do not imply any previously undocumented segmentation.
  Backup notes on the independent DP recomputation: READERS.md.
* verify39.py checks selected Latin ranks directly on Hu's separate
  Latin-side table, and exact IVTFF positions on unamended P0 rows. Each
  comma, dot and figure break separates words. Mixed or unmatched glyphs
  remain; markers are not confidence estimates. Numeric P0 locators
  differ at f1r and split indices at f44v.6 and f52r.1, which are tabulated
  in cross.json; no added correspondence is used to correct outcomes.
  Raw v101 f1r.7 is the corresponding adapted f1r.8 by the focused word.
* latin39.py strips TEI note/sic and takes corr on choice, joins explicit
  non-breaking line continuations, reads five liber units separately,
  and scores Horace's verse lines only. Tokens are Unicode-letter runs
  after NFKC/casefold, no u/v merger. Equal ranks are intervals, not broken
  in favor of a target. In the known-answer test encoded glyph labels
  are indivisible (even for escaped non-ASCII singletons). rank-only,
  reference-transfer and same-text controls are distinct.
* ILLUSTRATION.md and ILOCK predate this trial's first primary-source views.
  mask39.py (initial, unused): an assertion that all neighboring numbers
  are consecutive failed outside the two calibration lines, as the map
  lacks some neighbors at f4r, f13r. RLOCK / maskrun.py changes how target
  IDs are indexed on those lines, leaves the consecutiveness assertion on
  f5v.5, f9r.5 and never manufactures missing coordinates. No votes from the
  earlier aborted script. The extra q form on f13r.6 is a provenance check
  only. Full-resolution deterministic box crops and hashes in locations.json.
* CONTACT.md / C0 predate unmasks and trial judgments. The target universe
  was chosen using ranks and observed transcript coordinates, not the trial
  photographs. contact.py does not download unless explicitly given 'fetch'.
  rows.json indexes only actually present boxes sorted by x, so #6 on
  f52r.1 is Allen's w7, ZL (comma split) w8. plates.py / C1, plates.json
  regenerate the five photographic sheets; the two initial examples had
  already served as calibration, and are not counted twice. votes.json
  is sparse (all omitted entries = no nominations). score39.py expands
  the integer product of (available minus selected) + selected*x over
  rows; count every coefficient at or above the observed number of hits.
  This is a slot comparison, not the distribution of meaning under a
  null manuscript. After unmasking, positional.py / caution.json disclose
  the nested x ranges and single-eligible-slot break confound, not a
  retuned test. Note a wording nuance: the extra exclusion concerns the
  four specified faces (f13r is excluded, f13v retained), not all four
  physical sheets. First occasion per physical leaf is by file order
  within the eligible remainder. Uncertainty was not silently overruled.
* UPADHYAY.md / ULOCK, then VARIANT.md / U2 preserve why p itself is
  missing from the Hu extraction and why the secondary PIRE test is kept
  separate. comparison.json token indices refer to the local page subset
  (named locator + token number); not whole-file row numbers. ocular39.py
  / OM is a post-hoc test of the nearest single-edit form. The 11 decoys
  are selected among position 3 wordboxes on f5r with matching EVA
  metadata and ordered by deterministic hashes, not linguistic fit.
* Staged outputs include all row-level diagnostic arrays and source URLs,
  not full public texts. replay.py verifies inputs, recomputes each stage
  into a private temporary directory, and compares the JSON bytes, including
  generated-plate hashes. It cannot redo independent visual judgments.
  No lock hash is a trusted timestamp; they record the order of work.

Source photographs: Yale University Library, Beinecke Rare Book and Manuscript
Library, MS 408, https://collections.library.yale.edu/catalog/2002046 .
Coordinates derived and subset from Ryan Allen's
[Voynich glyph map](https://ryanallen.com/voynich/glyph-map.html)
([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); contributors
nablator, christopear, Shlomo1, EMZS, powder9; upstream word positions
Voynichese Project, Apache 2.0). Changes: filtering, automatic boxes,
coordinate order, locus alignment, temporary masking, and tabulation.
The computed boxes are not independent paleographic labels or a new
transcription. No conclusions about pharmacology are being drawn.
