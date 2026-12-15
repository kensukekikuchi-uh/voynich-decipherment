"""Reeds 1998 pp.300/306–308: exact short subcolumn from primary photo and mod-25 calibration."""
import json

# First ten cells of the top-left series; read in Reeds Fig.2, printed
# p.300 (PDF10). Reeds prints the same ten as R1 in §3.1.
row=(644,650,629,650,645,635,646,636,632,646)
# Restricted to residue codes attested in this prefix, not a larger table
# reconstructed from plaintext. Source: printed p.307 (PDF17) first trial.
roman={19:'G',0:'A',4:'Z',20:'F',10:'R',21:'E',11:'Q',7:'U'}
print(json.dumps({'table':'Trithemius Steganographia p.166 / Reeds Fig.2',
                  'cells':row,'residues_mod25':[x%25 for x in row],
                  'reeds_1998_prefix':''.join(roman[x%25] for x in row),
                  'cell_count':len(row),
                  'count_if_decimal_digits_are_mistaken_for_slots':sum(len(str(x)) for x in row),
                  'cells_with_nonternary_digits':sum(set(str(x))-set('123')!=set() for x in row)},
                      ensure_ascii=False,indent=2))
