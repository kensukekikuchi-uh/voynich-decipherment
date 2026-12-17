# C176-A/B | Two scripts on the last leaf: what would make a literal doublet possible?

There is support for a **mixture of scripts** on the leaf. There is no demonstrated same-content alignment in the discussions inspected here. More narrowly, taking two published manuscript-script groups and the next two Latin-script groups as a potential literal doublet fails a necessary substitution test, even with variable output lengths. A single changed character could remove that obstruction in some scenarios. The test is ours, not a proposed decipherment attributed to any source below.

## Documentary evidence

* [Vogt and Schwerdtfeger, 24 February 2010](https://voynichthoughts.wordpress.com/wp-content/uploads/2010/02/marginalia.pdf#page=14), §4.3 pp.14–15 and [§§4.3.17–20 pp.30–33](https://voynichthoughts.wordpress.com/wp-content/uploads/2010/02/marginalia.pdf#page=30). The authors describe four lines and identify two manuscript-script groups at the beginning of the last one, followed by Latin-script material. The readings printed in **two places of this one paper differ** in the initial unit of both left groups. This affects the repetition pattern of the first group, not the second. Neither version is privileged here. The next two groups have uncertain letters (equations 26 and 27). Later parsing and the proposed German command are not an alignment to the two left groups.
* [Guzy, p.70 n.22](https://www.voynich.nu/papers/Herold_SG_2023.pdf#page=8) discusses a mixed-language recipe interpretation. A possible milk reading involves a supplement. The argument for proximity in time invokes the mixing itself. This is not independent dating of two segments. The color-mark reference in n.21 is a different issue.
* [Tiltman pp.4–5](https://www.nsa.gov/portals/75/documents/news-features/declassified-documents/tech-journals/voynich-manuscript-mysterious.pdf#page=6) and [D'Imperio §4.2 pp.25–26](https://www.govinfo.gov/content/pkg/GOVPUB-D-PURL-gpo58694/pdf/GOVPUB-D-PURL-gpo58694.pdf#page=32) give observations from copies supporting mixture on the leaf, not an independent edition with identical boundaries. D'Imperio's report about ink goes back through Petersen to Nill. It is not a measurement comparing the two segments here. Do not multiply citations of a shared earlier interpretation into separate readings.
* The [old Beinecke catalogue, Part VI](https://pre1600ms.beinecke.library.yale.edu/docs/pre1600.ms408.htm) uses a different folio reference and a three-line description for a *possible* key. [Reeds, foliation concordance p.22](https://www.voynich.net/reeds/docs/wff.pdf#page=22) is a locator, not a translation.

The first two references were inspected by one reviewer and the latter sources by a second. No fresh manuscript or image observations. More than one script does not by itself imply two languages; even the same hand or ink would not establish that the same message was written twice.

## Conditional test

Encode only equality by first-occurrence numbers. The first left group is either [0,1,2,1] (a, p.14) or [0,1,0,1] (b, p.30). The second has the pattern [0,1,2,2,3] in local numbers, or [0,1,1,2] if treating its opening two transliteration letters as one unit. There is no shared unit between groups. A Latin-script slot offers alternative letters; a slot with an uncertain terminal sign in **each** group is conservatively expanded to *any one* letter. In the concatenation of the six- and five-slot groups, positions 1,7,9 can share a letter, positions 6 and 11 are unrestricted, and other distinct pairs have no overlap. Positions here are one-based. This abstract overlap test is sufficient: no left unit occurs three times.

Each left unit must emit at least one consecutive letter, using the same sequence every time. Distinct units may coincide. Consume all eleven slots without omissions, first keeping the group boundary fixed (W), then not requiring it (L). Test both orders of the right groups without reversing letters inside either group. A width assignment fixes which pairs of target slots must agree. The pairs are disjoint; each incompatible pair needs and suffices with one changed slot. Count assignments, not dictionaries or probabilities.

**A quick obstruction for W:** the doubled unit in the second left group is between other units. It needs two copies of the same nonempty sequence strictly inside its target group. In either target group the internal positions have pairwise disjoint choices. The two generous end wildcards cannot help.

| Left pattern | Right order | W: trials / minimum changes | L: trials / minimum changes | Single positions rescuing W |
|---|---|---:|---:|---:|
| a | 6 then 5 | 4 / 1 | 17 / 1 | 2 |
| a | 5 then 6 | 6 / 1 | 17 / 1 | 3 |
| a, merged | 6 then 5 | 8 / 1 | 28 / 1 | 3 |
| a, merged | 5 then 6 | 8 / 1 | 28 / 1 | 4 |
| b | 6 then 5 | 2 / 3 | 9 / 3 | 0 |
| b | 5 then 6 | 0 / — | 9 / 2 | 0 |
| b, merged | 6 then 5 | 4 / 3 | 10 / 2 | 0 |
| b, merged | 5 then 6 | 0 / — | 10 / 2 | 0 |

In b the first group has even total width; it cannot have width five. A dash is infeasibility by width, not a zero mismatch. The last column replaces one target slot at a time by a wildcard. Cases are scenarios on the *same* material. No exact alignment under W or L; this does not rule out other letter readings, different units, nulls, context rules, nonliteral translation, or unrelated text.

## Reproducibility

The document extraction on pp.14 and 30–31 was available to only one examiner: the second examiner's numbered-line parser failed. The second implementation tested the supplied abstract reading, not its fidelity to the page. The two implementations agreed byte-for-byte on the inputs and counts. The first implementation enumerates compositions and checks their count by coefficients of positive-width generating functions. Its 144 small cases check 240 assignments against 64,128 explicit letter selections.

Node 22+, here, offline, no writes:

    node mixed.cjs --toys
    node mixed.cjs --full

The record is compact JSON with LF. Line one: digests of source patterns and compatibility matrix, then lengths, distinct and repeated type counts. Line two: the eight rows above, followed by four checks of the second group alone, each with a merge flag and target section number. A count record gives total trials, histogram for 0–5 changes, and minimum (null if no trials). The solver uses only abstract equalities, not a raw transcription or a proposed key.
