"""Every flag, drawn on a field of 30 by 20 and laid on the usual 24 by 24 grid as a piece of cloth.

A flag is a list of (colour, shape) from back to front. Stripes, crosses and triangles are written out here,
emblems come from emblems.py. All flags share one outline. Flags are only the same drawing where the real
flags are the same: France, Clipperton and Saint Martin; Norway, Bouvet Island and Svalbard; Australia and
Heard Island; the United States and its Outlying Islands; Spain, Ceuta and Melilla; the British Indian Ocean
Territory and Diego Garcia; Indonesia and Monaco, which differ only in proportion.
"""
import math

import numpy as np
from emblems import EMBLEMS
from shapely import affinity, transform
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

W,K,A,R,M,O,Y,G,E,T,S,B,N,P,U='Cwhite Cblack slate Cred Cmaroon Corange Cyellow Cgreen Cforest Cteal Clight Cblue Cnavy Cpurple Cbrown'.split()
COLOURS=dict(zip('WKARMOYGETSBNPU',(W,K,A,R,M,O,Y,G,E,T,S,B,N,P,U)))
FIELD=box(0,0,30,20)
SQUARE=box(5,0,25,20)

# --- shapes
SWELL=.45
swell=lambda x:SWELL*np.sin(2*np.pi*x/30-.5)   # how the cloth waves
def still(shape,x,y):
    """A shape around x, y that keeps its form on the waving cloth, so that a disc stays round."""
    return transform(shape.segmentize(1.2),lambda p:np.column_stack((x+(p[:,0]-x)*1.036,p[:,1]-(swell(p[:,0])-swell(x))*20/13.4))).buffer(0)
rect=lambda x,y,w,h:box(x,y,x+w,y+h)
poly=lambda *p:Polygon(p).buffer(0)
disc=lambda x,y,r:still(Point(x,y).buffer(r,12),x,y)
line=lambda w,*p:LineString(p).buffer(w/2,cap_style='flat',join_style='mitre')
stroke=lambda w,*p:LineString(p).buffer(w/2,6)
ring=lambda x,y,r,w:still(Point(x,y).buffer(r,12).difference(Point(x,y).buffer(r-w,12)),x,y)
turn=lambda s,a,x=0,y=0:affinity.rotate(s,a,origin=(x,y))
def star(x,y,r,n=5,k=.382,a=0):
    return still(Polygon([(x+(r if i%2==0 else r*k)*math.sin(math.pi*i/n+math.radians(a)),y-(r if i%2==0 else r*k)*math.cos(math.pi*i/n+math.radians(a))) for i in range(2*n)]),x,y)
def moon(x,y,r,k=.8,d=.38):return still(Point(x,y).buffer(r,12).difference(Point(x+d*r,y).buffer(r*k,12)),x,y)   # open to the right
def lens(w,t):return poly(*[(15+s*w*math.cos(a),10+t*math.sin(a)*s) for s in(1,-1) for a in[math.radians(d) for d in range(-90,90,10)]])
def wave(y,w,n=5,h=.7):
    return LineString([(30*i/60,y+h*math.sin(2*math.pi*n*i/60)) for i in range(61)]).buffer(w/2,cap_style='flat')
def around(n,r,x,y,make):return[make(x+r*math.sin(2*math.pi*i/n),y-r*math.cos(2*math.pi*i/n)) for i in range(n)]
one=lambda *s:unary_union([q for t in s for q in(t if isinstance(t,(list,tuple)) else [t])])
def drawn(path):
    rings=[[float(v) for v in p.rstrip('Z').split()] for p in path.split('M')[1:]]
    out=Polygon()
    for r in rings:out=out.symmetric_difference(Polygon(list(zip(r[::2],r[1::2]))).buffer(0))
    return out
ROUND='tn tr bz kg un mp nc pt py kz sv ni dm hk pf rw na er mo sg'.split()   # round ones, which stay round
def emblem(code,dx=0):
    parts=[(c,affinity.translate(drawn(p),dx,0)) for c,p in EMBLEMS[code]]
    if code in ROUND:
        a,b,c,d=unary_union([s for _,s in parts]).bounds
        parts=[(k,still(s,(a+c)/2,(b+d)/2)) for k,s in parts]
    return[(COLOURS[c],s) for c,s in parts]

# --- layouts
def bands(down,colours,parts):
    parts=parts or [1]*len(colours);total=sum(parts);at=0;out=[]
    for c,p in zip(colours,parts):
        a,b=at/total,(at+p)/total;at+=p
        out.append((c,box(0,20*a,30,20*b) if down else box(30*a,0,30*b,20)))
    return out
h=lambda *c,p=None:bands(True,c,p)
v=lambda *c,p=None:bands(False,c,p)
stripes=lambda a,b,n:h(*[a if i%2==0 else b for i in range(n)])
plain=lambda c:[(c,FIELD)]
hoist=lambda c,x:(c,poly((0,0),(x,10),(0,20)))   # a triangle at the mast
def cross(field,*lines,x=11):return[(field,FIELD)]+[(c,one(rect(x-w/2,0,w,20),rect(0,10-w/2,30,w))) for c,w in lines]
saltire=lambda c,w:(c,one(line(w,(-3,-2),(33,22)),line(w,(-3,22),(33,-2))).intersection(FIELD))
rising=lambda c,w:(c,line(w,(-3,22),(33,-2)))   # a band from the lower left
def jack():   # the Union Jack on 60 by 30, where the red diagonals lie beside the middle of the white ones
    f=box(0,0,60,30);d=lambda w:one(line(w,(-20,-10),(80,40)),line(w,(-20,40),(80,-10))).intersection(f)
    half=one(poly((30,15),(60,15),(60,30)),poly((30,15),(30,30),(0,30)),poly((30,15),(0,15),(0,0)),poly((30,15),(30,0),(60,0)))
    plus=lambda w:one(rect(30-w/2,0,w,30),rect(0,15-w/2,60,w))
    return[(N,f),(W,d(6)),(R,d(4).intersection(half)),(W,plus(10)),(R,plus(6))]
def fitted(parts,w,t,x=0,y=0):return[(c,affinity.affine_transform(s,[w/60,0,0,t/30,x,y])) for c,s in parts]
canton=fitted(jack(),15,10)
ensign=lambda c,code:[(c,FIELD),*canton,*emblem(code)]
french=[(N,rect(0,0,4,8)),(W,rect(4,0,4.2,8)),(R,rect(8.2,0,4,8))]

F={}
def f(codes,*parts):
    for c in codes.split():F[c]=[q for p in parts for q in(p if isinstance(p,list) else [p])]

# --- stripes only
f('fr cp mf',v(N,W,R));f('it',v(G,W,R));f('ie',v(G,W,O));f('ci',v(O,W,G));f('be',v(K,Y,R));f('ro',v(B,Y,R));f('td',v(N,Y,R))
f('gn',v(R,Y,G));f('ml',v(G,Y,R));f('ng',v(E,W,E));f('pe',v(R,W,R));f('ic',v(W,B,Y))
f('de',h(K,R,Y));f('nl',h(R,W,N));f('lu',h(R,W,S));f('at',h(R,W,R));f('lv',h(M,W,M,p=(2,1,2)));f('ru',h(W,B,R));f('bg',h(W,G,R));f('hu',h(R,W,E))
f('ee',h(B,K,W));f('lt',h(Y,E,R));f('am',h(R,N,O));f('ye',h(R,W,K));f('sl',h(G,W,B));f('ga',h(G,Y,B));f('co',h(Y,B,R,p=(2,1,1)));f('mu',h(R,N,Y,G))
f('id mc',h(R,W));f('pl',h(W,R));f('ua',h(B,Y));f('th',h(R,W,N,W,R,p=(1,1,2,1,1)));f('cr',h(N,W,R,W,N,p=(1,1,2,1,1)));f('gm',h(R,W,N,W,E,p=(6,1,4,1,6)));f('bw',h(S,W,K,W,S,p=(9,1,4,1,9)))
f('bj',h(Y,R),(E,rect(0,0,12,20)));f('mg',h(R,E),(W,rect(0,0,10,20)));f('ae',h(E,W,K),(R,rect(0,0,7.5,20)))
f('kw',h(E,W,R),(K,poly((0,0),(7.5,20/3),(7.5,40/3),(0,20))))
# --- a triangle at the mast
f('cz',h(W,R),hoist(N,15));f('ps',h(K,W,E),hoist(R,10));f('sd',h(R,W,K),hoist(E,10))
f('jo',h(K,W,E),hoist(R,15),(W,star(5,10,1.7,7,.45)));f('bs',h(T,Y,T),hoist(K,13));f('mq',h(G,K),hoist(R,12))
f('dj',h(S,G),hoist(W,17),(R,star(5.6,10,2.9)));f('cu',h(N,W,N,W,N),hoist(R,15),(W,star(5,10,3.3)));f('pr',h(R,W,R,W,R),hoist(B,17),(W,star(5.8,10,3.3)))
f('st',h(G,Y,G,p=(2,3,2)),hoist(R,7.5),(K,one(star(15,10,2.6),star(23.6,10,2.6))));f('ss',h(K,W,R,W,E,p=(6,1,6,1,6)),hoist(S,15),(Y,star(5,10.2,3.2)))
f('tl',plain(R),hoist(Y,15),hoist(K,10),emblem('tl'));f('gy',plain(G),(W,poly((0,0),(30,10),(0,20))),(Y,poly((0,1.2),(27.6,10),(0,18.8))),hoist(K,15),(R,poly((0,1.5),(12.9,10),(0,18.5))))
f('ph',h(B,R),hoist(W,15),emblem('ph'),(Y,one(star(2.2,3.7,1.1,a=30),star(2.2,16.3,1.1,a=-30),star(12.2,10,1.1,a=90))));f('eh',h(K,W,E),hoist(R,10),(R,one(moon(14.4,10,2.4),star(16.2,10,1.5,a=-18))));f('km',h(Y,W,R,B),hoist(G,15),(W,one(moon(5.2,10,4.8,.86,.3),[star(7,y,.8) for y in(7.3,9.1,10.9,12.7)])))
f('gq',h(G,W,R),hoist(B,7.5),emblem('gq'));f('mz',h(T,W,K,W,Y,p=(6,1,6,1,6)),hoist(R,13),emblem('mz'))
f('zw',h(E,Y,R,K,R,Y,E),hoist(K,15),(W,poly((0,.8),(13.8,10),(0,19.2))),emblem('zw'))
f('za',h(R,N),(W,one(poly((0,0),(4,0),(15,20/3),(30,20/3),(30,40/3),(15,40/3),(4,20),(0,20)))),(E,poly((0,0),(1.6,0),(14.2,8),(30,8),(30,12),(14.2,12),(1.6,20),(0,20))),(Y,poly((0,2),(12,10),(0,18))),(K,poly((0,4),(9,10),(0,16))))
f('vu',h(R,G),(K,one(rect(0,7,30,6),poly((0,0),(4.2,0),(15,7),(15,13),(4.2,20),(0,20)))),(Y,one(line(1.4,(-2,-.4),(13.8,10),(-2,20.4)),rect(13,9.3,17,1.4))),emblem('vu'))
f('er',h(G,S),hoist(R,30),emblem('er'));f('ag',plain(R),(W,poly((0,0),(30,0),(15,20))),(B,poly((0,0),(30,0),(21,12),(9,12))),(K,poly((0,0),(30,0),(24.6,7.2),(5.4,7.2))),emblem('ag'));f('sx',h(R,N),hoist(W,13.5),emblem('sx'))
# --- crosses
f('se',cross(B,(Y,4)));f('dk',cross(R,(W,2.9)));f('fi',cross(W,(N,5)));f('no bv sj',cross(R,(W,5),(N,2.5)));f('is',cross(B,(W,4.5),(R,2.2)));f('fo',cross(W,(B,5),(R,2.5)));f('ax',cross(B,(Y,6),(R,2.6)))
f('ch',[(R,SQUARE)],(W,one(rect(13,3.8,4,12.4),rect(8.8,8,12.4,4))));f('gb',fitted(jack(),30,20));f('england',cross(W,(R,4),x=15));f('scotland',plain(B),saltire(W,4))
f('ge',cross(W,(R,4),x=15),emblem('ge'));f('gg',cross(W,(R,5),x=15),emblem('gg'));f('cq',plain(W),(R,one(rect(13,0,4,20),rect(0,8,30,4),rect(0,0,14,9))),emblem('cq'))
f('jm',plain(E),(K,one(poly((0,0),(15,10),(0,20)),poly((30,0),(15,10),(30,20)))),saltire(Y,3.4));f('je',plain(W),saltire(R,2.8),emblem('je'))
f('bi',plain(R),(G,one(poly((0,0),(15,10),(0,20)),poly((30,0),(15,10),(30,20)))),saltire(W,3.2),(W,disc(15,10,5.4)),*[(c,one([star(x,y,r,6,.55) for x,y in((15,7.2),(12.4,11.6),(17.6,11.6))])) for c,r in((E,1.75),(R,1.35))])
f('do',plain(W),(N,one(rect(0,0,12.9,7.9),rect(17.1,12.1,12.9,7.9))),(R,one(rect(17.1,0,12.9,7.9),rect(0,12.1,12.9,7.9))),emblem('do'))
f('dm',plain(E),(Y,one(rect(12.5,0,1.7,20),rect(0,7.5,30,1.7))),(K,one(rect(14.2,0,1.7,20),rect(0,9.2,30,1.7))),(W,one(rect(15.9,0,1.7,20),rect(0,10.9,30,1.7))),emblem('dm'))
# --- a star, a sun or a moon
f('jp',plain(W),(R,disc(15,10,6)));f('bd',plain(E),(R,disc(13.5,10,6.67)));f('pw',plain(S),(Y,disc(13.1,10,6)));f('gl',h(W,R),(R,disc(11.67,10,6.67).intersection(rect(0,0,30,10))),(W,disc(11.67,10,6.67).intersection(rect(0,10,30,10))))
f('la',h(R,N,R,p=(1,2,1)),(W,disc(15,10,4)));f('ne',h(O,W,G),(O,disc(15,10,2.8)));f('in',h(O,W,E),(N,one(ring(15,10,3.1,.5),disc(15,10,.6),[turn(rect(14.93,7.2,.14,5.6),a,15,10) for a in range(0,180,15)])))
f('vn',plain(R),(Y,star(15,10.6,6)));f('so',plain(S),(W,star(15,10.4,4.8)));f('ma',plain(R),(E,line(.8,*[(15+4.4*math.sin(math.radians(144*i)),10.4-4.4*math.cos(math.radians(144*i))) for i in(0,1,2,3,4,5,6)])))
f('gh',h(R,Y,E),(K,star(15,10.3,3.6)));f('cm',v(E,R,Y),(Y,star(15,10.3,3)));f('sn',v(E,Y,R),(E,star(15,10.3,3.4)));f('bf',h(R,G),(Y,star(15,10.3,3.6)));f('mm',h(Y,G,R),(W,star(15,10.9,7.4)));f('sr',h(E,W,R,W,E,p=(2,1,4,1,2)),(Y,star(15,10.4,3.9)))
f('gw',h(Y,G),(R,rect(0,0,10,20)),(K,star(5,10.3,3)));f('cl',h(W,R),(B,rect(0,0,10,10)),(W,star(5,5.3,2.8)));f('tg',h(E,Y,E,Y,E),(R,rect(0,0,12,12)),(W,star(6,6.4,3.8)))
f('tr',plain(R),emblem('tr'));f('tn',plain(R),emblem('tn'));f('pk',plain(E),(W,rect(0,0,7.5,20)),emblem('pk'));f('az',h(S,R,G),(W,one(moon(14,10,3,.83,.17),star(17,10,1.7,8,.5))))
f('ly',h(R,K,G,p=(1,2,1)),(W,one(moon(13.8,10,2.7,.8,.33),star(17,10,1.7,a=-18))));f('dz',v(E,W),(R,one(moon(15,10,5,.8,.25),star(17.4,10,2.4,a=-18))));f('mr',plain(E),(R,one(rect(0,0,30,3),rect(0,17,30,3))),emblem('mr'))
f('mv',plain(R),(E,rect(5,5,20,10)),emblem('mv'));f('sg',h(R,W),emblem('sg'));f('my',stripes(R,W,14),(N,rect(0,0,15,20*8/14)),emblem('my'));f('uz',h(S,W,G),(R,one(rect(0,6.3,30,.7),rect(0,13,30,.7))),(W,one(moon(4,3.2,2.1,.84,.33),[star(6.6+1.7*i,3.2+1.45*j,.62) for j in(-1,0,1) for i in range(1-j,5)])))
f('tw',plain(R),(N,rect(0,0,15,10)),(W,one(disc(7.5,5,1.8),[turn(poly((6.95,2.75),(7.5,1.2),(8.05,2.75)),a,7.5,5) for a in range(0,360,30)])));f('ws',plain(R),(N,rect(0,0,15,10)),emblem('ws'));f('cn',plain(R),emblem('cn'));f('nr',plain(N),(Y,rect(0,9.2,30,1.6)),emblem('nr'))
f('mh',plain(B),(O,poly((0,20),(30,0),(30,4.6))),(W,poly((0,20),(30,4.6),(30,9.2))),emblem('mh'));f('fm',plain(S),emblem('fm'));f('hn',h(N,W,N),(N,one([star(x,y,1.15) for x,y in((15,10),(10.6,8.3),(19.4,8.3),(10.6,11.9),(19.4,11.9))])))
f('ve',h(Y,N,R),emblem('ve'));f('pa',plain(W),(R,rect(15,0,15,10)),(N,rect(0,10,15,10)),(N,star(7.5,5.2,2.7)),(R,star(22.5,15.2,2.7)));f('sy',h(E,W,K),(R,one([star(x,10.2,2.2) for x in(7.5,15,22.5)])))
f('eu',plain(N),(Y,one(around(12,6.67,15,10,lambda x,y:star(x,y,1.11)))));f('cv',h(N,W,R,W,N,p=(6,1,1,1,3)),(Y,one(around(10,4.6,11.25,12.5,lambda x,y:star(x,y,.95)))))
f('cw',plain(N),(Y,rect(0,12.5,30,2.5)),(W,one(star(4.4,3.6,1.7),star(8,6.9,2.2))));f('aw',plain(S),(Y,one(rect(0,13.3,30,1.1),rect(0,15.6,30,1.1))),(W,star(5.2,5.2,3.7,4,.3)),(R,star(5.2,5.2,2.9,4,.28)))
f('kp',h(B,W,R,W,B,p=(3.4,.8,11.6,.8,3.4)),(W,disc(10.6,10,4.4)),(R,star(10.6,10.3,4)));f('ba',plain(N),(Y,poly((7.95,0),(23,0),(23,20))),(W,one([star(5.05+1.875*i,.2+2.5*i,1.2) for i in range(9)])))
f('sb',plain(E),(B,poly((0,0),(30,0),(0,20))),rising(Y,1.8),(W,one([star(x,y,1.35) for x,y in((2.9,3.2),(8.9,3.2),(5.9,5.9),(2.9,8.6),(8.9,8.6))])));f('ar',h(S,W,S),emblem('ar'));f('uy',stripes(W,B,9),(W,rect(0,0,10.8,20/9*5)),emblem('uy'));f('mk',plain(R),emblem('mk'));f('kg',plain(R),emblem('kg'));f('mw',h(K,R,E),emblem('mw'))
f('rw',h(S,Y,E,p=(2,1,1)),emblem('rw'));f('na',plain(G),(N,poly((0,0),(30,0),(0,20))),rising(W,7.4),rising(R,5.6),emblem('na'));f('nu',plain(Y),canton,emblem('nu'));f('kn',plain(R),(G,poly((0,0),(30,0),(0,20))),rising(Y,8.6),rising(K,6.6),emblem('kn'));f('kr',plain(W),(R,disc(15,10,5)),(B,still(turn(one(Point(15,10).buffer(5,12).intersection(rect(9,10,12,6)),Point(17.5,10).buffer(2.5,12)).difference(Point(12.5,10).buffer(2.5,12)),33.7,15,10),15,10)),emblem('kr'))
# --- slanted
f('cg',plain(G),(Y,poly((0,20),(20,0),(30,0),(10,20))),(R,poly((10,20),(30,0),(30,20))));f('tt',plain(R),(W,line(8.4,(-1,-2),(31,22))),(K,line(5.8,(-1,-2),(31,22))));f('tz',plain(S),(G,poly((0,0),(30,0),(0,20))),rising(Y,7.8),rising(K,5.4))
f('cd',plain(S),rising(Y,5.8),rising(R,4),(Y,star(5.2,5.2,3.4)));f('sc',plain(E),(W,poly((0,20),(30,20/3),(30,40/3))),(R,poly((0,20),(20,0),(30,0),(30,20/3))),(Y,poly((0,20),(10,0),(20,0))),(N,poly((0,20),(0,0),(10,0))))
f('bn',plain(Y),(W,poly((0,50/36),(30,350/36),(30,520/36),(0,370/36))),(K,poly((0,220/36*1),(30,520/36),(30,670/36),(0,370/36))),emblem('bn'));f('cf',h(N,W,G,Y),(R,rect(12.5,0,5,20)),(Y,star(5,2.7,2)));f('gf',plain(Y),(G,poly((0,0),(30,0),(30,20))),emblem('gf'))
f('bq',plain(N),(W,poly((0,0),(30,0),(0,20))),(Y,poly((0,0),(12,0),(0,8))),(K,one(ring(8.2,8.8,4.4,.8),[turn(poly((7.2,4.8),(8.2,3.2),(9.2,4.8)),a,8.2,8.8) for a in(0,90,180,270)])),(R,star(8.2,8.8,2.6,6,.577)))
f('gr',stripes(B,W,9),(B,rect(0,0,11.1,20/9*5)),(W,one(rect(4.44,0,2.22,11.1),rect(0,4.44,11.1,2.22))))
f('us um',stripes(R,W,13),(N,rect(0,0,12,20*7/13)),(W,one([star(1+x,1.077*(y+1),.5) for y in range(9) for x in range(0 if y%2==0 else 1,11,2)])))
f('lr',stripes(R,W,11),(N,rect(0,0,20*5/11,20*5/11)),(W,star(50/11,4.9,3)));f('il',plain(W),(B,one(rect(0,2.2,30,2.9),rect(0,14.9,30,2.9),*[line(.7,*[(15+4*math.sin(math.radians(a+t)),10-4*math.cos(math.radians(a+t))) for t in(0,120,240,360,480)]) for a in(0,180)])))
f('to',plain(R),(W,rect(0,0,12.5,10)),(R,one(rect(5.25,1.7,2,6.6),rect(2.95,4,6.6,2))));f('bh',plain(R),(W,poly((0,0),(7.5,0),*[q for i in range(5) for q in((12,4*i+2),(7.5,4*i+4))],(0,20))));f('qa',plain(M),(W,poly((0,0),(8.6,0),*[q for i in range(9) for q in((11.4,20/9*(i+.5)),(8.6,20/9*(i+1)))],(0,20))))
f('au hm',[(N,FIELD),*canton],(W,one(star(7.5,15,3,7,.445),*[star(x,y,1.43,7,.445) for x,y in((22.5,3.33),(18.75,8.75),(25.83,7.4),(22.5,16.67))],star(24,10.8,.9))))
f('nz',ensign(N,'nz'));f('ck',ensign(N,'ck'));f('tv',ensign(S,'tv'));f('wf',plain(R),(W,rect(0,0,12.6,8.4)),french,emblem('wf'));f('tf',plain(N),(W,rect(0,0,12.6,8.4)),french,emblem('tf'));f('re',plain(B),emblem('re'))
PENNON=poly(*[(6.8+(x+17.6)*.2292,(y+4.67)*.2292) for x,y in((-17.6,-4.67),(54,40.15),(12.3,40.15),(51.4,82.6),(-17.6,82.6))])   # Nepal's two pennants
f('np',(N,PENNON),(R,PENNON.buffer(-1.75,join_style='mitre')),emblem('np',6.6))
# --- with a picture
f('ad',v(N,Y,R),emblem('ad'));f('md',v(B,Y,R),emblem('md'));f('mx',v(E,W,R),emblem('mx'));f('gt',v(S,W,S),emblem('gt'));f('va',[(Y,rect(5,0,10,20)),(W,rect(15,0,10,20))],emblem('va',5))
f('vc',v(B,Y,G,p=(1,2,1)),(G,one([poly((x,y-3),(x+1.9,y),(x,y+3),(x-1.9,y)) for x,y in((12.8,8),(17.2,8),(15,13.2))])))
f('nf',v(E,W,E,p=(7,6,7)),emblem('nf'));f('mn',v(R,B,R),emblem('mn'));f('ca',v(R,W,R,p=(1,2,1)),emblem('ca'));f('et',h(E,Y,R),(B,disc(15,10,5)),emblem('et'));f('bo',h(R,Y,E),emblem('bo'));f('ec',h(Y,B,R,p=(2,1,1)),emblem('ec'));f('eg',h(R,W,K),emblem('eg'));f('iq',h(R,W,K),emblem('iq'));f('ir',h(G,W,R),(W,one([rect(x+30/11*i/2,y,.85,.4) for i in range(22) for x in(.3,) for y in(5.6,14)])),emblem('ir'));f('tj',h(R,W,E,p=(2,3,2)),emblem('tj'))
f('bb',v(N,Y,N),(K,one(rect(14.4,5,1.2,10.6),line(1.1,(11.2,6),(11.8,9.6),(13,11.6),(17,11.6),(18.2,9.6),(18.8,6)),poly((13.3,6.4),(15,3.4),(16.7,6.4)),poly((10,7.2),(10.6,4.4),(12.6,6.4)),poly((20,7.2),(19.4,4.4),(17.4,6.4)))))
f('af',v(K,R,E),emblem('af'));f('sa',plain(E),emblem('sa'));f('om',h(W,R,E),(R,rect(0,0,7.5,20)),emblem('om'));f('lb',h(R,W,R,p=(1,2,1)),emblem('lb'));f('kh',h(N,R,N,p=(1,2,1)),emblem('kh'));f('hr',h(R,W,N),emblem('hr'));f('rs',h(R,N,W),emblem('rs'));f('si',h(W,B,R),emblem('si'));f('sk',h(W,B,R),emblem('sk'));f('sm',h(W,S),emblem('sm'))
f('es ea',h(R,Y,R,p=(1,2,1)),emblem('es'));f('pt',plain(R),(E,rect(0,0,12,20)),emblem('pt'));f('me',plain(R),(Y,FIELD.difference(rect(1.3,1.3,27.4,17.4))),emblem('me'));f('al',plain(R),emblem('al'))
SOUTH=[(-600,-132,0.2),(-535,177,0.2),(-625,243,0.18),(-463,132,0.14),(-382,250,0.18),(-404,323,0.16),(228,-228,0.2),(515,258,0.2),(617,265,0.16),(545,323,0.18),(368,477,0.18),(367,551,0.16),(441,419,0.16),(500,382,0.18),(365,405,0.16),(-280,30,0.18),(200,-37,0.16),(0,330,0.2),(85,184,0.18),(0,118,0.18),(-74,184,0.16),(-37,235,0.14),(220,495,0.18),(283,430,0.16),(162,412,0.16),(-295,390,0.2),(0,575,0.12)]   # the 27 stars over Brazil: place and size
f('br',plain(G),(Y,poly((2.55,10),(15,1.7),(27.45,10),(15,18.3))),(N,disc(15,10,5)),(W,still(one(Point(12.62,20).buffer(12.14,24).difference(Point(12.62,20).buffer(11.43,24)).intersection(Point(15,10).buffer(5,12)),[Point(15+x/147,10+y/147).buffer(q,3) for x,y,q in SOUTH]),15,10)));f('py',h(R,W,B),emblem('py'));f('sv',h(B,W,B),emblem('sv'));f('ni',h(B,W,B),emblem('ni'));f('ht',h(N,R),emblem('ht'));f('bz',plain(B),(R,one(rect(0,0,30,1.8),rect(0,18.2,30,1.8))),emblem('bz'))
f('li',h(N,R),emblem('li'));f('mt',v(W,R),emblem('mt'));f('ug',h(K,Y,R,K,Y,R),emblem('ug'));f('ke',h(K,W,R,W,E,p=(6,1,6,1,6)),(W,one(line(.5,(11.6,1.6),(18.4,18.4)),line(.5,(18.4,1.6),(11.6,18.4)),turn(poly((14.4,3.4),(15,0),(15.6,3.4)),-22,15,10),turn(poly((14.4,3.4),(15,0),(15.6,3.4)),22,15,10),lens(3.3,8))),(R,lens(3,7.7)),(K,lens(3,7.7).difference(box(12.9,0,17.1,20)).difference(one(disc(15,10,2.3)))),(W,one(line(.35,(13.6,4.4),(13,10),(13.6,15.6)),line(.35,(16.4,4.4),(17,10),(16.4,15.6)),disc(15,10,.8),affinity.translate(lens(.5,2.4),0,-3.8),affinity.translate(lens(.5,2.4),0,3.8))));f('sz',h(B,Y,R,Y,B,p=(3,1,8,1,3)),emblem('sz'));f('ls',h(N,W,G,p=(3,4,3)),emblem('ls'))
f('lc',plain(S),(W,poly((15,1.9),(21.6,17.6),(8.4,17.6))),(K,poly((15,4.2),(20.6,17.6),(9.4,17.6))),(Y,poly((15,9.8),(21.6,17.6),(8.4,17.6))))
f('ao',h(R,K),emblem('ao'));f('zm',plain(G),(R,rect(19.4,7.4,3.55,12.6)),(K,rect(22.95,7.4,3.5,12.6)),(O,rect(26.45,7.4,3.55,12.6)),emblem('zm'));f('lk',plain(Y),(E,rect(1.2,1.4,4.4,17.2)),(O,rect(5.6,1.4,4.4,17.2)),(M,rect(11.4,1.4,17.4,17.2)),emblem('lk'));f('kz',plain(S),(Y,one(rect(1.3,.8,.35,18.4),rect(3.75,.8,.35,18.4),[ring(2.7,2.2+2.6*i,.85,.4) for i in range(7)],[rect(1.5,3.35+2.6*i,2.4,.3) for i in range(6)])),emblem('kz'))
f('tm',plain(E),(M,rect(3.4,0,5.4,20)),emblem('tm'),emblem('tm2'));f('by',h(R,E,p=(2,1)),(W,rect(0,0,3.45,20)),emblem('by'));f('bt',plain(O),(Y,poly((0,0),(30,0),(0,20))),emblem('bt'));f('wales',h(W,E),emblem('wales'));f('cy',plain(W),emblem('cy'));f('xk',plain(B),emblem('xk'));f('aq',plain(B),emblem('aq'));f('un',plain(S),emblem('un'))
f('im',plain(R),emblem('im'));f('hk',plain(R),emblem('hk'));f('mo',plain(E),emblem('mo'));f('ki',plain(R),emblem('ki'));f('io dg',plain(W),(N,one(*[wave(y,1.6) for y in(1.6,4.9,8.2,11.5,14.8,18.1)])),canton,emblem('io'))
f('gd',plain(R),(E,rect(2.6,2.6,24.8,14.8)),(Y,one(poly((2.6,2.6),(27.4,2.6),(15,10)),poly((2.6,17.4),(27.4,17.4),(15,10)))),(R,disc(15,10,2.7)),(Y,one(star(15,10.2,2.4),[star(x,y,.95) for x in(9.8,15,20.2) for y in(1.6,18.4)])),emblem('gd'))
f('gi',h(W,R,p=(2,1)),emblem('gi'));f('pg',plain(K),(R,poly((0,0),(30,0),(30,20))),emblem('pg'));f('nc',h(B,R,G),emblem('nc'));f('pf',h(R,W,R,p=(1,2,1)),emblem('pf'));f('tk',plain(N),emblem('tk'));f('cc',plain(E),emblem('cc'));f('cx',plain(E),(N,poly((0,0),(30,20),(0,20))),emblem('cx'))
f('as',plain(N),(R,poly((30,0),(0,10),(30,20))),(W,poly((30,1.7),(4.6,10),(30,18.3))),emblem('as'));f('gu',plain(R),(N,rect(1.5,1.4,27,17.2)),emblem('gu'));f('mp',plain(B),emblem('mp'));f('vi',plain(W),emblem('vi'));f('bl',plain(W),emblem('bl'));f('yt',plain(W),emblem('yt'));f('pm',plain(S),emblem('pm'));f('gp',plain(K),emblem('gp'))
for code,colour in(('ac',N),('sh',N),('ta',N),('ai',N),('bm',R),('ky',N),('fk',N),('gs',N),('ms',N),('pn',N),('tc',N),('vg',N),('fj',S)):f(code,ensign(colour,code))

# --- from the field to the cloth
FIELDS={'np':PENNON,'ch':SQUARE,'va':SQUARE}
def lay(shape,x=2.3,y=5.2,w=19.4,t=13.4):
    return transform(shape.segmentize(1.2),lambda p:np.column_stack((x+p[:,0]*w/30,y+p[:,1]*t/20+swell(p[:,0]))))
def cloth(parts,field=FIELD,**at):
    """The parts of a drawing, without its outline."""
    edge=field.buffer(-1.1).buffer(1.1)
    a,b,c,d=field.bounds;i=.45 if field.equals(box(a,b,c,d)) else 0   # the outline covers the edge, so the flag itself is a little smaller
    p,q=1-2*i/(c-a),1-2*i/(d-b)
    return[('w',k,lay(affinity.affine_transform(s.intersection(field if i else edge),[p,0,0,q,a+i-p*a,b+i-q*b]),**at)) for k,s in parts]
def outline(shape,**at):
    q=lay(shape.buffer(-1.1).buffer(1.1),**at)
    return 'M'+'L'.join(f'{a:.2f} {b:.2f}' for a,b in q.exterior.coords[:-1])+'Z'
def flag(code):
    field=FIELDS.get(code,FIELD)
    return[*cloth(F[code],field),('s',outline(field),1.5)]
def on_pole(parts):
    at=dict(x=5.4,y=3.9,w=16.4,t=11.6)
    return[*cloth(parts,**at),('s',outline(FIELD,**at),1.5),('s','M5 2.6V21.8',2)]
RAINBOW=h(R,O,Y,G,B,P)
TRANS=h(S,'Cpink',W,'Cpink',S)
PIRATE=[(K,FIELD),(W,one(stroke(1.6,(8.4,6.6),(21.6,15.4)),stroke(1.6,(21.6,6.6),(8.4,15.4)),[disc(x,y,1.1) for x in(8.2,21.8) for y in(6,7.4,14.6,16)])),(K,disc(15,9,4.9)),(W,one(disc(15,8.4,4),rect(13,10.6,4,3))),(K,one(affinity.scale(disc(13.4,8.6,1.1),1,1.1),affinity.scale(disc(16.6,8.6,1.1),1,1.1),rect(14.7,12.2,.6,1.6)))]
JAPAN=F['jp']
