# Independent reproduction record

Linux, Python 3.12.16. From the audit directory, PROJECT is the parent of the original experiments and fixed transcriptions; HR contains the two pinned pairs of source code and README; YALE contains exact f1r.jpg and f1v.jpg; HR88 contains f88r.jpg; WIND contains the four paths named in round42-oxford-wind/sources.tsv. Use cached exact public inputs. Running the frozen locally reviewed scripts does not execute upstream third-party code.

    sha256sum -c SHA256SUMS
    python3 -B recheck.py "$PROJECT" "$HR" "$WIND" | cmp - rechecks.json
    (set -e -o pipefail
      cd "$PROJECT/round30-hrzulu"
      sha256sum -c SHA256SUMS
      sha256sum -c LOCK
      sha256sum -c VLOCK
      export VM_HR="$HR" VM_YALE="$YALE" VM_88="$HR88"
      for m in domain loci plates; do python3 -B "$m.py" | cmp - "$m.json"; done
    )
    (set -e -o pipefail
      cd "$PROJECT/round42-oxford-wind"
      sha256sum -c SHA256SUMS
      sha256sum -c PLAN-LOCK
      sha256sum -c <(head -2 OXFORD-LOCK)
      python3 -B score.py --raw "$WIND" | cmp - result.json
    )

All four paired outputs matched, plan locks verified, two frozen Oxford JPEG hashes in OXFORD-LOCK also checked by the raw-source verifier. The 11 public inputs are 4 HRZULU text files and 3 Yale images for the first test, 2 Oxford JPEGs, 1 Oxford IIIF manifest and 1 previously cached complete Yale JPEG for the second. The separate interrupted Yale download was 163,222 bytes, its full contents exactly matching the complete JPEG prefix; not a second whole-file validation. No upstream fetch required during this audit.

The separate script does not import original experiment or source modules. It recomputes the finite fallback projection, real masks, six-token strict folio locations, original strict positions for 10 examples in all four transcripts, strict control eligibility, clear token counts and label eligibility; the original permissive sequence matcher and relaxed worked example checks are also replayed via the frozen scripts. Oxford scoring is a recount of frozen manual observations and geometric reindexing plus a source visual check, not a new automated observation system or a new census of all radial text.

For readback of the Yale primary image, original polar-inspection.py was run in a fresh temporary folder for each side. The same top exists at SHA-256 239d32ca0b798cb77d6ce7aed2f12684a1887946ea17ddf6f20794f3ca41cdd9, matching the single photographed crop in PEER-EXCERPT.md. Coordinates, source and table labels were known during this audit. Oxford metadata and analogues are within the same held codex; the experiment contains no verified phase against a new Yale diagram. No images or external source code are reproduced in this dossier.
