# C133-D2 | What can a recursive-withholding test establish?

**Rebuilding a spelling from its own stack permission is an implementation-fidelity check, not a test on an unseen spelling.** This is a conditional statement about how evidence is used. It is not a finding that every reported hit needs that permission or that the published measurement is wrong.

## Which claims are being compared?

Matthew Brian Dominik's [August 2026 release](https://zenodo.org/records/22049207) describes an R2 parser check using 4,258 recursive occurrences. In the accompanying report **4,258/4,258** is the author's fidelity result, not one measured here. Removing a token from the exact lookup is not the same intervention as excluding it when constructing the permission tables. The subsequent [October paper](https://zenodo.org/records/23444474), sections 2 and 3.7, explicitly separates structural roles from recovered referents. Its updated **12,299/12,495** counts role-level positions in selected lines; it adds five positions to August's 12,294. Neither number measures the percentage of the manuscript translated correctly.

We inspected the public ZIP's catalogue, outer CSV headers, parser method and report, and the October paper. The August state and reading-audit tables have 34,777 and 1,610 physical lines respectively, **including** headers. That is not by itself a check of any row's label, the selection rule, or even the number of logical CSV records. A subsequent independent request returned HTTP 403 before the empirical check. No retry, other route or author code execution. **No row-level replication, alternative-transcription coverage or real-data deletion rate is claimed here.** A source-level control was kept separate from that blocked analysis.

## Proof

Write N for the exact nonrecursive inventory together with permitted theoretical roots. For each eligible recursive type t, choose its longest proper suffix r in N and write W(t)=(p,r), where t=pr. In the R2 construction (parser file beginning at the assignments to root_host, then allowed_stack_root and allowed_atom_root), a whole-prefix permit links p to r. Atom permits can also be shared through the selected decomposition of p. Only after constructing these relations does the exact-withheld parser use the smaller lookup set.

1. The whole-prefix permit (p,r) generated this way has only one possible spelling as witness, since concatenation fixes t=pr. Multiple occurrences do not provide a second type. If the suffix lookup actually returns root r and no block applies, this permit certifies acceptance; an earlier route might already have accepted. This does not assert that every occurrence meets those premises.
2. Dropping all occurrences of t from evidence for these permissions removes **that** certificate. Other prefixes, atoms, known forms and transformations may still allow t. A sufficient condition is a decomposition into blocks before r, with each block permitted for r by other types, a suffix returning r, and intermediate calls not blocked or preempted by a different root. Induct from the right. Merely counting surviving permits ignores ordered parsing.
3. Acceptance need not be monotone under evidence removal. In the synthetic example, a longer first match returns a different root not permitted at the outer level. Removing its supporting type as well lets a shorter match return the needed root. This example concerns an ordered, first-success parser with no retry of a successfully returned suffix.
4. Even the limited deletion test still leaves other training paths. Genuine prediction needs whole types excluded before constructing **all** evidence-dependent tables, separately reporting theoretical roots, already-known homographs, attacks on held-out choices, and a matched negative set. Formal acceptance is not identification of a word's meaning.

## Synthetic check only

```sh
sha256sum -c SHA256SUMS
python -B stack_control.py
```

The small model does not load or reproduce the entire R2 parser. It exercises self-support, surviving root without a permitted atom, a nonmonotone conflict and overlap with the exact inventory. In the single-root, two-atom subcase, all prefixes of length 1–4 were compared with alphabet containment across 64 support subsets. A separate implementation used enumeration of all prefix cuts. They agree on 1,920 outcomes (1,734 accepts), and the named cases in expected.json. Independent proof record SHA-256 8398aef294f2f8d9893625fcfeb16ef727dd8c33d6c1ecf07ad49ecde2252037.

## Static provenance

[August release](https://doi.org/10.5281/zenodo.22049207), CC BY 4.0; only static inspection and our own synthetic code are included. SHA-256, public files:
- Outer ZIP, 2,871,699 bytes: b428c0f28215f5c2f50878d3ea84321cadde54d4751ed1238b543e3f2fb116a1
- Voynich_R2_Frozen_Parser_Transfer_v1.py: 62777de71ed5fc46071444ef6dae85fb0ee741da13d8e09e506602087893de1b
- Voynich_R2_Full_Frozen_Parser_Transfer_Report_v1.md: 4d4d507a0f85ea6506a7e6a351b1132fc95f3a8bbf5015049e3dcaea17f2b224
- Voynich_R2_Frozen_Protocol_v1.txt: cf7009bf4f359057666fbc5207912aa5c0a4c68d4bbe608038fc5216cc0541ec
- October PDF, 163,508 bytes: 583c797c9490cbe755d33df9a0a2520d8c770585d81062c6e14946d685485181
