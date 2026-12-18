# C829–C831: what swapping two recorded words says about shared repetition units

The earlier C256 documentation states that the two admitted historical renderings (ZL and RF) share the two normalized query words in the same order. Denote them only by a and b. Read that anonymous documentation and the C554–C560 aggregate; original words and their positions are not opened. The earlier search found no exact joined forward sequence in either edition's admitted runs; the reverse sequence was found at one interval in ZL and two in RF. The conclusions below apply to those archived normalized words, not to the manuscript's actual ink or to a language. IT has no qualifying query and is not scored.

## C829: the two query words cannot both be repetitions of one common string

In any one fixed search scope, equal query strings have equal counts. The old difference between forward and reverse counts therefore entails ab != ba. If a and b were both powers of the same nonempty string, concatenating them in either order would give the same power. This narrow hypothesis about the recorded words is excluded. It stays excluded under any one-output-character-per-input-character injective relabeling, or another code that is itself injective on concatenated strings. Merely giving different input characters different variable-length codewords does not ensure injectivity on concatenations. Editorial word-boundary changes alone do not change a fixed joined string, as C554 already established.

## C830: editing the source coherently is not the same as editing one side of a comparison

Write x = ab. Then ba is the rotation of x by the length of a. For the two orders to agree, x must be constant on each orbit of that rotation (the positions in each orbit differ by multiples of the greatest common divisor of the two word lengths). For a coherent **source** edit, change an individual character position in a or b and reflect that change in both orders. The minimum number of such length-preserving substitutions that creates agreement is the sum over orbits of the orbit length minus the frequency of its most common character. Keep one most frequent character per orbit and replace the other positions. This also shows, conversely, that commuting nonempty words share a repetition unit: the corrected x is a power of the block of length equal to the greatest common divisor, and both word lengths are multiples of that length.

With the actual old aggregate only, we know at least one source substitution would be needed; neither orbit contents nor exact edit count were released. C560's lower bound of two concerns a different operation: replacing positions in one fixed concatenated order to match the other, leaving the latter fixed. One source substitution can change at most two paired comparison positions under the rotation, so the two notions should not be confused. Artificial words with the same word lengths and fixed-order Hamming distance two require one or two coherent source substitutions in the included examples.

## C831: relabeling all copies of a written type is another intervention

If every input character type must always yield exactly one output character, introduce an undirected graph on the active input types with one edge for each distinct compared pair of input types found at any same position in ab and ba. Equality of the two resulting strings requires and is ensured by identifying every connected component. With enough output symbols, the fewest mergers of active input types is the number of types minus the number of connected components, counting isolated types. Thus a global noninjective relabeling would need to collapse at least one type distinction here. The old aggregate does not identify how many, or which ones.

This graph requirement counts type mergers, not source-position substitutions or actual false manuscript readings. Types appearing within each rotation orbit connect through its successive positions. The number of mergers is at most the sum of (number of types in an orbit minus one), which is itself bounded by the minimum coherent source-position substitution count. Changing individual positions and ignoring distinctions globally can therefore have very different costs. In the synthetic examples, a fixed-order Hamming difference of four can require either one or three alphabet mergers, without changing any true observed entity. Variable-length output, length-changing editing, and matching a two-word representation with its word boundaries intact are not addressed.

## Replay

```bash
sha256sum -c SHA256SUMS
node replay.cjs ../c554-fixed-string-resegmentation/expected.jsonl ../c256-mixed-line/README.md | diff - expected.jsonl
```

The prior summary and scope document are SHA-256 checked. The replay verifies the mathematical distinctions on synthetic short words, using in-memory file, hash and stdout adapters. It does not reconstruct the old query, acquire a new source, choose a correct original spelling, or observe any meaning. Independently verified manuscript readings remain zero.
