"""Small local vector rig. Coordinates are in the 1254-unit concept drawing.
Every vertex, control point, colour and key is independent of bitmap data.
"""
import json
import math
import re
from pathlib import Path

OUT=Path(__file__).resolve().parents[1]
FPS=60
END=180
UNIT=.526
CX,CY=613,596
TURN=[(12,0),(54,1),(113,1),(165,0)]


def pt(x,y):
    return [round(256+(x-CX)*UNIT,2),round(256+(y-CY)*UNIT,2)]


def front(x,y):
    # Unroll the frontal drawing. Neck rotation restores this in the forward pose.
    a=math.radians(-7.5)
    return 610+math.cos(a)*(x-610)-math.sin(a)*(y-345),345+math.sin(a)*(x-610)+math.cos(a)*(y-345)


def hexrgb(code):
    return [round(i/255,5) for i in bytes.fromhex(code)]


def fixed(v):
    return dict(a=0,k=v)


def keys(pairs,fn=lambda v:v):
    if not isinstance(pairs,list):
        return fixed(fn(pairs))
    if len(pairs)==1:
        return fixed(fn(pairs[0][1]))
    result=[]
    for i,(t,value) in enumerate(pairs):
        v=fn(value)
        r=dict(t=t,s=v if isinstance(v,list) else [v])
        if i+1<len(pairs):
            assert pairs[i+1][0]>t
            r.update(i=dict(x=.615,y=1),o=dict(x=.385,y=0))
        result.append(r)
    return dict(a=1,k=result)


def interpolate(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))


def morph(a,b,track=TURN):
    return [(f,interpolate(a,b,t)) for f,t in track]


def move(anchor,target,track=TURN):
    return morph((0,0),(target[0]-anchor[0],target[1]-anchor[1]),track)


def line(a,b,*colors):
    return (1,a,b,colors)


def sun(a,b,*colors):
    return (2,a,b,colors)


def pigment(ink,alpha):
    if isinstance(ink,str):
        return dict(ty='fl',r=1,c=fixed(hexrgb(ink)+[1]),o=keys(alpha))
    typ,start,end,stops=ink
    colors=[]
    for i,v in enumerate(stops):
        p,code=v if isinstance(v,tuple) else (round(i/(len(stops)-1),3),v)
        colors.extend([p,*hexrgb(code)])
    grad=dict(ty='gf',r=1,t=typ,o=keys(alpha),s=fixed(pt(*start)),e=fixed(pt(*end)),
              g=dict(p=len(stops),k=fixed(colors)))
    if typ==2:
        grad.update(h=fixed(0),a=fixed(0))
    return grad


def oval(cx,cy,x,y):
    a,b=.55228475*x,.55228475*y
    return [(cx,cy-y),(cx+a,cy-y,cx+x,cy-b,cx+x,cy),(cx+x,cy+b,cx+a,cy+y,cx,cy+y),
            (cx-a,cy+y,cx-x,cy+b,cx-x,cy),(cx-x,cy-b,cx-a,cy-y,cx,cy-y)]


def parse(d):
    # A move is followed by absolute pairs or a C and six absolute coordinates.
    if not isinstance(d,str):
        return d
    data=re.findall(r'C|-?\d*\.?\d+',d)
    pts=[]
    while data:
        n=6 if data[0]=='C' else 2
        if n==6:
            data.pop(0)
        pts.append(tuple(float(x) for x in data[:n]))
        del data[:n]
    return pts


def mapped(d,fn):
    return [tuple(p for i in range(0,len(row),2) for p in fn(row[i],row[i+1])) for row in parse(d)]


def bez(d):
    def diff(b,a):
        return [round(b[j]-a[j],2) for j in range(2)]
    pts=parse(d)
    verts=[pt(*pts[0])]
    ins=[[0,0]]
    outs=[[0,0]]
    for idx,row in enumerate(pts[1:],1):
        end=pt(*row[-2:])
        assert len(row) in (2,6),row
        incoming=[0,0]
        if len(row)==6:
            outs[-1]=diff(pt(*row[:2]),verts[-1])
            incoming=diff(pt(*row[2:4]),end)
        if end==verts[0] and idx==len(pts)-1:
            ins[0]=incoming
        else:
            verts.append(end)
            ins.append(incoming)
            outs.append([0,0])
    return dict(i=ins,o=outs,v=verts,c=True)


def outline(name,src,alt,track):
    a=bez(src)
    prop=fixed(a)
    if alt is not None:
        b=bez(alt)
        assert len(a['v'])==len(b['v']), (name,len(a['v']),len(b['v']))
        prop=keys(track,lambda t: b if t else a)
    return dict(ty='sh',ks=prop)


class Scene:
    def __init__(self,style):
        self.style=style
        self.parts=[]
        self.ids={}

    def layer(self,name,parent=None,pivot=(613,596),at=(0,0),scale=(100,100),turn=0,opacity=100):
        idx=len(self.parts)+1
        assert name not in self.ids,name
        self.ids[name]=idx
        tr=dict(a=fixed([*pt(*pivot),0]),p=keys(at,lambda d:[*pt(pivot[0]+d[0],pivot[1]+d[1]),0]),
                r=keys(turn),s=keys(scale,lambda v:[round(v[0],2),round(v[1],2),100]),o=keys(opacity))
        # In rlottie's single-pass reader the 2D flag must precede the transforms.
        self.current=dict(ddd=0,ty=4,nm=name,ind=idx,ks=tr,ip=0,op=END,st=0,sr=1,shapes=[])
        if parent:
            self.current['parent']=parent
        self.parts.append(self.current)
        return self.paint

    def paint(self,name,ink,path,alt=None,alpha=100,track=TURN):
        tr=dict(ty='tr',a=fixed([0,0]),p=fixed([0,0]),s=fixed([100,100]),r=fixed(0),o=fixed(100))
        items=[outline(name,path,alt,track),pigment(ink,alpha),tr]
        self.current['shapes'].insert(0,dict(ty='gr',nm=name,it=items))

    def movie(self):
        layers=[]
        for l in self.parts[::-1]:
            output=dict(l)
            if 'parent' in l:
                output['parent']=self.ids[l['parent']]
            if not l['shapes']:
                assert l['nm'].startswith('Orbit ')
                output.update(ty=3)
                del output['shapes']
            layers.append(output)
        return dict(tgs=1,v='5.5.2',w=512,h=512,fr=FPS,ip=0,op=END,ddd=0,
                    nm=self.style['name'],assets=[],layers=layers)

