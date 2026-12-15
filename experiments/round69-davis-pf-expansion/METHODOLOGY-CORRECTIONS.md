Logged after the first run exposed a source-format discrepancy, not a
change in targets, glyph expansion, support rules or physical sampling.

- ZL page metadata is inside an angle comment. Values are limited by the
  next angle character, not only whitespace. f115r is explicitly split;
  its in-line H tags are in the published file. Topology counts by hand
  omit ambiguous split labels if no precise H tag. The first version ran
  with literal tag suffixes (not used for the four quire-model scores);
  these are normalized and ZL's documented f115r overrides used.
- RF1b-er and VT0e-n carry zero explicit paragraph-start tags (IT has
  772, ZL 740). Do not call them independent readers of this position.
  For RF/VT, use a same-locus explicit start flag transferred from ZL
  rather than turning missing markup into evidence of an ordinary
  paragraph line. Unmatched loci use unknown paragraph status, keeping
  the ordinary line-first distinction in the raw data. IT and ZL retain
  their own explicit layout markers. Count and search denominators use
  the same tokens as before.
- Visual selection out of strict candidates only. Agreement is the
  identical candidate token at an identical locus (not identical token
  number or arbitrary substring). This is stronger than an alternate
  reading being listed, and is not agreement among original witnesses.
