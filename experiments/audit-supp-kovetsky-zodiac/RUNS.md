# Read-only reproduction record

Linux, Python 3.12.16. Run from the audit package with PROJECT set to the project folder containing the frozen round folders, KOV to the raw folder satisfying Kovetsky's INPUT.sha256, YALE to the f114r/f105r native file folder, and DEGREES to the folder of exact public source files listed in the Zodiac sources.tsv. No network access is required when the pinned originals are present. No untrusted third-party research code was executed. Original local experiment scripts were read and reproduced after verifying their package manifests. Temporary output only.

    sha256sum -c SHA256SUMS
    python3 -B recheck.py "$PROJECT" "$KOV" | cmp - rechecks.json
    T=$(mktemp -d)
    (set -o pipefail
      cd "$PROJECT/round29-kovetsky"
      sha256sum -c SHA256SUMS
      sha256sum -c LOCK
      export VM_KOV="$KOV" VM_YALE="$YALE"
      python3 -B literal.py | cmp - literal.json
      python3 -B slots.py | cmp - slots.json
      python3 -B crops.py "$T/kov-crops" | cmp - crops.json
    )
    (set -o pipefail
      cd "$PROJECT/round41-zodiac-degrees"
      sha256sum -c SHA256SUMS
      for lock in PLAN-LOCK SOURCE-LOCK TAURUS-LOCK TAURUS-VIEW-LOCK; do sha256sum -c "$lock"; done
      python3 -B score.py --verify-originals "$DEGREES" --locations "$T/positions.tsv" | cmp - result.json
      cmp "$T/positions.tsv" locations.tsv
    )

Both module checks succeeded. Kovetsky's INPUT.sha256 included 11 public inputs from its pinned guide/analysis archives and one Yale image within those 11; visual script checked the two additional Yale files as specified in its crop output. Zodiac's --verify-originals validated 35 images, two IIIF manifests, one HTML snapshot, 38 files total. Frozen-set checksum counts exclude each SHA256SUMS file, whose independent digest is listed in AUDIT.tsv.

The separate algorithm applies the pre-existing layout and aligned body transcription without importing the original; degree control enumeration uses set permutations independently. This reproduces reported exact and relaxed line-start groups, independent same-line relaxed regex/facial exact sequence, and bounds from the fixed comparison observations. It does not implement a second relaxed whole-folio lattice matcher or second ReF unit segmentation. Those are present in the original reproduced outputs. Star geometry remains derived from the separately frozen margin/line files, not another 19-folio visual reannotation. Excluding ambiguous glyphs or requiring up to one single-character wildcard cannot turn the selected projections into semantic recipe truth.

The visual check used the two references' exact degree pictures at the 15 reported nonhuman degrees, plus all four opening layouts (first two degrees vs decans), and the 60 identifiable human stations across four original native crops. The annotated native centers are indices for locating the observed heads and were known during inspection. 120 reference entries and 60 native entries were also checked by controls/table, but the 90 human-positive reference pictures were not independently recoded. Three Kovetsky source images/crops were checked for the named limits; no synthetic glyph completion or identity guesses used as evidence. The public text sources are identified inline in README.md and by source names in the original locks. No images are archived here.
