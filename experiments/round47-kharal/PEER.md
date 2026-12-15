# Cross-checks by other AI workers

These are separate readings and implementations, not independent manuscripts, human reviewers, or independent model families. All the primary implementations for this study are local to this directory.

1. A reviewer was first given only the numbered templates, named faces, version paths and rules. For seven-group windows across rows with <-> and line ends as mandatory word boundaries, other tags removed, bracket contents retained, both uniform comma policies in each version separately, every AC, BC and ABC count was zero. Window triples returned were 209/111/139,197/105/128 (ZL), 206/109/140 twice (IT), 204/111/139,200/110/134 (RF). After the original run, the same reviewer independently checked B vs C with separate editions and directions, local comma choices and non-simple groups each a one-word wildcard. Duplicate windows removed: B distinct 150/109/118, C 248/140/182. Projection key counts B 130/109/115 and C 214/140/168 in the reported direction. None of 36 choices compatible. audit.json independently records projected key counts and exact comparison, including the reverse directions. No external meanings or proposed words needed.
2. Another reviewer received only seven alphabetic strings and three proposed segment tuples, with no manuscript reference. They independently assigned all prefixes (including the empty string) on first seeing a letter and reused that image on repetition, requiring exhaustion of all words. For “a i i n o ra i” 2 assignments; for “a i i no r a i” 2; “a i i nche es a i” 3. In every case ID8 was forced to i. ID9 had respectively (oi,i), (ri,i), (esi,si,i). The all-assignment enumeration in extend.py instead used common substring domains and its observed A predictions are in audit.json. No external semantics, no reuse as a new positive.
3. A separate dictionary image check with no manuscript data used Nebel's PDF, target headwords and explicit question whether the putative leaf meaning occurred. It found: pdf54 / printed 38, four Kal headings including the verbal uses, no noun leaf in the inspected entries; pdf112 / printed 96 Yar, pl. yòr; pdf170 / printed 155 Kraal corresponding to kal; pdf171 / printed 156 Leaf corresponding to yar, yòr. Accent shape (grave) read with slight uncertainty on the original typography. This was corroborative, not blind to the leaf query.
4. The first reviewer then implemented the spacing-free IT test separately in C++, generating the B side by longest common prefixes and A by the gap conditions. The reviewer received the exact templates, predicates, faces, lengths and unknown counts but not our scores or maximum length. The separately checked run agreed on 54 C segmentations and maximum width 18. Example endpoints [260,262,263,265,267,275,277,278], unknowns used in A, not a reading. 62 independently generated short tests agreed with the alternative brute force. Unchanged files check.cpp and verify.py are included; their relative source path assumes the directory containing voynich-decipherment is the working directory.

```sh
# From a copy of this packet; write only a temporary executable.
packet="$PWD"
verification=$(mktemp -d)
c++ -std=c++17 -O2 check.cpp -o "$verification/check"
(cd "$VM_ROOT/.." && python3 -B "$packet/verify.py" "$verification")
```

