# Replay guide

No network access occurs during the run. Code here is an original Python reimplementation. No external author's downloaded .py source is imported or launched. peer.py was written separately for this check; the file is explicitly hashed before execution. JSON outputs contain derived values and short transliterated forms, not the photographic source files. Files are relative to the package, except the source caches below.

1. In this directory first verify `sha256sum --quiet -c SHA256SUMS`. Hashes are over LF-terminated bytes. LOCK is the original local plan digest and is itself pinned in common.py. It is not proof of a publication timestamp.
2. Keep a source cache separate from this directory. In SOURCES.json each key begins with one of four letters followed by a colon. The path after the colon is relative to the corresponding environment variable below. Source URLs are supplied; raw responses rather than rendered web page text must be used. Preserve filenames including the initial 54 on downloaded source names. The two GitHub metadata responses and Yale manifest can change independently of the original file content; if hashes differ, distinguish metadata drift from an actual replacement. To reproduce exactly, use the same snapshots. The harness halts on changes.
3. For a custom cache organized as subdirectories R,C,D,P in a directory named by CACHE, run:

```bash
export VM_ROOT="$CACHE/R" VM_ASC="$CACHE/C" VOY_MARG_DATA="$CACHE/D" VM_PHOTO="$CACHE/P"
bash run.sh
```

In the shared research environment use the existing equivalent roots. `VM_ROOT` is the parent research directory containing ZL3b-n.txt and calendar/, not a git checkout of downloaded source. `VM_ASC` is used for the two pairs of program/data files, Stolfi's page and the full-size f90v1 JPEG, plus the generated 54crops.png reader sheet. If absent, only the latter requires writing into that cache. The script checks existing output files byte-for-byte, recreating any missing JSON only if the integrity checks are deliberately carried out in a separate working copy without SHA256SUMS. The original evidence directory should not be modified.

Tested with Linux, CPython 3.12.16 (without -O), Pillow 13.0.0 for JPEG access and reproducing the masked plate, and DejaVuSans.ttf at the absolute path in plates.py. The rendered image checksum depends on the exact image/font stack. Numerical code is standard library only. The script runs serially, verifying any existing hashes at both ends. Cross-checks use an independent subset DP for the derangement count (reported), a reproducible split-half implementation (peer.py), exact synthetic controls, source tree identities, and sentential/locus checks. No newly downloaded source is executed.

## Index

* PLAN.md / LOCK: prereading commitments, visible issues, and prior exposure.
* SOURCES.json / sources.py: 22 source objects, git identities, hashes, image labels and sizes.
* common.py / neutral.json: slots, exact tokenizer, stem-normalization order, anonymized pair matrix. The matrix hash was sent out before separate enumeration.
* primary.py / primary.json / special.json: against the published JSON, all 180 derived fields and 14 summary values, phase 1 Monte Carlo replay and highlighted chckhy positions.
* assignment.py / permutations.json: exact integer-ranked census, counts with and without correct partners, maximizing witnesses and 24 small cases plus the synthetic diagonal. check.py and peer.py reproduce the main rare ranks by a different algorithm.
* registers.py / rows115.json: controlled segment comparison; 44 masks, 9/8-row searches, two unused comparisons with full rank profiles. Keys `all_nine`, `eight_P` refer to original 169 windows. Keys beginning `sensitivity_` use 115 windows with the unchanged 169 tokenizer and frequency score.
* sensitivity.py / sensitivity.json: diagnostic label checks, f99r comma handling across three versions, and 115 window score sensitivity. These post-main checks are not held predictions.
* plates.py and READINGS.md: exact crop rendering prescription and independent role-specific image responses. The anonymous sheet itself is regenerated, not bundled. README.md and METHOD.md give the conclusions and limits.

Offline arithmetic from the anonymous table alone can also be independently checked with `python3 -B check.py` in a verified directory; it needs only the local Python files/check outputs, not the caches. This does not check source provenance, corpus interpretation or readings.
