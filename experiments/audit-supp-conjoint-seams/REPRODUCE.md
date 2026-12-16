# Replay

The original and this audit each have their own SHA256SUMS. R denotes the frozen upstream round77-conjoint-seams. I contains the nineteen SOURCE-NATIVE.tsv JPG originals, the public ld2026.pdf and the first Huntington catalogue API JSON. M denotes the Yale IIIF manifest saved from the URL and pinned in SOURCE-EXTRA.tsv. Python 3.12.16, Pillow 13.0.0, NumPy 2.3.5, Poppler.

    (cd "$R"; sha256sum -c SHA256SUMS)
    python3 -B recount.py "$R" "$I" "$M" | cmp - RECOUNT.json
    python3 -B focus_check.py "$R" | cmp - FOCUS-PROFILE.tsv
    mkdir -p "$W"   # disposable new audit-output directory, outside R
    (cd "$R"; python3 -B generate.py --input "$I" --out "$W/plates"
     python3 -B followup.py "$I" "$W/detail"
     python3 -B geometry_check.py | cmp - mark-normalized.tsv)
    cmp "$W/plates/key.tsv" "$R/comparison-key.tsv"
    cmp "$W/detail/focus-key.tsv" "$R/closeup-key.tsv"
    (cd "$W"; awk -F '\t' 'NR>1{print $2 "  " $1}' "$R/plates-checks.tsv" | sha256sum -c)
    pdfimages -f 4 -l 4 -j "$I/ld2026.pdf" "$W/fig"
    sha256sum "$W/fig-000.jpg"

Our computed uncertainty adds no fresh crease picks. Each mark's y midpoint is fixed. If a given image's upper and lower bounds may each move ±e, its normalized midpoint is monotone in each bound (inside the paper). Thus the extreme changes are ±100e/(original page height) when both endpoints move together. Relative differences allow both images' extremes, not an estimate of actual distortion. “Signed gap” is native x deviation of the closest box edge to the linearly interpolated crease at the box's midpoint; negative means the bounding box overlaps the estimated crease including a sliver, not that physical ink crosses. The visual comparisons in PHOTO-CHECK.tsv use unregistered native crops, not output masks to create new continuities. Original material stays unchanged and photos are not redistributed.
