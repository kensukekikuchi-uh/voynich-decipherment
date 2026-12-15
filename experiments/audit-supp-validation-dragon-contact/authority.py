#!/usr/bin/env python3
"""Extract the exact existing institutional catalogue description, not figure images."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
from xml.etree import ElementTree as ET

ENDPOINT='https://calames.abes.fr/oai/oai2.aspx'
BASE='oai:oaicalames.abes.fr:129'
META='oai_ead'
CAT='PA2010827'

def norm(tag):
    return tag.rsplit('}',1)[-1]

def txt(x):
    return ' '.join(''.join(x.itertext()).split())

def find(data):
    root=ET.fromstring(data)
    heads=[txt(x) for x in root.iter() if norm(x.tag) in ('eadid','titleproper')]
    cid,= [x for x in root.iter() if x.attrib.get('id')==CAT]
    did,= [x for x in cid if norm(x.tag)=='did']
    shelves={x.attrib['type']:txt(x) for x in did if norm(x.tag)=='unitid'}
    assert shelves=={'cote':'Ms Res 326','ancienne_cote':'Ms 326'}
    date,=[x for x in did if norm(x.tag)=='unitdate']
    normalized=ET.canonicalize(ET.tostring(cid,encoding='unicode'),
                                strip_text=True,rewrite_prefixes=True)
    return {
        'oai_record':BASE,'record_id':CAT,'headers':heads,
        'catalogue_entry_sha256_excluding_OAI_envelope':sha256(normalized.encode()).hexdigest(),
        'shelfmarks':shelves,
        'title':[txt(x) for x in did if norm(x.tag)=='unittitle'][0],
        'normal_date':date.attrib.get('normal'), 'display_date':txt(date),
        'physical':{norm(x.tag)+(' '+x.get('type') if x.get('type') else ''):txt(x)
                    for y in did if norm(y.tag)=='physdesc' for x in y},
        'notes_language':[x.attrib['langcode'] for x in did.iter() if norm(x.tag)=='language'],
        'public_digital_catalogue_link':[x.attrib for x in cid if norm(x.tag)=='dao'],
        'status':'catalogue record, not verification of any photograph or figure',
    }

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--input',type=Path,help='previously retrieved official XML')
    args=cli.parse_args()
    if args.input:
        data=args.input.read_bytes()
    else:
        p=urlencode({'verb':'GetRecord','metadataPrefix':META,'identifier':BASE})
        with urlopen(ENDPOINT+'?'+p,timeout=35) as f:
            data=f.read()
    print(json.dumps(find(data),sort_keys=True,ensure_ascii=False,indent=2))
