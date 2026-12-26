"""Every flag, drawn on a field of 30 by 20 and laid on the usual 24 by 24 grid as a piece of cloth.

A flag is a list of (colour, shape) from back to front. All flags share one outline.
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import transform, unary_union

W,K,A,R,M,O,Y,G,E,T,S,B,N,P,U='Cwhite Cblack slate Cred Cmaroon Corange Cyellow Cgreen Cforest Cteal Clight Cblue Cnavy Cpurple Cbrown'.split()
FIELD=box(0,0,30,20)

# --- shapes
rect=lambda x,y,w,h:box(x,y,x+w,y+h)
poly=lambda *p:Polygon(p).buffer(0)
disc=lambda x,y,r,ry=None:affinity.scale(Point(x,y).buffer(1,12),r,ry or r,origin=(x,y))
line=lambda w,*p:LineString(p).buffer(w/2,cap_style='flat',join_style='mitre')
stroke=lambda w,*p:LineString(p).buffer(w/2,6)
ring=lambda x,y,r,w:disc(x,y,r).difference(disc(x,y,r-w))
turn=lambda s,a,x=0,y=0:affinity.rotate(s,a,origin=(x,y))
flip=lambda s,x:affinity.scale(s,-1,1,origin=(x,0))
def star(x,y,r,n=5,k=.42,a=0):
    return Polygon([(x+(r if i%2==0 else r*k)*math.sin(math.pi*i/n+math.radians(a)),y-(r if i%2==0 else r*k)*math.cos(math.pi*i/n+math.radians(a))) for i in range(2*n)])
def moon(x,y,r,a=0,k=.8,d=.38):   # open to the right, or turned by a
    return disc(x,y,r).difference(disc(x+d*r*math.cos(math.radians(a)),y+d*r*math.sin(math.radians(a)),r*k))
def shield(x,y,w,h):
    side=[(w/2*math.cos(t)**.7,h*(-.05+.55*math.sin(t))) for t in[math.pi/2*i/8 for i in range(9)]]
    return Polygon([(x-w/2,y-h/2),(x+w/2,y-h/2)]+[(x+a,y+b) for a,b in side]+[(x-a,y+b) for a,b in side[::-1]]).buffer(0)
def bird(x,y,s,heads=1):   # with spread wings
    half=([(0,-1),(.2,-.95),(.26,-.75),(.16,-.5)] if heads==1 else [(0,-.62),(.12,-.9),(.3,-1),(.46,-.82),(.28,-.7),(.2,-.5)])+[(.42,-.42),(.8,-.86),(1,-.5),(.98,0),(.76,.42),(.5,.3),(.34,.36),(.3,.55),(.5,.74),(.36,.86),(.2,.72),(.24,1),(0,1)]
    return Polygon([(x+a*s,y+b*s) for a,b in half]+[(x-a*s,y+b*s) for a,b in half[::-1]]).buffer(0)
def wreath(x,y,r,w=1.1,gap=70):   # two branches, open at the top
    p=[(x+r*math.sin(math.radians(a)),y-r*math.cos(math.radians(a))) for a in range(gap//2,361-gap//2,8)]
    return stroke(w,*p)
def crown(x,y,w,h):
    return poly((x-w/2,y+h/2),(x-w/2-.3,y-h/2),(x-w/4,y),(x,y-h/2-.3),(x+w/4,y),(x+w/2+.3,y-h/2),(x+w/2,y+h/2))
def tree(x,y,s,rows=3):   # a fir or a cedar
    return unary_union([poly((x,y-s+i*s*.5),(x+s*(.42+.16*i),y-s+(i+1.3)*s*.5),(x-s*(.42+.16*i),y-s+(i+1.3)*s*.5)) for i in range(rows)]+[rect(x-.14*s,y+s*.5,.28*s,s*.6)])
def palm(x,y,s):
    leaf=lambda dx,dy:stroke(.26*s,(x,y-.35*s),(x+dx*.6*s,y+(dy-.28)*s),(x+dx*s,y+(dy+.15)*s))
    return unary_union([leaf(a,b) for a,b in((-.85,-.35),(.85,-.35),(-.6,-.75),(.6,-.75),(0,-.95))]),stroke(.24*s,(x,y-.35*s),(x+.06*s,y+.3*s),(x-.05*s,y+s))
def wave(y,w,x0=0,x1=30,h=.7,n=5):
    return LineString([(x0+(x1-x0)*i/60,y+h*math.sin(2*math.pi*n*i/60)) for i in range(61)]).buffer(w/2,cap_style='flat')
def around(n,r,x,y,make,a=0):   # n things in a circle
    return[make(x+r*math.sin(2*math.pi*i/n+math.radians(a)),y-r*math.cos(2*math.pi*i/n+math.radians(a))) for i in range(n)]
one=lambda *s:unary_union([q for t in s for q in(t if isinstance(t,(list,tuple)) else [t])])

# --- layouts
def bands(down,colours,parts):
    parts=parts or [1]*len(colours);total=sum(parts);at=0;out=[]
    for c,p in zip(colours,parts):
        a,b=at/total,(at+p)/total;at+=p
        out.append((c,box(0,20*a,30,20*b) if down else box(30*a,0,30*b,20)))
    return out
h=lambda *c,p=None:bands(True,c,p)
v=lambda *c,p=None:bands(False,c,p)
plain=lambda c:[(c,FIELD)]
hoist=lambda c,x:(c,poly((0,0),(x,10),(0,20)))   # a triangle at the mast
def cross(field,*lines,x=11):return[(field,FIELD)]+[(c,one(rect(x-w/2,0,w,20),rect(0,10-w/2,30,w))) for c,w in lines]
saltire=lambda c,w,b=(0,0,30,20):(c,one(line(w,(b[0]-3,b[1]-2),(b[2]+3,b[3]+2)),line(w,(b[0]-3,b[3]+2),(b[2]+3,b[1]-2))).intersection(box(*b)))
def jack(x=0,y=0,w=30,t=20,s=1):
    b=(x,y,x+w,y+t);cx,cy=x+w/2,y+t/2
    plus=lambda q:one(rect(cx-q/2,y,q,t),rect(x,cy-q/2,w,q))
    return[(N,box(*b)),saltire(W,4.4*s,b),saltire(R,1.5*s,b),(W,plus(6.6*s)),(R,plus(3.8*s))]
canton=jack(0,0,15,10,.56)
ensign=lambda c,*more:[(c,FIELD),*canton,*[q for p in more for q in(p if isinstance(p,list) else [p])]]
def crest(x,y,w,t,c,*more):return[(W,shield(x,y,w+1.2,t+1.2)),(c,shield(x,y,w,t)),*more]
sun=lambda x,y,r,n=12,k=.62:star(x,y,r,n,k)

F={}
def f(codes,*parts):
    for c in codes.split():F[c]=[q for p in parts for q in(p if isinstance(p,list) else [p])]

# --- stripes only
f('fr bl cp gf gp mf pm re wf yt',v(N,W,R));f('it',v(E,W,R));f('ie',v(G,W,O));f('ci',v(O,W,G));f('be',v(K,Y,R));f('ro',v(B,Y,R));f('td',v(N,Y,R))
f('gn',v(R,Y,G));f('ml',v(G,Y,R));f('ng',v(E,W,E));f('pe',v(R,W,R));f('ic',v(W,B,Y))
f('de',h(K,R,Y));f('nl bq',h(R,W,N));f('lu',h(R,W,S));f('at',h(R,W,R));f('lv',h(M,W,M,p=(2,1,2)));f('ru',h(W,B,R));f('bg',h(W,E,R));f('hu',h(R,W,E))
f('ee',h(B,K,W));f('lt',h(Y,E,R));f('am',h(R,B,O));f('ye',h(R,W,K));f('sl',h(G,W,S));f('ga',h(G,Y,B));f('co',h(Y,B,R,p=(2,1,1)));f('mu',h(R,N,Y,E))
f('id mc',h(R,W));f('pl',h(W,R));f('ua',h(B,Y));f('th',h(R,W,N,W,R,p=(1,1,2,1,1)));f('cr',h(B,W,R,W,B,p=(1,1,2,1,1)));f('gm',h(R,W,B,W,E,p=(6,1,4,1,6)));f('bw',h(S,W,K,W,S,p=(9,1.6,4,1.6,9)))
f('bj',h(Y,R),(E,rect(0,0,12,20)));f('mg',h(R,E),(W,rect(0,0,10,20)));f('ae',h(E,W,K),(R,rect(0,0,8,20)))
f('kw',h(E,W,R),(K,poly((0,0),(8,20/3),(8,40/3),(0,20))))
# --- a triangle at the mast
f('cz',h(W,R),hoist(N,15));f('ps',h(K,W,E),hoist(R,12));f('sd',h(R,W,K),hoist(E,11))
f('jo',h(K,W,E),hoist(R,15),(W,star(5,10,2.2,7,.5)));f('bs',h(T,Y,T),hoist(K,14));f('mq',h(E,K),hoist(R,14))
f('dj',h(S,G),hoist(W,15),(R,star(5.2,10,3)));f('cu',h(B,W,B,W,B),hoist(R,15),(W,star(5.2,10,3.3)));f('pr',h(R,W,R,W,R),hoist(B,15),(W,star(5.2,10,3.3)))
f('st',h(G,Y,G,p=(2,3,2)),hoist(R,8),(K,one(star(14.5,10,2.8),star(23.5,10,2.8))));f('ss',h(K,W,R,W,E,p=(6,1,6,1,6)),hoist(B,14),(Y,star(4.8,10,3.2,5,.42,18)))
f('tl',plain(R),hoist(Y,16),hoist(K,11),(W,star(4,10,2.9,5,.42,-20)));f('gy',plain(E),(W,poly((0,0),(30,10),(0,20))),(Y,poly((0,1.6),(27,10),(0,18.4))),hoist(K,14.5),(R,poly((0,1.8),(12,10),(0,18.2))))
f('ph',h(B,R),hoist(W,16),(Y,one(sun(5.6,10,3.3,8,.5),star(2,3.6,1.2),star(2,16.4,1.2),star(12.8,10,1.2))))
f('eh',h(K,W,E),hoist(R,10),(R,one(moon(18.5,10,2.9),star(20.6,10,1.7))))
f('km',h(Y,W,R,B),hoist(E,15),(W,one(moon(5.6,10,4.2),[star(7.6,y,.95) for y in(7,9,11,13)])))
f('gq',h(G,W,R),hoist(B,8),(A,shield(17,10,4.4,5)),(E,disc(17,9.2,1.4)),(U,rect(16.6,10,.8,2)))
f('mz',h(T,W,K,W,Y,p=(6,1,6,1,6)),hoist(R,13),(Y,star(4.7,10,4)),(W,poly((3.2,10.4),(4.7,9.8),(6.2,10.4),(6.2,11.8),(3.2,11.8))),(K,stroke(.8,(2.8,12),(6.8,7.6))))
f('zw',h(E,Y,R,K,R,Y,E),hoist(K,14.6),(W,poly((0,.9),(13.2,10),(0,19.1))),(R,star(4.6,10,4)),(Y,one(disc(4.6,10.4,1.5,1.7),stroke(1,(4.6,10),(5,7.8)))))
f('za',h(R,B),(W,one(poly((0,0),(4,0),(15,6.4),(30,6.4),(30,13.6),(15,13.6),(4,20),(0,20)))),(E,poly((0,0),(1.8,0),(14,8),(30,8),(30,12),(14,12),(1.8,20),(0,20))),(Y,poly((0,2),(12,10),(0,18))),(K,poly((0,4),(9,10),(0,16))))
f('vu',h(R,E),(K,one(rect(0,7,30,6),poly((0,0),(17,10),(0,20)))),(Y,one(line(1.3,(-2,-1.4),(14.6,10),(-2,21.4)),rect(14,9.3,16,1.4))),(K,poly((0,1.8),(11.8,10),(0,18.2))),(Y,ring(4.6,10,3,1.2)))
f('er',h(G,B),hoist(R,30),(Y,one(wreath(7.6,10,3.9,1.1),stroke(1.1,(7.6,8),(7.6,13)))))
f('ag',plain(R),(W,poly((0,0),(30,0),(15,20))),(S,poly((0,0),(30,0),(21,12),(9,12))),(K,poly((0,0),(30,0),(24.6,7.2),(5.4,7.2))),(Y,sun(15,7.2,5.6,9,.6).intersection(rect(0,0,30,7.2))))
f('sx',h(R,B),hoist(W,15),(Y,ring(5.4,10,3.6,1)),(B,shield(5.4,10,3.2,3.8)))
# --- crosses
f('se',cross(B,(Y,4)));f('dk',cross(R,(W,3)));f('fi',cross(W,(N,4.2)));f('no bv sj',cross(R,(W,5),(N,2.5)));f('is',cross(B,(W,5),(R,2.5)));f('fo',cross(W,(B,5),(R,2.5)));f('ax',cross(B,(Y,6),(R,2.6)))
f('ch',plain(R),(W,one(rect(12.7,4,4.6,12),rect(9,7.7,12,4.6))));f('gb sh ta ac',jack());f('england',cross(W,(R,3.8),x=15));f('scotland',plain(B),saltire(W,3.8))
f('ge',cross(W,(R,3.6),x=15),(R,one([[rect(x-.8,y-2.1,1.6,4.2),rect(x-2.1,y-.8,4.2,1.6)] for x in(6.6,23.4) for y in(4.1,15.9)])))
f('gg cq',cross(W,(R,5),x=15));F['gg']+=[(Y,one(rect(14,3.4,2,13.2),rect(8.4,9,13.2,2),[rect(12.9,y,4.2,1.2) for y in(3.4,15.4)],[rect(x,7.9,1.2,4.2) for x in(8.4,20.4)]))]
F['cq']+=[(R,rect(0,0,13,8)),(Y,one(stroke(1.1,(3,2.6),(10,2.6)),stroke(1.1,(3,5.4),(10,5.4)),disc(9,2,1),disc(9,4.8,1)))]
f('jm',plain(E),(K,one(poly((0,0),(15,10),(0,20)),poly((30,0),(15,10),(30,20)))),saltire(Y,3.6));f('je',plain(W),saltire(R,2.8),(W,disc(15,4.6,3.6)),(R,shield(15,5,4.6,5)),(Y,one(rect(13.7,3.8,2.6,.9),rect(13.7,5.4,2.6,.9),crown(15,1.6,4,1.6))))
f('bi',plain(R),(G,one(poly((0,0),(15,10),(0,20)),poly((30,0),(15,10),(30,20)))),saltire(W,3.4),(W,disc(15,10,5.8)),(R,one(star(15,7,1.9,6,.5),star(12.3,12,1.9,6,.5),star(17.7,12,1.9,6,.5))))
f('do',plain(W),(N,one(rect(0,0,12.8,7.8),rect(17.2,12.2,12.8,7.8))),(R,one(rect(17.2,0,12.8,7.8),rect(0,12.2,12.8,7.8))),(E,wreath(15,10,2.2,.9)),(B,shield(15,10,2,2.4)))
f('dm',cross(E,(Y,5.4),(W,1.9),x=15),(K,one(rect(14.1,0,1.8,20),rect(0,9.1,30,1.8))),(Y,one(rect(12.3,0,1.8,20),rect(0,7.3,30,1.8))),(W,one(rect(15.9,0,1.8,20),rect(0,10.9,30,1.8))),(R,disc(15,10,5.4)),(E,ring(15,10,4.7,1)),(P,one(disc(15,10.6,1.5,2.2),disc(15.4,8.2,1.1))))
# --- a star, a sun or a moon
f('jp',plain(W),(R,disc(15,10,5.8)));f('bd',plain(E),(R,disc(13.6,10,6)));f('pw',plain(S),(Y,disc(13.4,10,6)));f('gl',h(W,R),(R,disc(11.4,10,6.2).intersection(rect(0,0,30,10))),(W,disc(11.4,10,6.2).intersection(rect(0,10,30,10))))
f('la',h(R,N,R,p=(1,2,1)),(W,disc(15,10,4)));f('ne',h(O,W,G),(O,disc(15,10,2.8)));f('in',h(O,W,G),(N,one(ring(15,10,3,.9),[turn(rect(14.75,7.4,.5,5.2),a,15,10) for a in(0,45,90,135)])))
f('il',plain(W),(B,one(rect(0,2.2,30,2.8),rect(0,15,30,2.8),line(1,(15,6.2),(18.3,12),(11.7,12),(15,6.2),(18.3,12)),line(1,(15,13.8),(11.7,8),(18.3,8),(15,13.8),(11.7,8)))));f('vn',plain(R),(Y,star(15,10.4,6.6)));f('so',plain(S),(W,star(15,10.4,5.8)));f('ma',plain(R),(E,one(*[line(1.1,*[(15+5.8*math.sin(math.radians(a)),10.5-5.8*math.cos(math.radians(a))) for a in(144*i,144*i+144)]) for i in range(5)])))
f('gh',h(R,Y,E),(K,star(15,10.3,3.9)));f('cm',v(E,R,Y),(Y,star(15,10.4,3.8)));f('sn',v(E,Y,R),(E,star(15,10.4,3.8)));f('bf',h(R,E),(Y,star(15,10.4,4.4)));f('mm',h(Y,G,R),(W,star(15,10.8,7.4)));f('sr',h(E,W,R,W,E,p=(4,1.6,7,1.6,4)),(Y,star(15,10.3,3.9)))
f('gw',h(Y,G),(R,rect(0,0,10,20)),(K,star(5,10.3,3.6)));f('cl',h(W,R),(B,rect(0,0,10,10)),(W,star(5,5.3,3.4)));f('tg',h(E,Y,E,Y,E),(R,rect(0,0,12,12)),(W,star(6,6.4,4.2)))
f('tr',plain(R),(W,one(moon(11.4,10,5.4),star(18.4,10,3,5,.42,-18))));f('tn',plain(R),(W,disc(15,10,5.8)),(R,one(moon(14.8,10,4.1),star(16.8,10,2.2,5,.42,-18))));f('pk',plain(E),(W,rect(0,0,7.5,20)),(W,one(moon(17.8,10.6,5.6,-40),star(21.6,6.4,2.4,5,.42,18))))
f('az',h(S,R,G),(W,one(moon(13.8,10,2.9),star(17.4,10,1.9,8,.5))));f('ly',h(R,K,E,p=(1,2,1)),(W,one(moon(13.6,10,3.4),star(17.4,10,2.1,5,.42,-18))));f('dz',v(E,W),(R,one(moon(15,10,5.4),star(18,10,2.8,5,.42,-18))))
f('mr',plain(E),(R,one(rect(0,0,30,3.2),rect(0,16.8,30,3.2))),(Y,one(moon(15,8.6,5.4,-90,.92,.34),star(15,7.2,2.3))));f('mv',plain(R),(E,rect(5.6,4.6,18.8,10.8)),(W,moon(15.8,10,3.9,0)))
f('sg',h(R,W),(W,one(moon(5.6,5,3.6),around(5,1.9,9.6,5.1,lambda x,y:star(x,y,1)))));f('my',[(R if i%2==0 else W,rect(0,i*20/9,30,20/9)) for i in range(9)],(N,rect(0,0,15,20/9*5)),(Y,one(moon(5.8,5.6,3.8),star(10.6,5.6,2.9,11,.55))))
f('uz',h(S,W,G),(R,one(rect(0,6.3,30,.8),rect(0,12.9,30,.8))),(W,one(moon(4,3.2,2.3),[disc(x,y,.55) for x,y in((13.4,1.4),(11,3.2),(13.4,3.2),(8.6,5),(11,5),(13.4,5))])))
f('tw',plain(R),(N,rect(0,0,15,10)),(W,one(star(7.5,5,3.9,12,.6))));f('ws',plain(R),(N,rect(0,0,15,10)),(W,one(star(7.5,2,1.3),star(7.5,8,1.6),star(4.6,4.6,1.3),star(10.4,4,1.3),star(8.8,5.6,.9))))
f('cn',plain(R),(Y,one(star(5.4,5.8,3.7),[star(x,y,1.25,5,.42,a) for x,y,a in((10.6,2.2,20),(12.6,4.6,40),(12.6,7.8,0),(10.6,10.2,20))])));f('nr',plain(N),(Y,rect(0,8.8,30,2)),(W,star(7.8,15,3.6,12,.55)))
f('mh',plain(B),(O,poly((0,20),(30,1),(30,5))),(W,poly((0,20),(30,5),(30,9.6))),(W,star(7,6.2,4.6,12,.42)));f('fm',plain(S),(W,one(star(15,3.8,2.2),star(15,16.4,2.2),star(8.4,10.2,2.2),star(21.6,10.2,2.2))))
f('hn',h(B,W,B),(B,one([star(x,y,1.35) for x,y in((15,10),(11,8.3),(19,8.3),(11,11.9),(19,11.9))])));f('ve',h(Y,B,R),(W,one([star(15+6.4*math.sin(math.radians(a)),13.6-5*math.cos(math.radians(a)),1) for a in range(-75,76,25)])))
f('pa',plain(W),(R,rect(15,0,15,10)),(B,rect(0,10,15,10)),(B,star(7.5,5.2,2.9)),(R,star(22.5,15.2,2.9)));f('sy',h(E,W,K),(R,one([star(x,10.2,2.3) for x in(7.5,15,22.5)])))
f('eu',plain(N),(Y,one(around(12,6.4,15,10,lambda x,y:star(x,y,1.25)))));f('cv',h(N,W,R,W,N,p=(10,1.7,1.7,1.7,5)),(Y,one(around(10,4.6,11.2,12.4,lambda x,y:star(x,y,1.05)))));f('ck',ensign(N,(W,one(around(12,4.7,22.5,10,lambda x,y:star(x,y,1.1))))))
f('cw',plain(N),(Y,rect(0,12.4,30,2.6)),(W,one(star(4.4,3.8,1.9),star(8.4,7,2.5))));f('aw',plain(S),(Y,one(rect(0,12.6,30,1.3),rect(0,15.4,30,1.3))),(W,star(5,5.2,4,4,.3)),(R,star(5,5.2,3,4,.28)))
f('kp',h(B,W,R,W,B,p=(3.4,.9,11.4,.9,3.4)),(W,disc(11,10,4.4)),(R,star(11,10.3,3.9)));f('ba',plain(N),(Y,poly((8.4,0),(26.4,0),(26.4,18.6))),(W,one([star(6.6+2.45*i,1.4+2.45*i,1.25) for i in range(8)])))
f('sb',plain(E),(B,poly((0,0),(30,0),(0,20))),(Y,line(1.9,(-3,22),(33,-2))),(W,one([star(x,y,1.35) for x,y in((3,2.8),(9.4,2.8),(6.2,5.4),(3,8),(9.4,8))])))
f('ar',h(S,W,S),(Y,sun(15,10,2.9,12)));f('uy',[(W if i%2==0 else B,rect(0,i*20/9,30,20/9)) for i in range(9)],(W,rect(0,0,12,20/9*5)),(Y,sun(6,5.5,4,10,.55)));f('mk',plain(R),(Y,one([poly((15,10),*(turn(Point(15+q,-8),a,15,10).coords[0] for q in(-w,w))) for a,w in((0,2.2),(56,3),(90,3),(124,3),(180,2.2),(236,3),(270,3),(304,3))])),(R,disc(15,10,4.2)),(Y,disc(15,10,3.3)))
f('kg',plain(R),(Y,sun(15,10,6.4,18,.76)),(R,one(ring(15,10,3.3,.7),line(.6,(12.6,8),(17.4,12)),line(.6,(12.6,12),(17.4,8)))));f('mw',h(K,R,E),(R,sun(15,6.67,5,11,.62).intersection(rect(0,0,30,6.67))))
f('rw',h(S,Y,E,p=(2,1,1)),(Y,sun(23.6,5,2.9,12)));f('na',plain(E),(B,poly((0,0),(30,0),(0,20))),(W,line(7.4,(-3,22),(33,-2))),(R,line(5.2,(-3,22),(33,-2))),(Y,sun(6,5.4,3.1,12,.68)))
f('nu',plain(Y),canton,(Y,one(star(7.5,5.2,1.7),star(3,5.1,1),star(12,5.1,1))));f('kn',plain(R),(G,poly((0,0),(30,0),(0,20))),(Y,line(8.4,(-3,22),(33,-2))),(K,line(6.4,(-3,22),(33,-2))),(W,one(star(9.4,13.6,2.6,5,.42,-20),star(20.4,6.4,2.6,5,.42,-20))))
f('kr',plain(W),(R,disc(15,10,4.6)),(B,one(turn(disc(15,10,4.6).intersection(rect(0,10,30,10)),33,15,10).difference(turn(disc(12.7,10,2.3),33,15,10)),turn(disc(17.3,10,2.3),33,15,10))),(K,one([turn(rect(x-2,y+d,4,.85),a,x,y) for x,y,a in((6,4.2,-56),(24,4.2,56),(6,15.8,56),(24,15.8,-56)) for d in(-1.8,-.4,1)])))
# --- slanted
f('cg',plain(G),(Y,poly((0,20),(20,0),(30,0),(10,20))),(R,poly((10,20),(30,0),(30,20))));f('tt',plain(R),(W,line(8.4,(-1,-2),(31,22))),(K,line(5.6,(-1,-2),(31,22))));f('tz',plain(S),(G,poly((0,0),(30,0),(0,20))),(Y,line(7.6,(-3,22),(33,-2))),(K,line(5,(-3,22),(33,-2))))
f('cd',plain(S),(Y,line(6.4,(-3,22),(33,-2))),(R,line(4.2,(-3,22),(33,-2))),(Y,star(5.2,5.4,3.6)));f('sc',plain(E),(W,poly((0,20),(30,6.6),(30,13.4))),(R,poly((0,20),(20,0),(30,0),(30,6.6))),(Y,poly((0,20),(10,0),(20,0))),(N,poly((0,20),(0,0),(10,0))))
f('bn',plain(Y),(W,poly((0,1.6),(30,13),(30,17),(0,5.6))),(K,poly((0,5),(30,16.4),(30,20),(28.6,20),(0,9.4))),(R,one(moon(15,10.4,4.4,-90,.86,.4),rect(14.4,5,1.2,8),poly((12.2,6.6),(17.8,6.6),(15,4)))))
f('cf',h(N,W,G,Y),(R,rect(12.6,0,4.8,20)),(Y,star(5,2.8,2.1)))
f('gr',[(B if i%2==0 else W,rect(0,i*20/9,30,20/9)) for i in range(9)],(B,rect(0,0,11.2,20/9*5)),(W,one(rect(4.5,0,2.2,11.1),rect(0,4.45,11.2,2.2))))
f('us um',[(R if i%2==0 else W,rect(0,i*20/9,30,20/9)) for i in range(9)],(N,rect(0,0,13.4,20/9*5)),(W,one([disc(x,y,.62) for y,xs in((2,(2.2,5.2,8.2,11.2)),(4.4,(3.7,6.7,9.7)),(6.8,(2.2,5.2,8.2,11.2)),(9.2,(3.7,6.7,9.7))) for x in xs])))
f('lr',[(R if i%2==0 else W,rect(0,i*20/9,30,20/9)) for i in range(9)],(N,rect(0,0,11,20/9*5)),(W,star(5.5,5.9,3.7)))
f('to',plain(R),(W,rect(0,0,13,10)),(R,one(rect(5.4,1.6,2.2,6.8),rect(3.1,3.9,6.8,2.2))));f('bh',plain(R),(W,poly((0,0),(8,0),*[q for i in range(5) for q in((12,4*i+2),(8,4*i+4))],(0,20))));f('qa',plain(M),(W,poly((0,0),(8,0),*[q for i in range(7) for q in((11.4,20/7*(i+.5)),(8,20/7*(i+1)))],(0,20))))
f('au hm',ensign(N,(W,one(star(7.5,15,2.9,7,.46),star(22.5,3.4,1.7,7,.46),star(18.6,8.6,1.7,7,.46),star(26.2,7.4,1.7,7,.46),star(22.5,16.4,1.7,7,.46),star(24.2,11,.9)))));f('nz',ensign(N,(W,one([star(x,y,2.3) for x,y in((22.5,3.6),(18.8,8.6),(26,7.8),(22.5,15.8))])),(R,one([star(x,y,1.5) for x,y in((22.5,3.6),(18.8,8.6),(26,7.8),(22.5,15.8))]))))
f('tv',ensign(S,(Y,one([star(x,y,1.35) for x,y in((17,16.6),(20,14.4),(20,17.6),(22.6,11.6),(23.4,15.2),(25.4,8.4),(26.4,12.4),(27.4,5.4),(23.8,5.8))]))))
# --- with a picture
arms=lambda c,x=15,y=10,s=1:[(Y,shield(x,y,4.6*s,5.4*s)),(c,shield(x,y+.1,2.6*s,3.2*s))]
f('ad',v(B,Y,R),arms(R));f('md',v(B,Y,R),(U,bird(15,10,3.8)),(R,shield(15,10.4,2.2,2.8)));f('mx',v(E,W,R),(U,bird(15,9.4,3)),(G,wreath(15,10.2,3.7,.9,150)));f('gt',v(S,W,S),(G,wreath(15,10,3.4,1)),(Y,rect(13.6,8.4,2.8,3)),(E,disc(15,8,1)))
f('va',v(Y,W),(Y,one(stroke(1.2,(19.8,14.4),(24.4,7)),disc(24.6,6.6,1.5))),(A,one(stroke(1.2,(25.2,14.4),(20.6,7)),disc(20.4,6.6,1.5))),(R,poly((21.2,5.4),(22.5,2.4),(23.8,5.4))))
f('vc',v(B,Y,G,p=(1,2,1)),(G,one([poly((x,y-2.7),(x+1.7,y),(x,y+2.7),(x-1.7,y)) for x,y in((12.7,7.6),(17.3,7.6),(15,12.6))])));f('nf',v(E,W,E,p=(7,6,7)),(E,tree(15,10,6.6)))
f('bb',v(N,Y,N),(K,one(rect(14.4,4.6,1.2,11),line(1.1,(11.4,5.6),(11.9,9.4),(13,11.4),(17,11.4),(18.1,9.4),(18.6,5.6)),poly((13.4,6),(15,3.2),(16.6,6)),poly((10.3,6.8),(11,4.2),(12.6,6)),poly((19.7,6.8),(19,4.2),(17.4,6)))))
f('mn',v(R,B,R),(Y,one(rect(2.4,8.6,1.1,8),rect(6.5,8.6,1.1,8),poly((3.6,8.2),(6.4,8.2),(5,10.2)),disc(5,12.4,1.2),poly((3.6,16.6),(6.4,16.6),(5,14.6)),disc(5,6.4,1.1),poly((4,5),(5,2.4),(6,5)))))
f('ca',v(R,W,R,p=(1,2,1)),(R,one(poly((15,3),(16.3,5.6),(18,4.9),(17.4,8.4),(19.4,6.6),(20,7.8),(22,7.6),(21.2,9.8),(22.2,10.6),(18.6,13.4),(19,14.6),(15.5,14.2),(15.5,17),(14.5,17),(14.5,14.2),(11,14.6),(11.4,13.4),(7.8,10.6),(8.8,9.8),(8,7.6),(10,7.8),(10.6,6.6),(12.6,8.4),(12,4.9),(13.7,5.6)))))
f('et',h(E,Y,R),(B,disc(15,10,5.6)),(Y,star(15,10.3,4.4,5,.3)));f('bo',h(R,Y,E),arms(G,s=.9));f('ec',h(Y,B,R,p=(2,1,1)),(U,bird(15,6.6,3.4)),(S,disc(15,10.6,2.3,3)),(E,disc(15,12,1.8,1.4)))
f('eg',h(R,W,K),(Y,bird(15,10,3.1)));f('iq',h(R,W,K),(E,one(stroke(1,(8,8.4),(8,11.4),(10.8,11.4),(10.8,9)),stroke(1,(13,11.4),(16.4,11.4),(16.4,8.6)),stroke(1,(14.6,8.8),(14.6,11.2)),stroke(1,(18.8,8.4),(18.8,11.4),(22,11.4),(22,9)),disc(20.4,9.2,.6))))
f('ir',h(G,W,R),(R,one(rect(14.55,7,.9,6),[moon(15+i*.5,10,2.7,a,.86,.42) for i,a in((-1,0),(1,180))])));f('tj',h(R,W,E,p=(2,3,2)),(Y,one(crown(15,11.4,4,2.2),around(1,0,15,0,lambda x,y:star(15,7.6,1)),[star(15+4*math.sin(math.radians(a)),11.4-3.8*math.cos(math.radians(a)),.95) for a in(-78,-44,44,78)])))
f('af',v(K,R,E),(W,one(ring(15,10,3.7,1),poly((13.2,11.8),(13.2,9.4),(15,7.8),(16.8,9.4),(16.8,11.8)))));f('sa',plain(E),(W,one(stroke(1,(7,6),(7,10),(10.2,10),(10.2,6.6)),stroke(1,(12.4,5.4),(12.4,10),(15.4,10),(15.4,7)),stroke(1,(17.6,5.4),(17.6,10)),stroke(1,(19.8,6.4),(19.8,10),(23.2,10),(23.2,5.4)),disc(8.6,7,.7),disc(21.5,7.2,.7),stroke(1.1,(8,14.2),(22,14.2)),stroke(1,(20.4,13),(20.4,15.4)))))
f('om',h(W,R,E),(R,rect(0,0,8.4,20)),(W,one(stroke(1,(2.4,2.2),(6,5.8)),stroke(1,(6,2.2),(2.4,5.8)),rect(3.6,1.6,1.2,5))));f('lb',h(R,W,R,p=(1,2,1)),(E,tree(15,9.8,4.4)));f('kh',h(B,R,B,p=(1,2,1)),(W,one(rect(9.6,11.8,10.8,2),[poly((x-1.5,12),(x-1.2,y+1.6),(x,y),(x+1.2,y+1.6),(x+1.5,12)) for x,y in((11.4,8),(15,6),(18.6,8))])))
f('hr',h(R,W,B),(W,shield(15,10,7.4,9)),(R,one([rect(11.9+1.55*i,6+1.55*j,1.55,1.55) for i in range(4) for j in range(5) if (i+j)%2==0]).intersection(shield(15,10,6.4,8))),(S,rect(11.9,4,6.2,1.4)))
f('rs',h(R,N,W),(W,bird(11.4,9.8,4.6,2)),(R,shield(11.4,10.2,2.8,3.4)));f('si',h(W,B,R),(W,shield(8.4,6.6,5.8,6.8)),(B,shield(8.4,6.6,4.6,5.6)),(W,poly((6.6,8.2),(7.6,6.4),(8.4,5),(9.2,6.4),(10.2,8.2))));f('sk',h(W,B,R),(W,shield(10,10,8.6,10.6)),(R,shield(10,10,7.2,9.2)),(W,one(rect(9.4,6.4,1.2,6),rect(7.8,7.4,4.4,1.1),rect(7.2,9.4,5.6,1.2))),(B,disc(10,13.6,2.6,1.5).intersection(shield(10,10,7.2,9.2))))
f('sm',h(W,S),(G,wreath(15,10.4,3.8,1)),(Y,crown(15,5,3.4,1.8)),(B,shield(15,10.4,4,4.8)),(W,one(rect(13.7,10,.8,2),rect(14.7,9,.8,3),rect(15.7,10,.8,2))));f('es ea',h(R,Y,R,p=(1,2,1)),(R,shield(9.4,10.4,4,5.2)),(W,rect(9.4,10.4,1.5,1.6)),(M,one(crown(9.4,6.8,3.4,1.3),rect(6.2,8.4,.9,4.6),rect(11.7,8.4,.9,4.6))))
f('pt',plain(R),(E,rect(0,0,12,20)),(Y,ring(12,10,5.2,1.3)),(W,shield(12,10,5.6,6.6)),(R,shield(12,10,4.6,5.6)),(W,shield(12,10,2.8,3.6)),(B,one(disc(12,9,.6),disc(12,10.8,.6))));f('me',plain(R),(Y,FIELD.difference(rect(1.7,1.7,26.6,16.6))),(Y,bird(15,10,5.6,2)),(B,shield(15,10.4,2.6,3.2)));f('al',plain(R),(K,bird(15,10,6.6,2)))
f('br',plain(G),(Y,poly((2.4,10),(15,1.9),(27.6,10),(15,18.1))),(B,disc(15,10,4.6)),(W,ring(12.4,17,8.8,1.3).intersection(disc(15,10,4.6))));f('py',h(R,W,B),(E,ring(15,10,2.8,.9)),(Y,star(15,10.2,1.6)));f('sv',h(B,W,B),(G,ring(15,10,2.8,.9)),(B,poly((13.6,11),(15,8.6),(16.4,11))));f('ni',h(B,W,B),(S,ring(15,10,2.9,.8)),(G,poly((13.3,11.2),(15,8.2),(16.7,11.2))))
f('ht',h(B,R),(W,rect(9.8,5.4,10.4,9.2)),(E,one(palm(15,9.6,3)[0],disc(15,13,3.6,1.1))),(U,palm(15,9.6,3)[1]));f('bz',plain(B),(R,one(rect(0,0,30,2.3),rect(0,17.7,30,2.3))),(W,disc(15,10,6)),(E,ring(15,10,5.2,1.1)),(Y,shield(15,10.4,3.8,4.4)),(E,disc(15,7.8,1.8,1.2)))
f('li',h(B,R),(Y,one(crown(7.6,5.6,5.4,3),rect(4.9,7.6,5.4,1.2),disc(7.6,3,.8))));f('mt',v(W,R),(A,one(rect(3.6,2.1,1.7,5.6),rect(1.65,4.05,5.6,1.7))),(R,disc(4.45,4.9,.7)));f('ug',h(K,Y,R,K,Y,R),(W,disc(15,10,3.7)),(K,one(disc(14.6,10.8,1.7,1.3),stroke(.8,(15.6,10.4),(16.2,8)),stroke(.6,(14.6,11),(14.6,13)))),(R,disc(16.4,7.7,.65)))
f('ke',h(K,W,R,W,E,p=(6,1,6,1,6)),(W,one(stroke(.8,(11.4,4),(18.6,16)),stroke(.8,(18.6,4),(11.4,16)))),(R,disc(15,10,3.1,5.4)),(K,one(poly((11.9,10),(12.6,6.8),(13.7,10),(12.6,13.2)),poly((18.1,10),(17.4,6.8),(16.3,10),(17.4,13.2)))),(W,one(disc(15,10,.8),rect(14.6,6,.8,1.8),rect(14.6,12.2,.8,1.8))))
f('sz',h(B,Y,R,Y,B,p=(3,1,8,1,3)),(Y,one(stroke(.8,(5,7.2),(25,7.2)),stroke(.8,(5,12.8),(25,12.8)))),(W,disc(15,10,6.4,3.4)),(K,disc(15,10,6.4,3.4).intersection(rect(0,0,14.4,20))),(K,one(rect(16.4,8.6,.9,2.8),rect(18.4,8.8,.9,2.4))),(W,one(rect(10.6,8.8,.9,2.4),rect(12.4,8.6,.9,2.8))))
f('ls',h(B,W,E,p=(3,4,3)),(K,one(poly((15,6.2),(18.6,12.4),(11.4,12.4)),disc(15,12.2,4.2,1.1),disc(15,6.2,.9))));f('lc',plain(S),(W,poly((15,2.4),(22,17.4),(8,17.4))),(K,poly((15,4.6),(20.9,17.4),(9.1,17.4))),(Y,poly((15,10.6),(21,17.4),(9,17.4))))
f('ao',h(R,K),(Y,one(ring(15,10,4.7,1.5).intersection(poly((15,10),(15,0),(30,0),(30,20),(9,20))),stroke(1.4,(11,8.4),(19.4,14.6)),star(14,8.4,2))));f('zm',plain(G),(R,rect(18.6,8,3.8,12)),(K,rect(22.4,8,3.8,12)),(O,rect(26.2,8,3.8,12)),(O,poly((18.6,2.4),(22.6,3.8),(24.2,3),(25.6,3.8),(29.4,2.4),(27.8,5.2),(25,6.2),(22.6,5.6),(20,4.8))))
f('lk',plain(Y),(E,rect(1.6,1.8,3.6,16.4)),(O,rect(5.2,1.8,3.6,16.4)),(M,rect(10.4,1.8,18,16.4)),(Y,one(disc(16.6,7,2.1),poly((15.6,8),(18,7.6),(24,8.4),(25,10),(24.8,12.4),(26,15.2),(23.6,15.2),(22.4,12.4),(19.4,12.2),(18.6,15.2),(16.2,15.2),(16.6,12)),stroke(1,(24.6,9.2),(26.8,8),(26,5.4),(24.4,5.4)),stroke(1.3,(16,9.8),(13.4,10.4),(13,9)),line(1,(12.9,11.4),(12.9,3.6)))))
f('kz',plain(S),(Y,one(sun(16.4,7.6,4,14,.72),poly((8.4,8.6),(11.6,13),(16.4,14),(21.2,13),(24.4,8.6),(23.4,13.4),(19.6,15.8),(16.4,17.4),(13.2,15.8),(9.4,13.4)),[poly((3,y-1.7),(4.5,y),(3,y+1.7),(1.5,y)) for y in(2.6,6.3,10,13.7,17.4)])))
f('tm',plain(E),(M,rect(3,0,6,20)),(Y,one([poly((6,y-1.9),(7.9,y),(6,y+1.9),(4.1,y)) for y in(2.6,7.5,12.4,17.3)])),(W,one(moon(15,5.8,3.6,-30),[star(x,y,.95) for x,y in((17.6,2.6),(19.8,3.6),(18,5),(20.4,6),(18.6,7.4))])))
f('by',h(R,E,p=(2,1)),(W,rect(0,0,5,20)),(R,one([poly((2.5,y-2.2),(4.4,y),(2.5,y+2.2),(.6,y)).difference(poly((2.5,y-.9),(3.3,y),(2.5,y+.9),(1.7,y))) for y in(2.4,7.5,12.6,17.7)])))
f('bt',plain(O),(Y,poly((0,0),(30,0),(0,20))),(W,one(stroke(2.4,(4.6,13.6),(6.6,16),(9.6,15.4),(10.8,12.4),(12.8,10.6),(15.6,11.8),(17.8,11),(18.8,8),(21,6)),poly((19.4,5.6),(21.4,3.2),(22.6,4),(25,3.4),(26.8,4.8),(24.8,5.6),(26.4,7),(23.4,7.6),(21,7.6)),[stroke(1.1,a,b,c) for a,b,c in(((9.4,15.4),(12.4,16.8),(14,15.8)),((11.4,11.4),(9.4,9.4),(7.6,10)),((17.8,10.8),(20.6,12.6),(22.4,11.6)),((18.4,8.4),(16.2,6.6),(14.2,7.2)))])))
f('wales',h(W,E),(R,one(
 poly((3.6,6.8),(6.4,4.6),(7.4,3),(8.2,4.8),(10,6.6),(10.6,9),(14,9),(18.4,9.4),(21,11),(21.4,13),(17.6,13.2),(13.6,12.6),(10,13),(7.6,11.4),(7.4,8.6),(4.4,8.8)),   # head and body
 poly((11.6,9.6),(12.2,2.4),(14.6,4),(17.4,2.2),(18,4.6),(20.4,4.6),(17,9.8)),   # wing
 stroke(1.3,(20.6,12),(23.4,12.6),(25,10.6),(23.6,8.4),(25.8,5.8)),poly((24.2,6),(26.8,3),(27.4,7)),   # tail
 stroke(1.5,(9.4,11.6),(6.2,11.2),(4.4,12.6)),stroke(1.5,(10.6,12),(9.6,15),(8,16.8)),stroke(1.5,(18.4,12.4),(16.4,14.8),(15,16.8)),stroke(1.5,(20.2,12.2),(21.6,14.6),(21,16.8)))))
f('cy',plain(W),(O,poly((8,10.6),(8.6,8.4),(11,8),(12.4,6.4),(16,6.6),(19,5.2),(22.6,3.4),(19.6,6.8),(19.4,8.8),(16.4,10),(14.6,12),(11.2,12.4),(9.6,11.6))),(E,one(stroke(1.1,(9.8,14),(12,16),(14.6,16.6)),stroke(1.1,(20.2,14),(18,16),(15.4,16.6)))))
f('xk',plain(B),(Y,poly((14.2,7),(16.2,7.8),(19.4,10.8),(18.4,13.2),(16,13.8),(15,17.4),(13.8,14.6),(11.4,13),(11,10.2),(13.2,9.6))),(W,one([star(15+(i-2.5)*2.7,4.8-1.2*math.cos((i-2.5)*.5),1.25) for i in range(6)])))
f('aq',plain(B),(W,poly((9,5),(9.8,7.6),(12,7.4),(12.6,5),(16.4,3.8),(20.8,5),(22.8,8.6),(22,12.6),(18.8,16),(15.6,16.2),(15,14.2),(11.4,13.8),(9.6,11.2),(9.6,9),(7.6,7.2))));f('un',plain(S),(W,one(wreath(15,10,6.2,1.3),ring(15,9.6,3.9,.9),rect(14.65,6,.7,7.2),rect(11.4,9.25,7.2,.7))))
f('im',plain(R),(W,one([turn(one(stroke(1.7,(15,10),(15.6,5.4),(20,4.4)),stroke(1.4,(20,4.4),(20.6,2.8))),a,15,10) for a in(0,120,240)])));f('hk',plain(R),(W,one([turn(disc(15,6,2.1,3.1),a,15,10) for a in range(0,360,72)])),(R,one(disc(15,10,.9),[turn(disc(15.4,5.8,.45,1.5),a,15,10) for a in range(0,360,72)])))
f('mo',plain(E),(W,one(poly((15,6.4),(17.2,9.8),(15,13.2),(12.8,9.8)),poly((9.8,8),(12.8,9.8),(14.2,13.2),(10.8,12.4)),poly((20.2,8),(17.2,9.8),(15.8,13.2),(19.2,12.4)),rect(10.6,14.2,8.8,.9),rect(12,16,6,.9))),(Y,one(star(15,3.4,1.7),star(10.8,4.8,1.1),star(19.2,4.8,1.1))))
f('ki',plain(R),(Y,sun(15,10.6,4.6,14,.68)),(B,rect(0,10.6,30,9.4)),(W,one(*[wave(y,1.2) for y in(12.2,15,17.8)])),(Y,poly((10,3.4),(14,2.6),(15,3.6),(16,2.6),(20,3.4),(16.4,4.4),(15,5.6),(13.6,4.4))))
f('io dg',plain(W),(B,one(*[wave(y,1.5) for y in(1.6,4.8,8,11.2,14.4,17.6)])),canton,(E,palm(22.5,9.6,4.6)[0]),(U,palm(22.5,9.6,4.6)[1]))
f('gd',plain(R),(E,one(poly((3,3),(15,10),(3,17)),poly((27,3),(15,10),(27,17)))),(Y,one(poly((3,3),(27,3),(15,10)),poly((3,17),(27,17),(15,10)))),(R,disc(15,10,3.2)),(Y,one(star(15,10.2,2.6),[star(x,y,1.2) for x in(7.5,15,22.5) for y in(1.5,18.6)],disc(6.4,10,1.1,1.7))))
f('gi',h(W,R,p=(2,1)),(R,one(rect(8,7.6,14,4.8),rect(8.4,4.8,3,3),rect(13.4,3.2,3.2,5),rect(18.6,4.8,3,3))),(Y,one(rect(14.4,9.4,1.2,6),disc(15,16,1.5))),(K,one(rect(10,9.6,1.6,2.8),rect(18.4,9.6,1.6,2.8))))
f('np',(N,poly((3.6,0),(23,10),(13,10),(22.4,20),(3.6,20))),(R,poly((5,2.3),(17.7,8.7),(9.8,8.7),(19.2,18.7),(5,18.7))),(W,one(moon(8.6,6,2.2,-90,.85,.5),star(8.8,14.4,2.7,12,.6))))
f('pg',plain(K),(R,poly((0,0),(30,0),(30,20))),(Y,one(disc(20.4,5.4,1.9,1.4),disc(18.6,3.9,1),poly((16.4,3.9),(18.6,3.3),(18.4,4.6)),poly((20,4.4),(23.4,1.4),(24.4,3.8),(22.4,6)),[stroke(1,(21,5.8),(24,6.4+i*.7),(27.6-i*1.3,7+i*1.8)) for i in range(3)])),(W,one(star(5.8,9.4,1.4),star(5.8,17.2,1.7),star(3,12.8,1.4),star(9,12.2,1.4),star(7.4,14.2,.9))))
f('nc',h(B,R,E),(Y,disc(11,10,6)),(K,one(ring(11,10,6,.8),rect(10.5,5.4,1,9.2),disc(11,8,1.4,1),disc(11,10.6,1.8,1),disc(11,13.2,1.2,.8))));f('pf',h(R,W,R,p=(1,2,1)),(Y,disc(15,10,4.1).intersection(rect(0,0,30,10))),(B,disc(15,10,4.1).intersection(rect(0,10,30,10))),(R,poly((11.6,10.6),(18.4,10.6),(17.4,12.4),(12.6,12.4))),(R,rect(14.6,6.8,.9,4)))
f('tk',plain(N),(Y,one(poly((10,14),(24.6,4),(25.6,8),(24.6,14)),poly((8,15),(27.4,15),(25.4,16.8),(10.4,16.8)))),(W,one([star(x,y,1.2) for x,y in((3,7.6),(5.6,3.6),(5.8,11.4),(8.8,6.4))])))
f('tf',plain(N),(W,rect(0,0,12.6,8.6)),(N,rect(0,0,4,8)),(W,rect(4,0,4,8)),(R,rect(8,0,4,8)),(W,one(rect(19,8.2,7,1.5),rect(21.75,8.2,1.5,6.6),star(22.5,17.4,1.3),star(18.4,12.4,1.3),star(26.6,12.4,1.3),star(19.6,15.6,1.1),star(25.4,15.6,1.1))))
f('cc',plain(E),(Y,one(disc(5.4,5.4,3.6),moon(14.2,10,3.4),star(16.2,10.4,1.1),star(23.4,3.8,1.3),star(20.6,8.4,1.3),star(26.4,7.6,1.3),star(23.4,15.6,1.6),star(24.8,10.6,.9))),(E,one(*palm(5.4,5.4,2.5))));f('cx',plain(G),(B,poly((0,0),(30,20),(0,20))),(Y,one(disc(15,10,3),poly((19.6,5.4),(22.6,5.8),(26.6,2.4),(25,6.4),(27.4,8.8),(23.2,7.8)))),(G,poly((13.4,9),(15.4,8.6),(16.6,10),(15.4,11.6),(14.2,10.8))),(W,one(star(5.8,9.6,1.2),star(3,13,1.2),star(8.4,12.4,1.2),star(5.8,17.2,1.5),star(7.4,14.4,.8))))
f('as',plain(N),(R,poly((30,0),(0,10),(30,20))),(W,poly((30,1.8),(4.6,10),(30,18.2))),(U,poly((14.6,9.6),(17.6,8.6),(20,9),(27.4,4.6),(27.8,9.4),(24.6,12.4),(22,12.2),(20,13.8),(19,11.4))),(Y,stroke(1.1,(19.4,14.4),(24.6,13.4))))
f('gu',plain(R),(N,rect(1.4,1.4,27.2,17.2)),(R,poly((15,3),(19.4,10),(15,17),(10.6,10)).buffer(.6)),(S,poly((15,4.2),(18.4,10),(15,15.8),(11.6,10)).buffer(.2)),(Y,disc(15,13.4,2,1.5)),(E,one(palm(15,9.4,2.6)[0])),(U,palm(15,9.4,2.6)[1]))
f('mp',plain(B),(G,ring(15,10,6.8,1.8)),(A,poly((13.2,16),(13.6,8),(16.4,8),(16.8,16))),(W,star(15,9.4,4.8)));f('vi',plain(W),(Y,bird(15,10,6.4)),(W,shield(15,10.8,4,5)),(R,one(*[rect(13.4+1.3*i,10,.65,3) for i in range(3)])),(B,rect(13,8.3,4,1.7)),(B,one(line(1.2,(3,7.4),(5,12.8),(7,7.4)),rect(24.6,7.4,1.3,5.4))))
# --- the British ensigns with their shields
f('ai',ensign(N,crest(22.5,10,6.4,8,W,(S,shield(22.5,10,6.4,8).intersection(rect(0,11.8,30,9))),(O,ring(22.5,9.4,2.2,1.2)))))
f('bm',ensign(R,crest(22.5,10,6.4,8,W,(R,shield(22.5,10.2,4,5.2)),(G,shield(22.5,10,6.4,8).intersection(rect(0,12.2,30,9))))))
f('ky',ensign(N,crest(22.5,10.4,6.4,8,W,(R,rect(19.3,6.4,6.4,2.4)),(B,one(wave(10.4,1,19.5,25.5,.4,2),wave(12.4,1,20.3,24.7,.4,2))))))
f('fk',ensign(N,crest(22.5,10,6.6,8.4,B,(E,rect(19.2,7.8,6.6,1.6)),(W,one(disc(22.5,7.4,1.7,1.1),wave(12,1,20,25,.4,2))))))
f('gs',ensign(N,(W,shield(22.5,10,6,7.4)),(E,shield(22.5,10,4.8,6.2)),(Y,one(star(22.5,9.6,1.8),crown(22.5,4.4,4,1.8))),(U,one(rect(18,8,1.2,5),rect(25.8,8,1.2,5)))))
f('ms',ensign(N,crest(22.5,10,6.4,8,S,(U,shield(22.5,10,6.4,8).intersection(rect(0,12,30,9))),(E,one(disc(22.2,8,.9),rect(21.4,8.8,1.6,4))),(K,one(rect(24,6.8,.8,5.4),rect(23.2,8,2.4,.8))))))
f('pn',ensign(N,(G,wreath(22.5,8.6,4.4,1.1,150)),(B,shield(22.5,11,5.4,7)),(E,poly((20.4,12),(22.5,7.8),(24.6,12),(22.5,14.6))),(Y,one(rect(22,9.4,1,3.4),crown(22.5,5,3,1.8)))))
f('tc',ensign(N,crest(22.5,10,6.4,8,Y,(P,disc(20.9,8.4,1.1,.9)),(R,disc(24.1,8.6,1,1.3)),(G,rect(21.8,10.6,1.4,2.4)))))
f('vg',ensign(N,crest(22.5,10,6.4,8,G,(W,one(disc(22.5,7.8,.9),poly((21.5,8.8),(23.5,8.8),(23.9,12.8),(21.1,12.8)))),(Y,one([disc(x,y,.55) for x in(20.4,24.6) for y in(7.4,9.2,11)])))))
f('fj',ensign(S,crest(22.5,10,6.4,8,W,(R,one(rect(19.3,6,6.4,2.4),rect(22,8,1,5.6),rect(19.6,10,5.8,1))),(E,disc(20.8,9.3,.7)),(Y,disc(24.2,7.2,.9,.5)))))

# --- from the field to the cloth
WAVE=lambda x:.62*math.sin(2*math.pi*x/30-.5)
def lay(shape,x=2.3,y=5.2,w=19.4,t=13.4):
    return transform(lambda a,b:(x+a*w/30,y+b*t/20+WAVE(a)),shape.segmentize(1.2))
def cloth(parts,field=FIELD,**at):
    """The parts of a drawing, without its outline."""
    edge=field.buffer(-1.1).buffer(1.1)
    return[('w',c,lay(s.intersection(edge),**at)) for c,s in parts]
def outline(shape,**at):
    q=lay(shape.buffer(-1.1).buffer(1.1),**at)
    return 'M'+'L'.join(f'{a:.2f} {b:.2f}' for a,b in q.exterior.coords[:-1])+'Z'
NEPAL=F['np'][0][1]
def flag(code):
    field=NEPAL if code=='np' else FIELD
    return[*cloth(F[code],field),('s',outline(field),1.5)]
def on_pole(parts):
    at=dict(x=5.4,y=3.9,w=16.4,t=11.6)
    return[*cloth(parts,**at),('s',outline(FIELD,**at),1.5),('s','M5 2.6V21.8',2)]
RAINBOW=h(R,O,Y,G,B,P)
TRANS=h(S,'Cpink',W,'Cpink',S)
PIRATE=[(K,FIELD),(W,one(stroke(1.6,(8.4,6.6),(21.6,15.4)),stroke(1.6,(21.6,6.6),(8.4,15.4)),[disc(x,y,1.1) for x in(8.2,21.8) for y in(6,7.4,14.6,16)])),(K,disc(15,9,4.9)),(W,one(disc(15,8.4,4),rect(13,10.6,4,3))),(K,one(disc(13.4,8.6,1.1,1.2),disc(16.6,8.6,1.1,1.2),rect(14.7,12.2,.6,1.6)))]
JAPAN=F['jp']
