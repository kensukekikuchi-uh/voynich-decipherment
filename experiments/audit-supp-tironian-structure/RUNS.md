# Reproduction

Linux, Python 3.12.16. FROZEN is the pinned original round41-tironian directory and CACHE contains exactly the sources named in its sources.json. No external service or data acquisition is needed when these files are present. Commands read frozen studies only; write any optional results to a separate temporary folder.

    sha256sum -c SHA256SUMS
    python3 -B recheck.py "$FROZEN" "$CACHE" | cmp - rechecks.json
    (set -e -o pipefail
      cd "$FROZEN"
      sha256sum -c SHA256SUMS
      sha256sum -c LOCK SUP_LOCK ALIGN_LOCK PSALM_LOCK
      python3 -B alignment.py "$CACHE" | cmp - alignment.json
    )

The original byte-match covers all reported physical and combined direction/mode outputs, 5,670 toy solver comparisons, and synthetic positive/negative tests. The audit independently parses rendered-text tokens then checks the 36-word equality pattern without publishing words; re-derives same-leaf cuts with and without zero-length allowance; independently excludes all cases within frozen scope by a first-word occupancy bound; verifies the no-null 595 tested cuts per inner direction; rechecks outer grouping across both literal readings (including explicit ZL alternatives). Bounds involving silence/all widths are mathematical necessary conditions of this review, not a test with additional historical matches.

Primary image inspection: local cached Yale ordinary and published processed crops (no blending photos); exact original row-crop positions from the parent experiment; rendered PDF page/coordinate crops of Schmitz and Humphrey; gallery and publisher attributions in the report. The two V1/V2 prior AI judgments used the same untreated image and both had some prior recognition; this reviewer was one participant. The present figures are not notes from a second physical witness or image-by-image blind verification. No visual thresholds were used to decide characters or validate the term ei. The original positioning and all new comparisons remain in text here; no third-party files have been redistributed.
