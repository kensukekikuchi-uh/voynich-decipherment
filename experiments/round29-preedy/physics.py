"""Conditional physical check of a dated planetary claim; see README. Stdlib only."""
from pathlib import Path
from math import cos,acos,sin,asin,radians,degrees,sqrt
import json,sys,hashlib
from html import unescape
import re,csv
def strip(s):return re.sub(r'\s+',' ',unescape(re.sub('<[^>]*>','',s))).strip()
def tables(s):
 return [[[strip(j) for j in re.findall(r'<t[hd]\b[^>]*>(.*?)</t[hd]>',r,flags=re.S)]for r in re.findall(r'<tr\b[^>]*>(.*?)</tr>',g,flags=re.S)]for g in re.findall(r'<table\b[^>]*>(.*?)</table>',s,flags=re.S)]

# Published Google wrapper includes dynamic material; lock normalized table hashes instead.
DOC={'16v-doc2':'80f7cde034eac28379fa454820ef972f6c30da1f80118fbbcf1f5c277e5c6886',
     '16r-old-position':'05de9337d4952746952b4eb97978db0b318f11d1230fedadb8e6953ffdb83aff',
     '21r-doc2':'d84571fbb52c9080f984b3228e1cc5b2d0fe8766a9ca870213d3998d11004a38'}
def get_table(src,name):
    v=tables((Path(src)/(name+'.html')).read_text(encoding='utf-8'))
    h=hashlib.sha256(json.dumps(v,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
    if h!=DOC[name]:raise ValueError('Source table version differs: '+name)
    return v

def sky():
    # JPL approximate elements Table 2a; independent extrema, T century interval
    # [-7,-4] enclosing 1399--1500, not a fit to any one candidate date.
    def lo(a,b):return min(a+b*t for t in [-7,-4])
    def hi(a,b):return max(a+b*t for t in [-7,-4])
    rM=hi(.38709843,0)*(1+hi(.20563661,.00002123))
    rE=lo(1.00000018,-.00000003)*(1-hi(.01673163,-.00003661))
    assert rM<.47<.98<rE
    limit=degrees(asin(.47/.98))
    # Due west at horizon is orthogonal to the local meridian plane. On the
    # unit sphere the distance to the meridian at fixed declination never
    # exceeds the angle moved around the celestial pole. Use triangle inequality.
    def min_sep(az_err,alt_abs,err_minutes):
        offwest=degrees(acos(cos(radians(az_err))*cos(radians(alt_abs))))
        return 90-offwest-(5+err_minutes)*15/60
    tight=min_sep(0,5,0)
    wide=min_sep(10,10,120)
    # Ray from E=(1,0) in direction (0,1): intersects circle radius 1.5,
    # not a planet/date-specific ephemeris. An inner radius intersects at 25 deg.
    assert abs(tight-83.75)<1e-8 and wide>44>limit>25
    assert sqrt(1.5**2-1)>0 and .98*sin(radians(25))<.47
    return dict(JPL_fit_Mercury_max_AU=rM,JPL_fit_EMB_min_AU=rE,
        padded_assumed_radii_AU=[.47,.98],upper_deg=limit,
        needed_nominal_min_deg=tight,needed_wide_min_deg=wide,
        wide_minus_upper_deg=wide-limit,
        controls={'positive_25deg_inner_geometry':True,'positive_90deg_outer_geometry':True})
def run(src):
    # Source row includes header as row 1. No OCR or reconstruction of missing signs.
    line=get_table(src,'16v-doc2')[0]
    assert len(line)==77
    r=line[41]
    assert r[:3]==['2','7','41-42'] and 'Mercury' in r[3] and 'Midnight' in r[3]
    assert r[4].startswith('23:55') and r[5:7]==['5°/270°','25°']
    # Discovery table: its compound row does not attribute unique elongation to Mercury.
    old=get_table(src,'16r-old-position')[0][59]
    assert old[1:3]==['10','73-74'] and 'Mercury' in old[3] and '23:55' in old[4] and '5°/270°' in old[5]
    out={'primary':{'sheet_row':42,'folio_line':'f16v.7','clock':'23:55','altitude_deg':5,
               'azimuth_deg':270,'reported_elongation_value':25},
         'discovery':{'historical_sheet_row':60,'folio_line':'f16r.10','multiple_events':True},
         'geometry':sky()}
    return out
if __name__=='__main__':print(json.dumps(run(sys.argv[1]),sort_keys=True,indent=1))
