#!/usr/bin/env python3
"""POST-OPEN correction. Do not revise the locked stimuli, codes, or assessment.
Independent manual core points on raw Yale scans audit which picture each crop actually contains.
Contains no raw or reconstructed Yale images. Optional box comparison is a location check only."""
from pathlib import Path
import json,hashlib,ast,inspect,os,argparse
from prepare_second import REGIONS,ORDER
from prepare_images import polygons,render
from assess import U
from score import BLIND, ORDER as AB, tab
from PIL import Image,ImageDraw
def mask(dims,vertices):
    m=Image.new('1',dims,0)
    ImageDraw.Draw(m).polygon(vertices,fill=1)
    return m
def membership(points,masks):
    return {str(k):[n for n,m in masks.items() if m.getpixel(pt)] for k,pt in points.items()}
def custom():
    tree=ast.parse(inspect.getsource(render))
    a=[x for x in ast.walk(tree) if isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id=='cut' and isinstance(x.args[1],ast.List)]
    assert len(a)==1
    return ast.literal_eval(a[0].args[1])
def derive():
    ref = json.loads(Path('scores.json').read_text())
    assert ref['key']==ORDER
    assert ref['observations']==dict(zip(ORDER,U))
    points={'99':{98:(909,248),99:(1076,218),100:(1242,224),101:(1355,235),102:(1526,248)},
            '101':{177:(259,376),178:(378,363),179:(536,358)},
            '88':dict(enumerate([(420,297),(540,310),(663,280),(835,294),(1018,228),(377,831),(568,746),(767,779),(1020,800),(545,1285),(1094,1437),(668,1795)],1))}
    sizes={'99':(1690,694),'101':(930,1302),'88':(1400,1927)}
    masks={k:{} for k in sizes}
    for i,src in enumerate(ORDER,1):
        n=src[1:src.index('v')]
        masks[n]['U'+str(i)]=mask(sizes[n],REGIONS[src])
    masks['99']['reference']=mask(sizes['99'],custom())
    pg=polygons()
    for n,sel in zip(BLIND,AB):
        masks['88'][n]=mask(sizes['88'],pg[sel-1])
    actual={k:membership(p,masks[k]) for k,p in points.items()}
    assert actual['99']=={'98':['U5'],'99':['U2'],'100':['U4'],'101':[],'102':['reference']}
    assert actual['101']=={'177':['U3'],'178':['U1'],'179':['U6']}
    assert actual['88']=={str(v):[k] for k,v in zip(BLIND,AB)}
    t=tab(U[1],BLIND,'F')
    m=t['target_score'];r=[row['total'] for row in t['rows'].values()]
    t['higher_equal_lower']=[sum(x>m for x in r),r.count(m),sum(x<m for x in r)]
    assert t['higher_equal_lower']==[1,8,3] and m==1 and t['rows']['F']['matches']==['root'] and t['satisfying']==0
    assert ref['otaly']['target_score']==0
    assert ref['okol_ambiguous_C']['any_hit']==ref['okol_ambiguous_I']['any_hit']==0
    # Alternate right attachment of f88r.5; main registration was to the left.
    alt=tab('RS0N?',BLIND,'F')
    assert alt['target_score']==0
    return {'warning':'Only a diagnostic after unsealing. The pre-planned otaly case cannot be counted. U5 is not #99. Only point membership, not a determination of word ownership.',
            'anchor_points':points,'dimensions':sizes,'packet_membership':actual,
            'original_positions_by_packet_name':dict(zip(['U'+str(n+1) for n in range(6)],ORDER)),
            'original_packet_ratings':dict(zip(['U'+str(n+1) for n in range(6)],U)),
            'original_mistaken_otaly_f99v5_as_f99v6':ref['otaly'],'ordinal_POST_OPEN_99_U2':t,
            'alternative_otoky_attachment_right_POST_OPEN':alt}
def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    output=Path('diagnosis.json')
    v=json.loads(json.dumps(derive()))
    if a.write:output.write_text(json.dumps(v,indent=1,sort_keys=True)+'\n')
    else:assert v==json.loads(output.read_text())
    print(v['packet_membership'])
    print('otaly post-unseal check: 1 point for fine roots only. Higher/tied/lower:',v['ordinal_POST_OPEN_99_U2']['higher_equal_lower'])
    print('right attachment of otoky:',v['alternative_otoky_attachment_right_POST_OPEN']['target_score'])
if __name__=='__main__':main()

