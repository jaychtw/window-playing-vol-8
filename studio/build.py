"""Window Playing VIII. Coordinates in hundredths of a unit, positive depth toward viewer."""
import bpy, bmesh, os, sys, time
from math import *
from mathutils import Vector as V, Matrix
from collections import defaultdict
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
folder=os.path.dirname(os.path.abspath(__file__))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def collection(n):
 c=bpy.data.collections.new(n);sc.collection.children.link(c);return c
body=collection('01  /  UX-02-93     •     hard surfaces')
rigs=collection('02  /  KINEMATICS')
stage=collection('03  /  PHOTOGRAPHY')
def finish(n,c,metal,rough,coat=0,light=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.metallic=metal;m.roughness=rough;m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF').inputs
 for k,x in [('Base Color',(*c,1)),('Metallic',metal),('Roughness',rough),('Coat Weight',coat),('Coat Roughness',.165),('Emission Color',(*c,1)),('Emission Strength',light)]:b[k].default_value=x
 return m

M=finish('01  Satin NT-1',(.45,.48,.51),.85,.32,.15)
T=finish('02  Bright steel',(.69,.72,.75),.88,.25)
S=finish('03  Titanium',(.28,.31,.34),.8,.36)
K=finish('04  Graphite',(.062,.069,.077),.7,.34)
N=finish('05  Rubber',(.009,.012,.016),.2,.53)
E=finish('06  Amber optics',(.72,.217,.018),.61,.23,.36,.33)
L=finish('07  Yellow filament',(1,.56,.04),.12,.17,.22,3)
D=finish('08  Dorsal array',(.56,.58,.6),.84,.3)
P=finish('09  Plasma port',(.45,.04,.01),.34,.32)
J=finish('10  Jet vanes',(.092,.12,.16),.76,.4)
U=.01
joints={}; buffers={}
def vec(p):return V((s*p[0],-p[1],p[2]))*U
def plus(p,q):return tuple(V(p)+V(q))
def step(p,n,l):return tuple(V(p)+V(n).normalized()*l)
def joint(n,p,par=None,length=12):
 global active
 active=n+suffix;joints[active]=(vec(p),par,length);return active
def mesh(mat,vs,fs,b=0,smooth=False):
 key=(active,mat,b,smooth)
 v,f=buffers.setdefault(key,([],[]));k=len(v)
 v.extend(vec(p) for p in vs);f.extend(tuple(i+k for i in face) for face in fs)
def shell(m,rings,b=0,sm=True):
 n=len(rings[0]);vs=sum(rings,[]);fs=[tuple(range(n))[::-1],tuple(range(len(vs)-n,len(vs)))]
 for k in range(0,len(vs)-n,n):
  for i in range(n):
   j=(i+1)%n;fs.append((k+i,k+j,k+j+n,k+i+n))
 mesh(m,vs,fs,b,sm)
def signpow(x,e):return copysign(abs(x)**e,x)
def lathe(m,rows,b=.6,e=.86,n=48,fn=None):
 # cross sections z, radius x, radius depth, centre x, centre depth, optional slope x & y
 rings=[]
 for row in rows:
  z,w,d,x,y,sl,tilt=(tuple(row)+(0,)*6)[:7];ring=[]
  for i in range(n):
   a=tau*i/n;u=signpow(sin(a),e);v=signpow(cos(a),e)
   p=(x+w*u,y+d*v,z+u*sl+v*tilt)
   ring.append(fn(*p) if fn else p)
  rings.append(ring)
 shell(m,rings,b)
def frame(n):
 n=V(n).normalized();a=V((0,0,1)) if abs(n.z)<.9 else V((0,1,0))
 u=a.cross(n).normalized();return u,n.cross(u),n
F=(0,1,0);X=(1,0,0);Z=(0,0,1)
def disk(m,p,n,r,h,b=.35,count=32):
 u,v,w=frame(n)
 shell(m,[[V(p)+u*(r*cos(i*tau/count))+v*(r*sin(i*tau/count))+w*k for i in range(count)] for k in (-h/2,h/2)],b,count>10)
def rod(m,p,q,r,b=.28,count=20):
 disk(m,(V(p)+V(q))*.5,V(q)-V(p),r,(V(q)-V(p)).length,b,count)
def orb(m,p,d,n=36):
 lathe(m,[(p[2]+d[2]*sin(t),d[0]*cos(t),d[1]*cos(t),p[0],p[1]) for t in [-1.55]+[pi*i/20 for i in range(-9,10)]+[1.55]],0,1,n)
def panel(m,points,depth,b=.6):
 shell(m,[list(points),[plus(p,depth) for p in points]],b,False)
def plate(m,pts,y,h,b=.65):
 panel(m,[(x,y(x,z) if callable(y) else y,z) for x,z in pts],(0,-h,0),b)
def side(m,pts,x,h,b=.65):
 panel(m,[(x(y,z) if callable(x) else x,y,z) for y,z in pts],(-h,0,0),b)
def box(m,p,dim,b=.5,rot=(0,0,0)):
 from mathutils import Euler
 mat=Euler(tuple(map(radians,rot))).to_matrix()
 w,d,h=[v*.5 for v in dim]
 shell(m,[[V(p)+mat@V((i*w,j*d,k*h)) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for k in [-1,1]],b,False)
def beam(m,p,q,w,d,b=.4,normal=F):
 t=(V(q)-V(p)).normalized();u=t.cross(V(normal)).normalized()*w*.5;v=t.cross(u).normalized()*d*.5
 shell(m,[[V(k)+u*i+v*j for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for k in (p,q)],b,False)
def seam(m,ps,r=.35):
 for a,c in zip(ps,ps[1:]):rod(m,a,c,r,.03,10)
def bolt(p,n,r=1):
 disk(K,p,n,r,.35,.09,16);disk(T,step(p,n,.19),n,r*.75,.3,.07,12);disk(N,step(p,n,.35),n,r*.37,.07,.01,6)
def both():
 global s,suffix
 for s,suffix in [(1,'.L'),(-1,'.R')]:yield s
def mid():
 global s,suffix
 s=1;suffix=''
mid()
def bore(p,n,r,light=K):
 for t,rad,m,h in [(0,1,S,.23),(.12,.91,T,.09),(.17,.82,N,.07),(.20,.63,K,.05),(.23,.54,light,.04)]:
  disk(m,step(p,n,t*r),n,r*rad,h*r,.025*r,32)
def blade(p,d,w,h,l,mat=D):
 # ridge, swept leading edge and broad root
 u=V(X);v=V(d).normalized();a=v.cross(u).normalized();p=V(p)
 rings=[]
 for t,k,shift in [(-.15,1,0),(.16,1,0),(.81,.8,.1),(1,.32,.16)]:
  rings.append([p+v*(h*t)+u*(i*w*k)+a*((j*k+shift)*l) for i,j in [(0,-.55),(.49,-.32),(.49,.31),(0,.55),(-.49,.31),(-.49,-.32)]])
 shell(mat,rings,.52,False)
def profile(mat,rows,b=.45):
 # longitudinal sections, crown to keel
 shell(mat,[[(w*i,y,z+(top-z)*j) for i,j in [(0,1),(.61,.94),(.93,.66),(1,.2),(.87,0),(-.87,0),(-1,.2),(-.93,.66),(-.61,.94)]] for y,w,z,top in rows],b,False)
def ring(m,p,n,r,ri,h):
 u,v,w=frame(n)
 rings=[[V(p)+u*cos(i*tau/40)*rad+v*sin(i*tau/40)*rad+w*t for i in range(40)] for rad,t in [(r,-h/2),(r,h/2),(ri,h/2),(ri,-h/2)]]
 mesh(m,sum(rings,[]),[(k*40+i,k*40+(i+1)%40,(k+1)%4*40+(i+1)%40,(k+1)%4*40+i) for k in range(4) for i in range(40)],.28,True)
base=joint('Pelvis',(0,0,198),None,28)
lathe(K,[(116,7,17),(133,18,22),(180,47,39),(198,48,42),(219,42,35)],1)
lathe(M,[(124,4,7,0,22),(135,7,12,0,24),(155,13,20,0,24),(180,27,32,0,15),(199,45,45,0,1),(211,48,44),(220,45,39)],1,.76,48,lambda x,y,z:(x,y+max(0,1-abs(x)/35)*max(0,y)*.13,z))
lathe(S,[(211,48,42),(220,46,39),(227,41,35)],.65)
lathe(K,[(221,41,35),(232,38,34)],.5)
for s in both():
 plate(T,[(.2,199),(26,208),(13,218),(.2,211)],lambda x,z:52-.4*x,6,.75)
 for i in range(3):seam(S,[(3,50-i*1.8,194-i*5),(16-i,44-i*1.7,198-i*5)],.5)
 bore((46,11,210),(.93,.35,.1),6)
mid()
sp=joint('Spine',(0,0,223),base,72)
orb(M,(0,3,240),(40,38,38))
# Port and two sliding covers
bore((0,39,239),F,14,P)
ring(T,(0,42,239),F,10,8,2)
for s in both():
 joint('Shutter',(0,42,239),sp)
 rings=[]
 for z in [-14.8,-11,-6,0,6,11,14.8]:
  w=sqrt(225-z*z)
  rings.append([(x,46.1-(z*z+x*x)*.009-t,239+z) for t,seq in [(0,range(9)),(1.65,reversed(range(9)))] for x in [.08+(w-.08)*j/8 for j in seq]])
 shell(M,rings,.15)
mid();active=sp
lathe(S,[(232,43,35,0,-5,0,11),(256,51,46,0,-3),(296,54,43),(318,39,33)],1.7)
# single wrap-around breastplate with layered raised chevrons
def bust(x,y,z):
 f=max(0,y/55)
 return (x,y+(10*sin(min(pi,abs(x)*.056))**.7-3.5*exp(-(x/3)**2))*f,z+39*max(0,1-abs(x)/57)**1.14*f**1.5*max(0,min(1,(293-z)/51)))
for mat,rows in [
 (K,[(219,43,46,0,-3),(230,47,48,0,-2),(243,49,50)]),
 (M,[(224,47,50,0,-2),(231,50,51,0,-2),(242,51,52,0,-1),(251,50,52)]),
 (S,[(238,50,52),(245,51,53),(255,52,53)]),
 (M,[(242,51,54),(250,52,55),(264,52,54),(276,51,55),(287,52,54),(299,53,50),(309,50,43),(317,40,33),(321,32,29)])]:
 lathe(mat,rows,1.2,.91,80,bust)
for s in both():
 # diagonal inlaid air slit
 for m,t,r in [(S,0,4.35),(K,1.55,3.35),(N,2.3,2)]:
  seam(m,[(6,57.5+t,288),(15,61+t,284),(24,59+t,280),(30,55.5+t,278)],r)
 for i in range(3):
  x=36+4*i;seam(S,[(x,38-4*i,309-i),(x+1,42-4*i,302-i)],.62)
 # crescent around rear thruster
 p=(40,-41,252);n=(.56,-.79,-.26)
 orb(M,(34,-23,255),(19,17,24))
 ring(M,p,n,19,16,10);disk(N,step(p,n,3),n,16.2,2);ring(K,step(p,n,4),n,13,11,2);disk(J,step(p,n,4.2),n,10,1)
 plate(M,[(15,228),(29,226),(36,248),(36,298),(28,316),(13,319)],lambda x,z:-52+x*.33,-12,2)
mid()
for i,z in enumerate([242,277,310]):
 for x in [-16,0,16]:
  blade((x,-44 if z<300 else -36,z),(0,-1,.17),14 if not x else 10,39 if not x else 27,38 if not x else 32,D if not x else M)
# three telescoping neck sections
lathe(K,[(307,34,32),(322,32,31),(336,26,26,0,4)])
lathe(M,[(308,39,35),(319,36,34),(341,29,29,0,4)],1,.85)
plate(S,[(-18,311),(-14,337),(0,341),(14,337),(18,311),(0,304)],37,9,1)
for i in range(5):
 z=310+5*i
 for s in both():beam(T,(0,38,z),(11,38,z+5),2.6,2,.35)
mid()
neck=joint('Neck',(0,4,329),sp,32)
orb(K,(0,5,337),(27,26,23))
lathe(M,[(337,28,28,0,5),(342,28,28,0,5),(362,23,23,0,12)],.8)
lathe(K,[(357,22,22,0,11),(367,20,20,0,15)])
lathe(T,[(361,22,22,0,12),(377,18,19,0,19),(381,17,17,0,20)],.9)
for i in range(3):blade((0,-19+8*i,342+i*16),(0,-1,.3),9,15-i*1.7,16)
# UX-02-93 head. Loft along the sagittal axis, allowing both shell edges to
# sweep independently. Intermediate sections keep rolled surfaces continuous.
head=joint('Head',(0,20,374),neck,28)
def interp(rows,steps=4):
 for i in range(len(rows)-1):
  a,b,c,d=[rows[max(0,min(k,len(rows)-1))] for k in (i-1,i,i+1,i+2)]
  for j in range(steps):
   t=j/steps
   yield [v+.5*t*((w-u)+t*((2*u-5*v+4*w-x)+t*(3*(v-w)+x-u))) for u,v,w,x in zip(a,b,c,d)]
 yield rows[-1]
def sweep(mat,stations,section,b=.2,steps=4,sm=True):
 # Each station defines depth, inner rail x/z and outer rail x/z.
 rings=[]
 for y,x,z,r,h,k in interp(stations,steps):
  rings.append([(x+i*(r-x),y,z+(h-z)*i+j*k) for i,j in section])
 shell(mat,rings,b,sm)
def lens(mat,outline,offset,bulge):
 # convex lens facing out and forward, with a deep perimeter gasket
 ps=list(interp(outline+[outline[0]],4))[:-1]
 def patch(scale,depth):
  ring=[]
  for x,z in ps:
   x=11.25+(x-11.25)*scale;z=401.6+(z-401.6)*scale
   ring.append((x,51.6-.34*x-.029*x*x+depth,z))
  return ring
 shell(mat,[patch(.95,offset-2),patch(1,offset),patch(.94,offset+bulge*.27),patch(.69,offset+bulge*.68),patch(.38,offset+bulge*.94),patch(.12,offset+bulge)],0,True)
def faceted(mat,stations,bevel=.22):
 # Half outlines start/end on the central seam.
 shell(mat,[row+[(-x,y,z) for x,y,z in row[-2:0:-1]] for row in stations],bevel,False)
def tooth(x,y,z,h,w):
 lathe(T,[(z,w*.52,w*.47,x,y),(z+h*.29,w*.5,w*.45,x,y),(z+h*.89,w*.35,w*.33,x,y+.18),(z+h,w*.29,w*.27,x,y+.16)],.12,.52,12)
# Skull body and rounded rear helmet
orb(S,(0,21,375),(18,17,16))
lathe(M,[(369,13,15,0,20),(371,18,19,0,20),(377,22.6,22,0,20),(385,25,23,0,20),(392,25.1,22.8,0,20),(398,23.6,21,0,20),(404,21.2,18,0,20),(409,17,16,0,20),(413,10,12,0,21),(414,5,6,0,23)],.6,.94,56)
# Broad dorsal blade, tapering to a forward-projecting chisel point.
lathe(M,[(401,7.35,15,0,18),(414,7.1,14.9,0,19.3,0,2),(420,5.85,13,0,20.65,0,2.7),(425,4.8,11.6,0,24,0,2.2),(428,3.8,10.5,0,27,0,1.7),(429,3.45,9.6,0,28,0,1.4)],.34,.52,36)
# Continuous faceted upper jaw. The raised ridge is part of the nose casting.
faceted(M,[
 [(0,30,403),(5,30,402),(8,30,400),(17,30,395),(19,30,388),(19,30,380),(0,30,380)],
 [(0,48,401),(4.7,48,401),(7.4,48,396),(16.5,48,392),(19,48,386),(17,48,378),(0,48,377.8)],
 [(0,56,398.6),(3.7,56,398.6),(6.5,56,394),(15,56,391.5),(17,56,386),(16,56,377.7),(0,56,377.3)],
 [(0,71,389.6),(2.45,71,389.6),(5,71,386.1),(12.5,71,384),(14.25,71,379.5),(13.8,71,377.15),(0,71,375.9)],
 [(0,76.6,386.7),(2,76.55,386.7),(4.5,76.36,383.5),(11.6,75.48,381.9),(13,75.28,378.65),(12.95,75.21,376.85),(0,76.78,375.45)]
],.21)
# Diamond break at the end of the nose
for s in both():
 seam(S,[(0,76.96,380.55),(4.46,76.42,383.53)],.135)
mid()
# Brow keystone with inset sensor window
profile(M,[(27,3.6,403,416),(34,5.5,402,416),(42,6.2,400,414),(47,5.4,399.8,410),(51.5,4.3,400,404.4)],.37)
plate(N,[(-2.7,406.7),(-2,409.4),(2,409.4),(2.7,406.7)],lambda x,z:49.95-.79*(z-406.7),2,.14)
plate(K,[(-4.3,400),(-4.38,401.05),(4.38,401.05),(4.3,400)],51.66,1,.12)
# Hard palate and dark throat behind the open jaws.
faceted(N,[
 [(0,32,380),(14,32,380),(14,32,373),(0,32,372.8)],
 [(0,46,379),(16,46,379),(16,46,377.4),(0,46,376.3)],
 [(0,68,378.5),(13.7,68,378.5),(13.7,68,376.5),(0,68,375.35)],
 [(0,74,378.5),(11.6,74,378.5),(11.6,74,376.04),(0,74,375.17)]
],.15)
for x in (-10,-5,0,5,10):tooth(x,74.65-abs(x)*.087,376.15+abs(x)*.095,-4.24,2.85)
for s in both():
 # Overlapping swept ridges on both sides of the crown
 rolled=[(0,0),(.08,.45),(.28,.87),(.52,1),(.74,.93),(.94,.61),(1,0),(.84,-.54),(.3,-.57)]
 sweep(M,[(1,5,402,8,402,1.5),(6,6,408,12,405,3),(15,6.4,412,13.1,410,4.5),(24,5.8,414,12,413,4.65),(32,4.7,413,10,412,4),(39,5,411,7.8,410,2.6),(43,5.5,409,6.5,408,1.5)],rolled,.12)
 sweep(M,[(5,10,402,13,400,2),(12,12,408,17,404,4),(21,12.4,411,18.7,408,4.4),(30,11,412,17.8,409,4.85),(39,8.5,411,14,409,3.9),(46,5,407,8,406,2)],rolled,.14)
 # Convex amber lenses under the continuous overhanging eyebrow
 lens(N,[(3.8,401),(7,403.2),(13,405.4),(18,405.6),(19.1,403.6),(17.5,399.4),(14.3,398),(8.4,398.1),(5.4,399.1)],-.38,.66)
 lens(E,[(5.36,400.75),(7.6,402.0),(13.1,404.08),(16.45,404.68),(17.1,403.3),(16.1,400.06),(14,398.82),(9.8,398.9),(6.85,399.62)],.29,.77)
 sweep(M,[(14,15,402,18.5,401,2.5),(21,15.8,406,21.5,402,4.8),(28,14.4,407.5,21.8,403.5,6.8),(34,12.1,407.3,20.75,405.5,7.4),(40,9,406,18.7,405,7.35),(45,6,404,15.45,403.9,6.8),(49,4.2,402.25,10.7,402.6,5.05),(51.5,4.16,401.4,5.8,401.75,2.9)],
 [(0,0),(.12,.56),(.34,.91),(.59,1),(.84,.87),(.98,.56),(1,.12),(.96,.02),(.57,-.025)],.21)
 # Blade spanning the outer cheek to the bridge under each eye
 sweep(M,[(16,17,401,21,397,1.2),(24,18.1,402,23.5,393,2.2),(31,17.4,400,23.8,389,2.9),(37,16.3,397,23.1,386,3.3),(43,10,395,22,384,3.64),(49,4.8,396.1,21.8,384.5,3.45),(53,4.3,395.4,20.45,386.4,2.85),(56,4.5,394.4,17.1,389.1,1.65),(59,5.8,393.1,9.3,392.2, .36)],
 [(0,0),(.17,.8),(.36,1.39),(.56,1.58),(.74,1.44),(.92,.77),(1,0),(.94,-.83),(.57,-1.11),(.02,-.43)],.17)
 sweep(T,[(24,18.5,400,21,404,.83),(32,17,397,21,401,1.6),(38,14,396.5,19.5,398.65,1.38),(44,10,396.5,15.2,397.8,1.22),(48,6,398,10,397.7,.99),(50.3,4,400.5,6.2,398.9,.44)],rolled,.12)
 # Boxed jaw trunnion and inset cheek plates
 side(S,[(28,379),(32,390),(43,389),(50,382),(49,372),(39,369),(31,371)],22.9,5.05,.76)
 side(M,[(31,377),(32,387),(44,388),(49.7,383),(49.7,373),(41,370.6),(33,372)],lambda y,z:24.6-.12*(y-32),4,.52)
 side(T,[(33,377),(34,385),(43,386),(48,382),(48,374),(41,372),(34,373.1)],lambda y,z:24.93-.12*(y-32),1.3,.36)
 side(M,[(34,377),(35,384.5),(43,385.3),(47,381.8),(47,375),(41,372.7),(35,373.7)],lambda y,z:25.06-.12*(y-32),1,.23)
 # Thin engraved seams and service hatch follow the temple curvature.
 def temple(y,z):
  section=[(370,16,17),(371,18,19),(377,22.6,22),(385,25,23),(392,25.1,22.8),(398,23.6,21),(404,21.2,18),(409,17,16)]
  for (z0,w,d),(z1,w1,d1) in zip(section,section[1:]):
   if z0<=z<=z1:
    q=(z-z0)/(z1-z0);w+=q*(w1-w);d+=q*(d1-d)
    return w*max(0,1-abs((y-20)/d)**(2/.94))**(.94/2)
  return 0
 def line(points,r=.107,mat=K):
  path=[]
  for (a,b),(c,d) in zip(points,points[1:]):
   count=ceil(hypot(a-c,b-d)/2.5)
   for j in range(count):
    y=a+(c-a)*j/count;z=b+(d-b)*j/count;path.append((temple(y,z)+.01,y,z))
  y,z=points[-1];path.append((temple(y,z)+.01,y,z))
  seam(mat,path,r)
 line([(4,396),(9,396),(9,399),(16,399),(16,397),(24,397),(24,396),(28,396)])
 line([(6,382),(12,382),(12,385),(22,385),(22,394),(30,394),(32,383),(29,383),(29,379),(23,379),(23,372)])
 line([(8,389),(14,389),(14,391),(8,391),(8,389)],.13)
 line([(27,396),(27,393),(30,391),(30,388),(36,388)])
 side(M,[(24,392),(30,392),(30,385),(24,385)],25.03,2,.32)
 side(S,[(24.5,391.5),(29.4,391.5),(29.4,385.55),(24.5,385.55)],25.18,.6,.19)
 side(M,[(25.1,390.85),(28.9,390.85),(28.9,386.2),(25.1,386.2)],25.32,.55,.17)
 line([(12.4,397.6),(16.5,397.6),(16.5,393.2),(22.6,393.2),(22.6,396.6),(24,396.6)],.099)
 line([(14,377),(19,377),(19,381),(25,381),(25,383)],.115)
 for i in range(5):
  y=7.1+.1*i;z=387.2+i*1.53
  line([(y-1.22,z),(y+.72,z)],.17,K)
 for y,z in [(19,388.7),(19,390),(26,382),(13,378)]:
  disk(K,(temple(y,z),y,z),X,.42,.16,.04,12)
 for i in range(5):
  y=49+5.31*i
  tooth(15.8-i*.82,y,378.1-.27*i,-4.34 if i==0 else -4.7,2.95)
mid()
jaw=joint('Jaw',(0,33,374),head,8)
# A shallow V-shaped chin wraps around a recessed ribbed tongue.
faceted(M,[
 [(0,27,375),(14,27,375),(15.5,27,371),(13,27,365),(0,27,364)],
 [(0,42,370),(17.4,42,370),(17.6,42,365),(15.8,42,362),(0,42,360)],
 [(0,57,368),(15.9,57,368),(16.1,57,364),(14.5,57,361),(0,57,359)],
 [(0,74,366.3),(12.6,70.5,367.3),(12.8,70.3,363),(11.9,70,361.8),(0,73.8,359.6)]
],.34)
profile(N,[(30,12,370,375.4),(40,15,368.5,371),(53,15.1,366.3,369.1),(69,12,365.6,367.8),(73.5,2,365.5,367.2)],.14)
for i in range(8):
 y=41+3.34*i
 box(K,(0,y,371.18-i*.39),(21-i*.64,2.75,1.06),.26,(-6,0,0))
for x in (-7.45,-2.5,2.5,7.45):tooth(x,71.76-abs(x)*.245,366.62+abs(x)*.08,4.1,2.95)
for s in both():
 for i in range(4):tooth(15.21-i*.97,51.4+5.25*i,369.16-.48*i,3.74 if i==0 else 4.0,2.96)
mid()
for s in both():
 active=sp
 rod(K,(43,0,284),(69,0,284),22)
 disk(S,(53,0,284),X,25,7,1)
 shoulder=joint('Shoulder',(66,0,284),sp,20)
 orb(M,(69,0,282),(22,22,22))
 orb(M,(67,0,287),(19,22,19))
 lathe(M,[(252,19,18,78,0,0,3),(260,20,20,76,0),(277,23,24,71,0),(288,22,23,69),(298,16,16,68),(303,5,6,68)],1.4,.96)
 # forward-canted shoulder pods with dark aperture
 n=(.72,.42,.55)
 disk(S,(83,7,292),n,13,6,.9)
 disk(T,(85,8,294),n,12.6,5,1)
 box(K,(92,10,293),(4,15,9),1.5,(0,-26,8))
 box(N,(93,10,292),(4,12,6),.9,(0,-26,8))
 orb(K,(79,0,251),(15,15,16))
 elbow=joint('Elbow',(79,0,251),shoulder,15)
 for i in range(5):disk(N if i%2 else K,(79+i*.95,i*1.4,254-i*3.65),(-.24,-.34,1),14.4,4.1,.76)
 lathe(M,[(204,12,12,89,34,1,-6),(214,15,15,88,27,1,-7),(225,18,19,86,18,1,-8),(233,18,18,84,12,1,-8),(239,15,15,83,9,1,-7)],1,.81)
 side(S,[(9,209),(0,225),(4,237),(22,223),(35,212),(26,203)],101,8,1.15)
 side(M,[(7,217),(2,226),(4,234),(21,223),(34,212),(26,205)],102,7,.74)
 side(N,[(19,210),(14,217),(23,221),(29,215)],102.6,1,.52)
 side(K,[(21,211),(17,217),(23,219),(27,215)],103,1,.34)
 rod(S,(89,30,208),(90,41,199),10)
 disk(K,(90,39,200),(0,1,-1),10.5,3)
 wrist=joint('Wrist',(90,42,197),elbow,10)
 orb(S,(90,43,197),(9,10,9),24)
 box(M,(90,50,192),(14,19,21),3,(13,0,0))
 box(T,(96,51,192),(3,14,17),1.4,(13,0,0))
 for j in range(4):
  p=V((90,55+j,184+5*j));q=p+V((-1,10+j%3,-2+.85*j));r=q+V((-3,6,-.8));tip=r+V((-4,4,-2))
  finger=joint('Claw'+str(j),p,wrist,4)
  rod(K,p,q,2,0,10);rod(T,p,q,2.35,.3,8);disk(S,p,X,2.5,5,.2,12)
  joint('Tip'+str(j),q,finger,4)
  disk(K,q,X,2.3,4,.24,12);rod(M,q,r,2.05,.28,8);rod(S,r,tip,1.5,.24,6)
  panel(T,[r+V((0,0,1.65)),tip+V((-2,1,-1)),r-V((0,0,1.85))],(1,1,0),.24)
 joint('Thumb',(87,49,200),wrist,6)
 rod(M,(87,49,200),(80,54,204),3,.4,8);rod(T,(80,54,204),(78,62,200),2.4,.5,8)
 # thigh, faceted forward shield and side keel
 hip=joint('Hip',(45,0,173),base,26)
 orb(S,(45,0,170),(29,33,25))
 lathe(M,[(101,21,27,54,0),(111,30,35,53,0),(136,34,40,51,-1),(160,33,40,48,-2),(181,25,30,46,-4),(192,15,22,45,-3)],1.7,.87)
 lathe(S,[(124,13,12,53,31),(137,23,17,52,29),(165,18,13,48,24),(190,5,7,44,14)],1.4,.64)
 lathe(M,[(132,14,10,53,36),(137,18,13,53,36),(145,18,14,52,34),(166,14,13,48,29),(187,8,10,45,20),(194,3,4,44,15)],1.25,.65)
 plate(K,[(39,133),(67,133),(66,140),(40,139)],49,6,1.15)
 plate(S,[(41,134),(65,134),(64,138),(42,138)],49.5,1.2,.75)
 lathe(S,[(116,4,17,76,-3),(137,11,29,75,-3),(166,8,22,70,-3),(186,3,11,63,-3)],1,.68)
 lathe(M,[(126,3,13,85,-4),(134,7,22,83,-5),(147,8,23,80,-6),(169,6,17,73,-5),(188,2,6,64,-4)],1.1,.79)
 for i in range(3):seam(S,[(88-i*.72,-14,135+4*i),(90-i*.65,1,135+4*i),(87-i*.7,10,135+4*i)],.46)
 p=(52,-39,135);n=(0,-1,-.42)
 ring(S,p,n,16,13,9);disk(N,step(p,n,4),n,13,3);disk(J,step(p,n,5.5),n,9,1)
 knee=joint('Knee',(55,0,96),hip,18)
 orb(K,(55,0,96),(24,26,23))
 disk(S,(74,0,95),X,14,6,1.3);disk(T,(77,0,95),X,10,2,1)
 lathe(M,[(32,19,24,59,-4),(47,21,24,59,-4),(66,29,31,56,-5),(80,32,37,55,-6),(94,31,36,55,-5,0,-13)],1.8,.78)
 lathe(S,[(41,8,4,59,18),(64,19,8,56,22),(78,23,10,55,23),(84,18,7,55,20)],1,.72)
 lathe(M,[(44,6,5,59,19),(63,17,8,56,23),(79,20,10,55,24),(83,16,7,55,20)],.9,.72)
 joint('Patella',(55,0,96),hip,15)
 lathe(S,[(81,11,8,55,25),(95,21,17,55,26),(115,14,10,54,26)],1,.65)
 orb(M,(55,35,97),(15,13,14),28)
 plate(T,[(40,105),(43,117),(66,117),(69,105),(55,109)],43,13,1)
 active=knee
 disk(K,(60,-3,36),Z,23,12)
 lathe(M,[(23,25,32,61,-2),(28,29,36,61,-2),(39,29,35,61,-2),(46,26,31,60,-2)],1.2,.8)
 disk(S,(86,-2,34),X,11,6,.98);disk(M,(90,-2,34),X,9.5,3,.9)
 for i in range(3):box(S,(91.5,-2,30+i*4),(1,11,1),.18)
 ankle=joint('Ankle',(61,0,27),knee,12)
 lathe(K,[(1,30,40,63,3),(6,30,40,63,4),(21,28,36,62,1),(29,21,26,61,0)],1,.63)
 lathe(M,[(3,32,43,63,4),(13,32,43,63,5),(22,27,36,62,3),(27,21,26,61,0)],1.4,.74)
 joint('Toe',(64,28,13),ankle,8)
 for j in range(4):
  x=64+(j-1.5)*16.5;v=5 if j in (1,2) else 0
  lathe(S,[(0,8,21,x,42+v),(5,8,22,x,42+v),(15,7.6,16,x,37+v),(21,7,10,x,32+v)],.65,.44,24)
  lathe(T,[(1,7.5,15,x,52+v),(6,7.4,14,x,52+v),(14,7,13,x,48+v),(19,6.2,10,x,44+v)],.85,.46,24)
mid()
# The three rows follow the dorsal surface of each individual link.
prev=base
links=[(-21,195,37),(-39,152,33),(-62,115,28),(-87,86,23),(-113,65,18),(-139,50,14),(-163,40,10),(-187,33,6)]
for i,((y,z,r),(yy,zz,rr)) in enumerate(zip(links,links[1:])):
 p=V((0,y,z));q=V((0,yy,zz));v=(q-p).normalized();up=V((0,v.z,-v.y))
 prev=joint('Tail'+str(i),p,prev,14)
 orb(S,p,(r*.98,)*3,24)
 rings=[]
 for t,k in [(-.02,.96),(.12,1.03),(.86,1.04),(.98,1.01)]:
  rad=(r*(1-t)+rr*t)*k
  rings.append([p.lerp(q,t)+rad*(up*signpow(cos(a*tau/36),.83)+V(X)*signpow(sin(a*tau/36),.89)) for a in range(36)])
 shell(M,rings,.86)
 for a in ([-1,0,1] if i<5 else [0]):
  blade(p.lerp(q,.48)+up*r*(.89-.13*abs(a))+V(X)*r*a*.48,up+v*.3,r*.28,r*(.57-.13*abs(a)),(q-p).length*.73,D if not a else M)
orb(T,q,(6,7,6),20)
arm=bpy.data.armatures.new('UX-02-93  /  FK')
rig=bpy.data.objects.new('MECHAGODZILLA   |   Pose controls',arm);rigs.objects.link(rig);rig.show_in_front=True
bpy.context.view_layer.objects.active=rig;rig.select_set(True);arm.display_type='STICK'
bpy.ops.object.mode_set(mode='EDIT')
for name,(p,parent,length) in joints.items():
 eb=arm.edit_bones.new(name);eb.head=p;eb.tail=p+V((0,0,U*length))
 if parent:eb.parent=arm.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
for key,(vs,fs) in buffers.items():
 n,m,b,sm=key
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 for f in bm.faces:f.smooth=True
 for edge in bm.edges:edge.smooth=sm and edge.calc_face_angle(0)<.65
 bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(n+'   /   '+m.name[4:],me);body.objects.link(o);me.materials.append(m)
 if b:
  mod=o.modifiers.new('Edge breaks','BEVEL');mod.width=b*U;mod.segments=3;mod.limit_method='ANGLE';mod.angle_limit=.48;mod.harden_normals=True
  mod=o.modifiers.new('Surface normals','WEIGHTED_NORMAL');mod.keep_sharp=True
 o.parent=rig;o.parent_type='BONE';o.parent_bone=n
 bone=arm.bones[n];mat=bone.matrix_local.copy();mat.translation=bone.tail_local;o.matrix_parent_inverse=mat.inverted()
for pb in rig.pose.bones:pb.rotation_mode='XYZ'
# Studio
sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=True;sc.cycles.max_bounces=6;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=4;sc.cycles.sample_clamp_indirect=6
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Softbox');sc.world.use_nodes=True
nt=sc.world.node_tree;bg=nt.nodes.get('Background');bg.inputs[1].default_value=.26
tex=nt.nodes.new('ShaderNodeTexEnvironment')
tex.image=bpy.data.images.load(os.path.join(bpy.utils.system_resource('DATAFILES'),'studiolights','world','studio.exr'));tex.image.pack()
nt.links.new(tex.outputs[0],bg.inputs[0])
def aim(o,at):o.rotation_euler=(V(at)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,p,power,color,w,h,target=(0,0,2)):
 d=bpy.data.lights.new(name,'AREA');d.energy=power*.62;d.shape='RECTANGLE';d.size=w;d.size_y=h;d.color=color
 o=bpy.data.objects.new(name,d);stage.objects.link(o);o.location=p;aim(o,target)
light('Chimera',(-4,-4,6.8),650,(1,.87,.74),3.4,4)
light('Edge',(3,1.5,5.5),900,(.77,.86,1),1.4,4.6)
light('Strip',(4,-3,3.4),330,(1,.94,.88),.74,4)
light('Crown',(-2,2,6),750,(1,.87,.69),3,2)
light('Fill',(-2,-5,1.5),160,(.76,.86,1),3,2)
ground=finish('Carbon paper',(.046,.057,.077),.1,.44)
me=bpy.data.meshes.new('Infinity');me.from_pydata([(-200,-200,-.005),(200,-200,-.005),(200,200,-.005),(-200,200,-.005)],[],[(0,1,2,3)])
floor=bpy.data.objects.new('Infinity',me);stage.objects.link(floor);me.materials.append(ground)
def camera(name,p,target,lens):
 d=bpy.data.cameras.new(name);d.lens=lens;d.clip_end=500
 o=bpy.data.objects.new(name,d);stage.objects.link(o);o.location=p;aim(o,target);return o
cams={'hero':camera('Hero',(7.8,-10.8,4.1),(0,0,2.16),90),'head':camera('Crown',(-2.6,-3.1,4.38),(0,-.35,3.77),112),'front':camera('Front',(0,-17,2.14),(0,0,2.14),124),'back':camera('Back',(4,16,4),(0,0,2.14),117),'side':camera('Profile',(-17,.45,2.14),(0,.45,2.14),124)}
sc.camera=cams['hero'];sc.render.resolution_x=1300;sc.render.resolution_y=1400;sc.render.resolution_percentage=100;sc.cycles.samples=32
# A continuous sweep behind the turntable
bgNode=nt.nodes.new('ShaderNodeBackground')
bgNode.inputs[0].default_value=(.042,.053,.068,1)
mix=nt.nodes.new('ShaderNodeMixShader')
nt.links.new(nt.nodes.new('ShaderNodeLightPath').outputs[0],mix.inputs[0])
nt.links.new(bg.outputs[0],mix.inputs[1]);nt.links.new(bgNode.outputs[0],mix.inputs[2])
nt.links.new(mix.outputs[0],nt.nodes.get('World Output').inputs[0])
fnt=ground.node_tree
dist=fnt.nodes.new('ShaderNodeVectorMath');dist.operation='LENGTH'
fnt.links.new(fnt.nodes.new('ShaderNodeNewGeometry').outputs[0],dist.inputs[0])
r=fnt.nodes.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHERSTEP'
r.inputs[1].default_value=2.1;r.inputs[2].default_value=6.4;fnt.links.new(dist.outputs[1],r.inputs[0])
e=fnt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(.042,.053,.068,1)
mix=fnt.nodes.new('ShaderNodeMixShader')
fnt.links.new(r.outputs[0],mix.inputs[0]);fnt.links.new(fnt.nodes.get('Principled BSDF').outputs[0],mix.inputs[1])
fnt.links.new(e.outputs[0],mix.inputs[2]);fnt.links.new(mix.outputs[0],fnt.nodes.get('Material Output').inputs[0])
for o in stage.objects:o.hide_set(True)
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   space=area.spaces.active;space.overlay.show_overlays=False;space.shading.color_type='MATERIAL';space.shading.type='SOLID';space.shading.light='STUDIO';space.shading.studio_light='paint.sl';space.region_3d.view_distance=7.6;space.region_3d.view_location=(0,0,2.12);space.region_3d.view_rotation=sc.camera.rotation_euler.to_quaternion()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder,'Mechagodzilla.blend'),compress=True)
# Link rotations are in Blender bone-local coordinates (X lateral, Y up).
for key in args:
 sc.camera=cams[key];sc.render.resolution_percentage=75;sc.cycles.samples=12;sc.render.filepath=os.path.join(os.getcwd(),key+'.png');bpy.ops.render.render(write_still=True)
