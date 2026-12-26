"""Turns the parts of a drawing into outlines, with an uneven line."""
import math
import random

from fontTools.pens.recordingPen import RecordingPen
from fontTools.svgLib.path import parse_path
from shapely import affinity
from shapely.geometry import Point, Polygon
from shapely.ops import transform, unary_union

def flat(path):
    pen=RecordingPen();parse_path(path,pen);subs=[];cur=[]
    def bez(ps,n):
        out=[]
        for i in range(1,n+1):
            t=i/n;q=list(ps)
            while len(q)>1:q=[((1-t)*a[0]+t*b[0],(1-t)*a[1]+t*b[1]) for a,b in zip(q,q[1:])]
            out.append(q[0])
        return out
    for op,a in pen.value:
        if op=='moveTo':cur=[a[0]]
        elif op=='lineTo':
            d=math.dist(cur[-1],a[0]);n=max(1,int(d/.8));p=cur[-1];cur+=[(p[0]+(a[0][0]-p[0])*i/n,p[1]+(a[0][1]-p[1])*i/n) for i in range(1,n+1)]
        elif op=='curveTo':cur+=bez([cur[-1],*a],14)
        elif op=='qCurveTo':
            # expand implied points
            pts=list(a);p0=cur[-1]
            while len(pts)>2:
                m=((pts[0][0]+pts[1][0])/2,(pts[0][1]+pts[1][1])/2);cur+=bez([p0,pts[0],m],10);p0=m;pts=pts[1:]
            cur+=bez([p0,*pts],10)
        elif op=='closePath':
            if math.dist(cur[-1],cur[0])>1e-6:
                p=cur[-1];q=cur[0];n=max(1,int(math.dist(p,q)/.8));cur+=[(p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n) for i in range(1,n+1)]
            subs.append((cur,True));cur=[]
        elif op=='endPath':subs.append((cur,False));cur=[]
    if cur:subs.append((cur,False))
    return subs
class Noise:
    def __init__(s,seed,scale):
        r=random.Random(seed);s.t=[(r.uniform(.6,1.5)*scale,r.uniform(0,6.28),r.uniform(0,6.28)) for _ in range(3)]
    def __call__(s,x,y):return sum(math.sin(f*(x*math.cos(a)+y*math.sin(a))+p) for f,a,p in s.t)/3
def build(name,parts,wob=.22,vary=.16,reg=(.55,.5)):
    if name.startswith('flag-'):name='flag'   # the line of all flags is uneven in the same way, so that they can share it
    nx,ny,nw=Noise(name+'x',.42),Noise(name+'y',.42),Noise(name+'w',.55)
    mv=lambda p:(p[0]+wob*nx(*p),p[1]+wob*ny(*p))
    fills=[];ink=[]
    for part in parts:
        if part[0]=='f':
            polys=[Polygon([mv(q) for q in pts]).buffer(0) for pts,_ in flat(part[2])]
            u=unary_union(polys).buffer(-.5).buffer(.75);u=affinity.translate(u,*reg);fills.append((part[1],u))
        elif part[0]=='w':   # a shape of its own, for flags: small details stay
            u=transform(lambda x,y:(x+wob*nx(x,y),y+wob*ny(x,y)),part[2]).buffer(.06);fills.append((part[1],affinity.translate(u,.3,.28)))
        elif part[0]=='k':
            hole=unary_union([Polygon([mv(q) for q in pts]).buffer(0) for pts,_ in flat(part[1])]).buffer(part[2])
            rest=unary_union(ink).difference(hole).buffer(0)
            # Drops the slivers that the hole leaves behind, but keeps small dots that it does not touch.
            ink=[p for p in getattr(rest,'geoms',[rest]) if p.area>1.5 or p.distance(hole)>.01];fills=[(c,u.difference(hole)) for c,u in fills]
        elif part[0]=='d':ink+= [Polygon([mv(q) for q in pts]).buffer(0) for pts,_ in flat(part[1])]
        else:
            for pts,closed in flat(part[1]):
                P=[mv(q) for q in pts];L=[0]
                for a,b in zip(P,P[1:]):L.append(L[-1]+math.dist(a,b))
                T=L[-1] or 1;R=[]
                for p,l in zip(P,L):
                    w=part[2]*.86/2*(1+vary*nw(*p))
                    if not closed:w*=.8+.2*min(1,l/2.2,(T-l)/1.6 if T-l<1.6 else 1)
                    R.append(w)
                for a,b,ra,rb in zip(P,P[1:],R,R[1:]):ink.append(unary_union([Point(a).buffer(ra,8),Point(b).buffer(rb,8)]).convex_hull)
    I=unary_union(ink).buffer(.12).buffer(-.12).simplify(.035)
    out=[];
    for i,(c,u) in enumerate(fills):
        for c2,v in fills[i+1:]:u=u.difference(v)
        out.append((c,u.simplify(.035)))
    return out,I
def rings(geom):
    gs=[] if geom.is_empty else (list(geom.geoms) if hasattr(geom,'geoms') else [geom])
    for p in gs:
        if p.geom_type!='Polygon' or p.area<.05:continue
        yield list(p.exterior.coords)[:-1],True
        for h in p.interiors:
            if Polygon(h).area>.05:yield list(h.coords)[:-1],False
def dpath(geom):return ''.join('M'+'L'.join(f'{x:.2f} {y:.2f}' for x,y in r)+'Z' for r,_ in rings(geom))
