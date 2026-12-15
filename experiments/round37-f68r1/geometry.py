"""Hand-fixed object/label estimates from two overlapping views, before look-up.
In px on 970x538 image of native [230,base,2430,base+1220], base=555 or 1440.
Each record is centre x,y, approximate longest arm, centre of nearby short
string x,y. Codes S1...S29 are descriptive only and never original order.
"""
import math,json
top=[
(211,110,29,291,119),(593,96,32,668,104),
(113,221,24,173,232),(608,208,32,675,208),
(302,260,37,358,281),(780,254,33,848,247),(436,290,31,503,278),
(55,355,24,109,366),(243,372,33,285,384),(352,399,34,421,401),
(586,341,37,672,325),(787,357,30,864,348)]
bottom=[
(658,56,30,741,52),(860,58,34,919,40),
(83,109,25,119,101),(165,121,36,201,113),(251,127,34,308,133),(435,129,47,510,120),
(63,195,24,102,202),(537,216,36,618,210),(722,204,37,806,205),
(150,281,30,207,287),(329,272,34,399,275),(65,336,31,109,347),
(314,393,38,395,383),(527,353,31,603,354),(703,349,33,791,349),
(213,424,34,151,436),(622,477,34,705,467)]
faces={'rays':[1220,779,188],'crescent':[1199,2638,219]}
def abspt(n,x,y):return [round(230+x*2200/970),round((555 if n<=len(top) else 1440)+y*2200/970)]
s={}
for n,(x,y,r,X,Y) in enumerate(top+bottom,1):
    s[f'S{n:02}']=(*abspt(n,x,y),round(r*2200/970),*abspt(n,X,Y))
def near(x,y):
    return sorted((round(math.hypot(x-X,y-Y)-r),name) for name,(X,Y,r,*_) in {**s,**faces}.items())
def main():
    points={}
    for k,(x,y,r,X,Y)in s.items():
        a=near(X,Y)
        points[k]={'star':[x,y,r],'label':[X,Y],'approx_edge_distances':a[:2],
                   'to_faces':[(d,t)for d,t in a if t in faces],
                   'clock_degrees':round(math.degrees(math.atan2(x-1210,1715-y)))%360}
    return {'faces':faces,'stars':points}
if __name__=='__main__':print(json.dumps(main(),indent=2))
