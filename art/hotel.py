"""Marisol | procedural Blender scene. Metres, Z up, ocean to +Y.
Run blender --background --python art/hotel.py. Pass -- --save for the editable model.
"""
import bpy,bmesh,os,sys,random,math,json,struct
import numpy as np
from math import sin,cos,pi,tau,sqrt,ceil,atan2
from mathutils import Vector as V, Matrix, Euler
from pathlib import Path
from collections import defaultdict
D=Path(os.getenv('STUDIO','/tmp/mat'))
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(1949)
patina=random.Random(301)
J=patina.uniform
R=random.uniform
B=defaultdict(lambda:[[],[]])
def add(m,p,n,uv,t=1):
 a=B[m][0];a.append((*p,*n,*uv,t));return len(a)-1
def tri(m,a,b,c): B[m][1].append((a,b,c))
def quadidx(m,a,b,c,d):
 tri(m,a,b,c);tri(m,c,d,a)
def patch(m,o,u,v,step=.36,t=1,du=0,dv=0):
 o,u,v=V(o),V(u),V(v)
 n=u.cross(v).normalized()
 l,h=u.length,v.length
 nx,ny=max(1,ceil(l/step)),max(1,ceil(h/step))
 for j in range(ny+1):
  for i in range(nx+1):
   k=add(m,o+u*(i/nx)+v*(j/ny),n,(l*i/nx+du,h*j/ny+dv),t)
   if i*j:quadidx(m,k-nx-2,k-nx-1,k,k-1)
# Beveled limestone, wooden raised panels, hand chipped plinths and coping.
# Rounding is evaluated in object space so the surface UVs meet across each arris.
def box(m,x,y,z,w,d,h,a=0,t=1,step=.36):
 c=V((x,y,z));u=V((cos(a),sin(a),0))*w;v=V((-sin(a),cos(a),0))*d;f=V((0,0,h))
 stone=m in ('stone','basalt','spall','wall')
 bevel=min(min(w,d,h)*.21,.018 if stone else .005)
 cut=(stone and z>0 and min(w,d,h)>.036 and max(w,d,h)<22) or (m in ['teak','bronze','gold'] and max(w,d,h)>.55 and min(w,d,h)>.044)
 if m in ['wall','turq','spall']:step=min(step,.23)
 if y>7:step=min(step,.139)
 for A,C,E in ((u,f,v),(v,f,-u),(u,v,-f)):
  for side in [-1,1]:
   U=A*side
   if not cut:
    patch(m,c-(U+C+E*side)*.5,U,C,step,t,(x+y)%3.23,z-C.length/2);continue
   X=U.normalized();Y=C.normalized();Z=X.cross(Y);L=U.length;H=C.length;D=E.length
   def seq(l):
    r=min(bevel*1.23,l*.24);n=ceil((l-2*r)/step)
    return [0]+[r+(l-2*r)*i/n for i in range(n+1)]+[l]
   us=seq(L);vs=seq(H)
   for j,g in enumerate(vs):
    for i,k in enumerate(us):
     co=c+X*(k-L*.5)+Y*(g-H*.5)+Z*(D*.5)
     normal=Z;brightness=1.
     if i in (0,len(us)-1) or j in (0,len(vs)-1):
      n=Z+X*(-1 if not i else 1 if i==len(us)-1 else 0)+Y*(-1 if not j else 1 if j==len(vs)-1 else 0)
      rough=(.54+.22*sin(14.3*co.x+8.12*co.z+3.1*co.y)+.19*cos(31*co.y+24.13*co.z-6.1*co.x)+.11*sin(34.7*co.x)*cos(41.8*co.z))
      chip=max(0,rough-.61)*2.4 if stone else 0
      co+=(n.normalized()-n)*bevel*(1+chip)
      normal=n.normalized();brightness=1+.06-chip*.24
     idx=add(m,co,normal,((x+y)%3.23+k,z-H*.5+g),t*brightness)
     if i*j:quadidx(m,idx-len(us)-1,idx-len(us),idx,idx-1)
def poly(m,pp,t=1):
 q=[V(p) for p in pp];u=q[1]-q[0];u.normalize();n=u.cross(q[2]-q[0]).normalized();v=n.cross(u)
 start=len(B[m][0])
 for i,p in enumerate(q):
  k=add(m,p,n,((p-q[0]).dot(u),(p-q[0]).dot(v)),t)
  if i>=2:tri(m,start,k-1,k)
def path(m,pts,r,sides=6,t=1):
 pts=list(map(V,pts));q=0
 for i,p in enumerate(pts):
  a=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
  if not i: u=a.orthogonal().normalized()
  v=a.cross(u).normalized();u=v.cross(a).normalized()
  rr=r[i] if isinstance(r,list) else r
  if i:q+=(p-pts[i-1]).length
  for j in range(sides+1):
   b=j*tau/sides;N=u*cos(b)+v*sin(b)
   k=add(m,p+N*rr,N,(b*rr,q),t)
   if j*i:quadidx(m,k-sides-2,k-sides-1,k,k-1)
def rod(m,p,q,r,s=7,t=1):path(m,[p,q],r,s,t)
def turn(m,x,y,z,profile,count=32,t=1,flute=0):
 # Lathed mouldings with explicit hard corners and optional fluting
 for (r,h),(r1,h1) in zip(profile,profile[1:]):
  if r==r1==0:continue
  for i in range(count+1):
   a=tau*i/count;F=(.008*cos(20*a)-.013*max(0.,sin(9*a+5*h+x)*cos(14*a-h*2+y)-.74) if flute else 0);D1=.18*sin(20*a)/max(.14,r) if flute else 0
   n=V(((cos(a)-D1*sin(a))*(h1-h),(sin(a)+D1*cos(a))*(h1-h),r-r1)).normalized()
   for rad,H in [(r,h),(r1,h1)]:
    k=add(m,(x+(rad+F)*cos(a),y+(rad+F)*sin(a),z+H),n,(a*(r+r1)/2,z+H+rad*.3),t)
   if i:quadidx(m,k-3,k-1,k,k-2)
def cyl(m,x,y,z,r,h,s=24,t=1):
 turn(m,x,y,z,[(0,0),(r,0),(r,h),(0,h)],s,t)
def orb(m,x,y,z,r,h=None,t=1,count=12):
 turn(m,x,y,z,[(r*cos(a*pi/12),(h or r)*sin(a*pi/12)) for a in range(-6,7,2)],count,t)
def torus(m,x,y,z,r,d,count=40):
 turn(m,x,y,z,[(r+d*cos(a*pi/4),d*sin(a*pi/4)) for a in range(9)],count)
def word(txt,x,y,z,size,m='brass',rot=0,spacing=1.25):
 curve=bpy.data.curves.new(txt,'FONT');curve.body=txt;curve.size=size;curve.align_x='CENTER';curve.align_y='CENTER';curve.space_character=spacing
 curve.font=bpy.data.fonts.load('/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf')
 curve.extrude=.011;curve.bevel_depth=.0025;curve.bevel_resolution=1;curve.resolution_u=5
 obj=bpy.data.objects.new(txt,curve);bpy.context.collection.objects.link(obj)
 obj.location=(x,y,z);obj.rotation_euler=(pi/2,0,rot)
 bpy.context.view_layer.update()
 mesh=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
 mesh.transform(obj.matrix_world);extract(mesh,m);bpy.data.objects.remove(obj,do_unlink=True)
def extract(mesh,m,t=1):
 mesh.calc_loop_triangles()
 off=len(B[m][0]);uv=mesh.uv_layers.active;used={}
 for face in mesh.loop_triangles:
  indices=[]
  for j in face.loops:
   loop=mesh.loops[j];v=mesh.vertices[loop.vertex_index]
   n=loop.normal if uv else face.normal
   tex=tuple(uv.data[j].uv) if uv else (v.co.x+v.co.y,v.co.z)
   key=(v.index,tex) if uv else (v.index,tuple(n))
   if key not in used:used[key]=add(m,v.co,n,tex,t)
   indices.append(used[key])
  tri(m,*indices)
def arch(x,y,r,h,rz=0,depth=.62,top=6.22,fan=False):
 def P(a,b,d):return (x+cos(rz)*a-sin(rz)*d,y+sin(rz)*a+cos(rz)*d,b)
 def ring(m,r1,r2,d1,d2,start=0,end=pi,steps=40,t=1,cap=False):
  for j in range(steps+1):
   A=start+(end-start)*j/steps;c,s=cos(A),sin(A)
   N=V((cos(rz)*c,sin(rz)*c,s));F=V((-sin(rz),cos(rz),0))
   for idx,(u,v,w,f,n) in enumerate([(r1,d1,r2,d1,-F),(r2,d1,r2,d2,N),(r2,d2,r1,d2,F),(r1,d2,r1,d1,-N)]):
    for rad,d in ((u,v),(w,f)):
     k=add(m,P(rad*c,h+rad*s,d),n,(r1*A,rad+d+h),t)
    if j:quadidx(m,k-9,k-8,k,k-1)
   if cap and j in (0,steps):
    poly(m,[P(rad*c,h+rad*s,d) for rad,d in [(r1,d1),(r2,d1),(r2,d2),(r1,d2)]],t)
 D=depth/2
 for sign in [-1,1]:
  for i in range(45):
   A=i*pi/44;c,s=cos(A),sin(A)
   for j in range(17):
    Z=h+r*s+(top-h-r*s)*j/16
    k=add('wall',P(r*c,Z,D*sign),(-sign*sin(rz),sign*cos(rz),0),(r*c+x+y,Z))
    if i*j:quadidx('wall',k-18,k-1,k,k-17)
 ring('stone',r-.045,r+.03,-D-.03,D+.03)
 for i in range(23):
  ring('stone',r+.03,r+.265,-D-J(.05,.092),D+J(.054,.098),pi*i/23+J(.001,.003),pi*(i+1)/23-J(.001,.003),4,R(.78,1.11),True)
 for s in (-1,1):
  for m,k,w,d in [('stone',r-.07,.075,.12),('stone',r+.26,.048,.117),('gold',r+.306,.024,.094),('stone',r+.33,.06,.078)]:
   ring(m,k,k+w,s*D,s*(D+d))
 if fan:
  ring('bronze',r-.125,r-.06,-.075,.075)
  ring('bronze',.52,.57,-.04,.04)
  ring('gold',1.46,1.49,-.026,.026)
  for i in range(13):
   a=pi*i/12
   rod('bronze',P(0,h,0),P((r-.09)*cos(a),h+(r-.09)*sin(a),0),.027,6)
  for z1 in [h,h-.11]:rod('bronze',P(-r,z1,0),P(r,z1,0),.057,8)
  for s in [-1,1]:
   for X in [r-.1,r-.78]:
    rod('bronze',P(X*s,0,0),P(X*s,h,0),.044,7)
   for j in range(3):
    rod('bronze',P((r-.78)*s,j*.94,0),P((r-.08)*s,j*.94,0),.027)
    if R(0,1)<.82:
     L=(r-.752)*s;H=(r-.087)*s;Z=j*.94
     # A sheet can retain one lip, both lips or only an attached sliver.
     for side in [-1,1]:
      if J(0,1)<.24:continue
      anchor=Z+.94 if side<0 else Z
      left=J(.05,.43);right=J(.05,.43);deep=J(.07,.29)
      hole=J(.17,.85)
      count=patina.randint(6,11)
      for index in range(count+1):
       u=index/count
       rift=left*(1-u)+right*u+J(-.096,.066)-deep*max(0,1-abs(u-hole)*5)
       for v in (0,max(.009,rift)):
        K=add('glass',P(L+u*(H-L),anchor+side*v,0),(sin(rz),-cos(rz),0),(u*.67+L,anchor+side*v))
       if index:quadidx('glass',K-3,K-1,K,K-2)
  for i in range(12):
   a,b=i*pi/12,(i+1)*pi/12
   span=J(.55,1.52)
   if i in [2,3,6,10] and J(0,1)>.4:span=.15
   for j in range(10):
    q=a+(b-a)*j/9;dist=span*(1.02-.37*sin(j/9*pi))+J(-.138,.18)
    for u in (r-.092,r-.092-max(.04,dist)):
     K=add('glass',P(u*cos(q),h+u*sin(q),0),(sin(rz),-cos(rz),0),(u*cos(q),h+u*sin(q)))
    if j:quadidx('glass',K-3,K-1,K,K-2)
def column(x,y,side=False):
 box('basalt',x,y,.12,1.02,1.02,.24)
 box('stone',x,y,.41,.9,.9,.36)
 box('basalt',x,y,.62,.98,.98,.075)
 turn('stone',x,y,0,[(.49,.65),(.49,.71),(.43,.74),(.42,.82),(.35,.87),(.35,.93)],40)
 turn('stone',x,y,0,[(.345-.028*k/16,.92+.109*k) for k in range(17)],80,1,True)
 for z,r in [(.88,.355),(.95,.354),(2.50,.337),(2.55,.35),(2.72,.42)]:
  torus('gold',x,y,z,r,.019)
 turn('stone',x,y,0,[(.32,2.55),(.38,2.58),(.408,2.64),(.44,2.76),(.485,2.79),(.50,2.83)],40)
 for i in range(20):
  a=i*tau/20
  rod('stone',(x+.376*cos(a),y+.376*sin(a),2.6),(x+.46*cos(a),y+.46*sin(a),2.78),.029,5)
 for z,w,h in [(2.85,1.02,.09),(2.925,1.13,.065),(2.98,1.21,.048)]:box('stone',x,y,z,w,w,h)
 box('wall',x,y,4.57,.84,.69,3.18)
# Ocean and interior colonnades
for y in (6.0,-.85):
 for x in (-8.4,-2.8,2.8,8.4):column(x,y)
 for x in (-5.6,0,5.6):arch(x,y,2.38,2.99,fan=y==6)
for s in (-1,1):
 x=s*8.64
 for y in (-4.275,2.575):
  if s==1 or y>0:
   arch(x,y,2.38,2.99,pi/2,fan=True)
   for d in [-1,1]:
    box('spall',x,y+d*2.905,3.12,.66,1.05,6.24)
   box('stone',x,y,.43,.7,4.8,.86)
   box('basalt',x,y,.9,.84,4.85,.12)
  else:box('turq',x,y,3.1,.64,6.95,6.2,step=.18)
  for h,w in [(.14,.74),(.32,.72),(.79,.75)]:box('basalt',x,y,h,w,6.85,.065 if h>.2 else .27)
 box('spall',s*8.64,6.65,3.1,.66,1.3,6.2)
# lobby rear wall, paired panel doors, flanking reliefs
box('wall',0,-8,3.1,17.8,.48,6.2,step=.18)
for x in (-5.55,0,5.55):
 box('basalt',x,-7.73,1.87,3.37,.26,3.74)
 box('teak',x,-7.56,1.8,3.13,.22,3.48)
 for s in [-1,1]:
  box('bronze',x+1.52*s,-7.42,1.77,.11,.18,3.57)
  box('gold',x+1.42*s,-7.40,1.76,.026,.067,3.4)
  for Z,H in [(.68,.94),(2.13,1.68)]:
   box('bronze',x+.71*s,-7.435,Z,1.27,.06,H)
   box('teak',x+.71*s,-7.39,Z,1.155,.045,H-.106,t=.72)
   for j in range(7):
    box('teak',x+(.21+j*.165)*s,-7.353,Z,.115,.05,H-.23,t=R(.82,1.09))
  box('gold',x+.029*s,-7.38,1.7,.022,.06,3.37)
  rod('gold',(x+.152*s,-7.24,.98),(x+.152*s,-7.24,1.62),.027)
  for h in [1,1.6]:rod('gold',(x+.152*s,-7.4,h),(x+.152*s,-7.24,h),.032)
 for h,w,m in [(3.52,3.52,'stone'),(3.65,3.65,'gold'),(3.78,3.84,'stone')]:
  box(m,x,-7.54,h,w,.53,.14 if m=='stone' else .06)
 for j in range(24):
  box('gold',x+(j-11.5)*.118,-7.406,3.24,.024,.08,.23)
for x in [-8.1,-2.8,2.8,8.1]:
 box('spall',x,-7.6,3,.74,.53,6)
 for z,w,h in [(.4,.95,.8),(.86,1,.14),(5.54,1,.21),(5.78,1.13,.27)]:box('stone',x,-7.49,z,w,.73,h)
for z,w in [(.21,.49),(.92,.09)]:box('basalt',0,-7.71,z,17.35,.19,w)
word('M A R I S O L',0,-7.675,4.76,.94,'brass',pi,1.01)
word('H  O  T  E  L',0,-7.674,5.31,.27,'gold',pi)
# stepped ceilings, coffer beams and suspended luminaire
box('wall',0,-.74,6.36,17.98,14.91,.32,step=.31)
for a in [0,pi/2]:
 for k in ([-7.36,-.85,5.98] if a==0 else [-8.3,-2.8,2.8,8.3]):
  for h,w,M in [(5.86,.68,'teak'),(6.03,.85,'teak'),(6.144,1.02,'stone'),(5.735,.72,'bronze'),(5.68,.61,'teak'),(5.624,.45,'gold')]:
   box(M,0 if not a else k,k if not a else -.66,h,17.48 if not a else 14.3,w,.186 if h>5.8 else .06,a)
for x in [-5.6,0,5.6]:
 for y in [-4.115,2.545]:
  for s in [-1,1]:
   for idx in range(2):
    w=2.27-idx*.16;d=2.76-idx*.16
    for m,h in [('teak',6.125),('gold',6.079)]:
     box(m,x+s*w,y,h,.093,2*d+.085,.108 if m=='teak' else .021)
     box(m,x,y+s*d,h,2*w,.093,.108 if m=='teak' else .021)
  if x:
   for j in range(13):box('teak',x+(j-6)*.3,y,6.174,.28,4.97,.075,t=R(.57,.91))
# Brass ribbed opaline chandelier
lamps=[]
def light(x,y,z,p):lamps.append([x,y,z,p])
def chandelier(x,y,top,sz):
 def Z(h):return top-h*sz
 turn('gold',x,y,top,[(.08,-.36),(.14,-.34),(.23,-.17),(.45,-.12),(.8,-.06),(.82,0)],36)
 for k in [0,.43,.87,1.31]:
  torus('bronze',x,y,top-.026,k+.22,.031,48)
 rod('bronze',(x,y,top),(x,y,Z(2.89)),.043)
 for i in range(6):
  a=i*tau/6
  p=(x+cos(a)*sz*1.1,y+sin(a)*sz*1.1,Z(1.36))
  rod('gold',(x+.16*cos(a),y+.16*sin(a),Z(.22)),p,.016)
 for index,(r,h,n) in enumerate([(1.12,1.4,52),(.88,1.78,42),(.61,2.09,32),(.35,2.39,18)]):
  r*=sz
  for j in (h,h+.075,h+.315):torus('gold',x,y,Z(j),r,.031*sz,48)
  for i in range(n):
   a=tau*i/n;X=x+r*cos(a);Y=y+r*sin(a)
   if random.random()<.077:continue
   rod('gold',(X,Y,Z(h-.04)),(X,Y,Z(h+.4)),.013*sz,5)
   q=a+pi/n;X=x+r*cos(q);Y=y+r*sin(q)
   length=R(.32,.445)*sz
   turn('opal' if R(0,1)>(.245 if y>0 else .58) else 'pearl',X,Y,Z(h),[(.018*sz,-length-.07),(.056*sz,-length),(.056*sz,0),(.025*sz,.026)],8,R(.45,1.12))
 orb('opal',x,y,Z(2.73),.25*sz,.22*sz)
 light(x,y,Z(2.43),1.33 if y>0 else 1.08)
chandelier(0,2.56,6.18,1)
chandelier(0,-4.11,6.18,.83)
def lamp(x,y,z,a):
 u,v=cos(a),sin(a)
 def P(q,h=0):return (x+u*q,y+v*q,z+h)
 box('bronze',x,y,z,.12,.22,1.0,a)
 for h in [-.345,.345]:
  rod('gold',P(0,h),P(.265,h),.03)
  cyl('gold',*P(.26,h-.04),.134,.08,12)
 live=not (y>4 and x<0 or x>6 or x>0 and y< -6)
 cyl('opal' if live else 'pearl',*P(.26,-.31),.109,.62,24)
 for i in range(6):
  q=i*tau/6;X,Y,H=P(.26)
  rod('gold',(X+.116*cos(q),Y+.116*sin(q),H-.37),(X+.116*cos(q),Y+.116*sin(q),H+.37),.009)
 if live:light(*P(.395),.43 if x<0 else .31)
for x in (-2.8,2.8):
 lamp(x,-7.29,2.26,pi/2)
 lamp(x,-1.18,1.88,-pi/2)
 lamp(x,5.67,1.93,-pi/2)
for s in [-1,1]:
 lamp(s*7.98,-.85,1.96,0 if s<0 else pi)
# Concierge desk | curved ends with reeded walnut, stepped marble and brass trim
def deskBand(m,r,z1,z2):
 X,Y=-5.89,-4.02
 for s in [-1,1]:
  for i in range(21):
   a=(i/20-.5)*pi+(0 if s==1 else pi)
   for z in [z1,z2]:
    k=add(m,(X+r*cos(a),Y+s*1.74+r*sin(a),z),(cos(a),sin(a),0),(r*a,z))
   if i:quadidx(m,k-3,k-1,k,k-2)
  box(m,X+r*s,Y,(z1+z2)*.5,.021,3.48,z2-z1)
def deskTop(m,r,z,h):
 # capped rectangle with semicircular ends
 box(m,-5.89,-4.02,z,.001+r*2,3.479,h,step=.24)
 for s in [-1,1]:
  for i in range(24):
   a=(i/24-.5)*pi+(0 if s==1 else pi)
   for Z in [z-h/2,z+h/2]:
    poly(m,[(-5.89,-4.02+s*1.74,Z),*[( -5.89+r*cos(q),-4.02+s*1.74+r*sin(q),Z)for q in (a,a+pi/24)]])
 deskBand(m,r,z-h*.5,z+h*.5)
deskTop('basalt',.579,.11,.21)
deskBand('teak',.512,.12,1.12)
for j in range(52):
 for s in [-1,1]:box('teak',-5.89+s*.529,-4.02+(j-25.5)*.067,.61,.052,.044,.96,t=R(.60,1.06))
for s in [-1,1]:
 for j in range(25):
  a=(j/25-.5)*pi+(0 if s==1 else pi)
  box('teak',-5.89+.528*cos(a),-4.02+s*1.74+.528*sin(a),.61,.052,.042,.96,a,R(.69,1.15))
for z,r,h,m in [(.22,.57,.04,'gold'),(.95,.574,.023,'gold'),(1.018,.57,.07,'basalt'),(1.09,.615,.095,'stone'),(1.153,.639,.032,'gold'),(1.191,.656,.049,'basalt')]:deskTop(m,r,z,h)
# narrow key cabinet, pigeon holes, clock, key tags
box('teak',-8.108,-4.12,1.91,.33,4.82,2.58)
for h in [.56,1.02,3.2,3.3]:box('teak',-7.99,-4.12,h,.59,5.03,.115)
for k in range(15):
 Y=-6.425+k*.3285
 box('teak',-7.81,Y,2.09,.31,.03,2.22)
 for j in range(7):
  if k>=14:continue
  z=1.08+j*.293
  box('bronze',-7.643,Y+.164,z+.029,.012,.116,.05)
  for v0 in (0,1):
   for u0 in (0,1):
    jj=add('tags',(-7.634,Y+.11+.108*u0,z+.007+.041*v0),(1,0,0),((k+u0)/14,1-(j+1-v0)/8))
  quadidx('tags',jj-3,jj-2,jj,jj-1)

  if random.random()<.27:box('paper',-7.781,Y+.154,z+.064,.22,.258,.04,R(-.09,.1),R(.68,1))
  elif random.random()<.22:
   rod('gold',(-7.76,Y+.162,z+.272),(-7.76,Y+.162,z+.143),.009,5)
   box('gold',-7.74,Y+.16,z+.125,.02,.054,.08)
for j in range(8):box('teak',-7.82,-4.12,1.096+j*.293,.34,4.68,.045)
word('C O N C I E R G E',-8.274,-4.12,3.81,.46,'brass',pi/2,1)
for X,Y in [(-5.56,-2.61)]:
 h=1.215
 cyl('teak',X,Y,h,.142,.043)
 turn('gold',X,Y,h+.046,[(.128,0),(.129,.017),(.112,.022),(.085,.085),(.055,.103),(.02,.109),(.02,.138),(.039,.141),(.039,.161),(0,.161)],32)
for y in (-5.42,-3.16,-4.93):
 a=R(-.18,.18)
 for j in range(random.randint(1,4)):
  z=1.224+j*.069
  box('teak',-5.8,y,z,.49,.33,.015,a+j*.04)
  box('paper',-5.8,y,z+.032,.468,.318,.052,a,R(.5,.88))
  box('teak',-5.8,y,z+.061,.49,.33,.012,a)
# Club tables with spiral veneered bases
def table(x,y,r,h):
 turn('teak',x,y,0,[(0,.01),(r*.63,.01),(r*.64,.041),(r*.53,.08),(.141,.136),(.112,h-.16),(r*.72,h-.097)],28)
 for H in [.066,h-.099]:torus('gold',x,y,H,r*.56,.022)
 cyl('gold',x,y,h-.085,r*.974,.071,36)
 cyl('basalt',x,y,h-.056,r,.055,40)
table(4.8,2.33,.71,.485);table(5.13,-4.49,.58,.46)
def vase(x,y,h,r):
 turn('celadon',x,y,h,[(.45*r,0),(.62*r,.01),(.83*r,r*.53),(r,r*1.05),(.99*r,r*1.23),(.91*r,r*1.43),(.58*r,1.76*r),(.51*r,2.1*r),(.62*r,2.23*r),(.55*r,2.29*r),(.41*r,2.22*r),(.405*r,1.87*r)],32)
 for k in [.2,1.45,2.1]:torus('gold',x,y,h+r*k,r*(.70 if k==.2 else .90 if k==1.45 else .52),.009)
vase(4.99,2.15,.485,.151);vase(-5.94,-6.03,1.215,.164)
# Stone sea wall and turned balusters
for x,y,w,d in [(0,12,18,.42),(-8.8,9,.42,6),(8.8,9,.42,6)]:
 for z,t,h,m in [(.09,1,.18,'wall'),(.196,1.08,.054,'stone'),(.91,.91,.11,'wall'),(.99,1.13,.069,'stone')]:
  box(m,x,y,z,w*t if w<1 else w,d*t if d<1 else d,h)
 for j in range(round(max(w,d)/.32)):
  u=(j+.5)*.32-max(w,d)/2
  if w>1 and (-5.32<u<-4.32 or 1.4<u<2.08):
   stub=J(.27,.56)
   turn('stone',u,12,0,[(.118,.21),(.118,.284),(.086,.301),(.078,stub),(.05,stub+.027),(0,stub+.017)],13,.73)
   continue
  X=x+(u if w>1 else 0);Y=y+(u if w<1 else 0)
  turn('stone',X,Y,0,[(.118,.21),(.118,.284),(.086,.301),(.067,.336),(.083,.473),(.122,.572),(.112,.628),(.061,.72),(.067,.79),(.12,.815),(.12,.861)],16,R(.63,1.05))
for x in [-8.8,-6,-3,0,3,6,8.8]:
 for z,w,h,m in [(.55,.55,1.1,'wall'),(1.1,.67,.13,'stone'),(1.19,.6,.051,'basalt')]:box(m,x,12,z,w,w,h)
for x in [-8.8,8.8]:
 box('spall',x,9,.59,.55,.55,1.18)
 box('stone',x,9,1.18,.66,.66,.12)
# Ocean plinth and exterior on the bluff
box('spall',0,1.77,-2.34,18.12,21.18,4.66,step=1)
# Side arcade openings have a continuous sill
for s in [-1,1]:box('stone',s*8.79,-.8,-.13,.55,14.66,.25)
# Architectural planters
def pot(x,y,h):
 turn('celadon',x,y,0,[(.29*h,0),(.38*h,.02*h),(.38*h,.13*h),(.33*h,.18*h),(.484*h,.48*h),(.56*h,.75*h),(.53*h,.89*h),(.59*h,.91*h),(.59*h,.991*h),(.48*h,h),(.46*h,h*.813)],36)
 cyl('soil',x,y,h*.84,.503*h,.032)
 for z,r in [(.135,.375),(.894,.542),(.982,.588)]:torus('stone',x,y,z*h,r*h,.016)
# Botanical geometry: curved fronds with individual tapered, folded, wind-swept pinnae
def palm(x,y,z,height,spread,lean=(0,0),n=12):
 top=V((x+lean[0],y+lean[1],z+height))
 base=V((x,y,z))
 q=[base+(top-base)*(j/14)+V((-.1*sin(j/14*pi),.21*sin(j/14*pi),0))*height*.27 for j in range(15)]
 thick=.065+height*.022
 path('bark',q,[thick*(1.1+.5*max(0,1-j*.45)-.022*j)for j in range(15)],14)
 for j in range(5):
  a=tau*j/5
  orb('bark',top.x+.12*cos(a),top.y+.12*sin(a),top.z-.04,.105*spread/2,.18*spread/2)
 for j in range(n):
  a=j*2.399+R(-.41,.41)+x*.265+y*.348
  s=V((cos(a),sin(a),0));v=V((-s.y,s.x,0));k=V((0,0,1))
  tilt=(j/n)**1.31
  L=spread*R(.65,1.23)
  down=J(.84,1.26)
  drift=J(.06,.28) if height>3 else J(.01,.11)
  old=(j<2 and J(0,1)<.76)
  def spine(t):
   return top+L*(s*((1.08-tilt*.53)*t)+k*((.49+tilt*.47)*t-(1.05-tilt*.92)*t*t*down)+v*(t*t*.149)+V((drift*t*t,-.056*t,0)))
  tint=R(.46,1.28)
  path('stem',[spine(t/9) for t in range(10)],[L*.012*(1-.095*t) for t in range(10)],5,tint)
  N=34 if L>2 else 23
  for l in range(N):
   for side in (-1,1):
    if J(0,1)<(.24 if old else .041):continue
    tt=.088+(l+R(-.27,.27))*.89/N
    width=(.029-.014*tt)*L*R(.58,1.2)
    W=L*(.048+.17*sin(tt*pi)**.61)*R(.87,1.15);bend=R(.65,1.48)
    P=spine(tt);S=(spine(tt+.025)-P).normalized()
    T=(v*side*.92+S*(.34+tt*.73)+k*.075)
    normal=S.cross(T)*side;normal.normalize()
    tone=tint*R(.73,1.17)
    mat="dry" if old or J(0,1)<.017 else "blade"
    for u,b in [(0,.41),(.42,1),(.78,.65),(1,.017)]:
     p=P+W*(T*u-k*(bend*u**2*.83))
     for w in [-1,1]:
      K=add(mat,p+S*w*b*width*.57,(normal+v*(side*u*.63)-s*(.31*w)).normalized(),(.5+.49*w,u),tone)
     if u:quadidx(mat,K-3,K-1,K,K-2)
def vine(x,y,z,L,dx,dy):
 n=max(3,int(L*5));P=[]
 for i in range(n+1):
  t=i/n;P.append(V((x+.09*sin(i*1.35)+dx*t,y+.061*cos(i*1.81)+dy*t,z-t*L)))
 path('stem',P,.012,4)
 for i,p in enumerate(P):
  for j in range(2):
   a=R(0,pi)+j*pi;r=R(.045,.171)
   u=V((cos(a),sin(a),J(-1.45,-.58)));v=V((-sin(a),cos(a),0));t=R(.47,1.21)
   for d,w in [(0,.01),(.24,.51),(.56,.48),(1.21,.01)]:
    for b in [-1,0,1]:
     q=p+u*r*d+v*b*w*r+V((0,0,r*(.47*sin(d*pi)-abs(b)*.139)))
     N=V((u.x+b*v.x*.61,u.y+b*v.y*.61,.64-.52*d)).normalized()
     K=add('ivy',q,N,(.5+b*.49,d*.79),t)
     if d and b!=-1:quadidx('ivy',K-4,K-3,K,K-1)
for x,y,h,b in [(-7.29,4.73,.97,2.16),(-3.62,4.94,.66,1.54),(3.79,-1.82,.87,1.99),(7.54,5.03,.81,1.8),(-7.36,-1.16,.82,1.67),(7.41,-6.62,.91,1.92),(-3.88,-6.86,.72,1.72),(3.87,6.95,.61,1.37)]:
 pot(x,y,h);palm(x,y,h*.86,b,b*1.05,(R(-.36,.36),R(-.45,.45)),10)
for x,y,z,h,l,dx,dy in [(-9.43,10.51,-2.5,7.14,3.99,2.77,.02),(9.8,12,-3.2,7.5,4.13,-2.91,1.02),(-7.57,15.1,-4.3,6.49,3.26,2.53,1.3),(4.29,17,-4.76,5.57,3.95,2,1.1),(-10.4,3.81,-2.51,6.57,3.41,.62,1.45),(11.23,1.42,-2.2,5.53,3.64,-.82,1.09),(11.3,-6.3,-2.16,6.5,3,-1.23,.85),(-12,16,-3.15,8.6,4.22,1.61,1.3),(13.48,14,-3.21,9.4,4.26,1.56,.33)]:
 palm(x,y,z,h,l,(dx,dy),patina.randint(16,20))
for X,Y,Z,N in [(-3.16,5.39,5.76,12),(2.57,5.47,5.73,8),(-7.91,-.19,5.65,9),(6.36,5.46,5.73,8),(7.95,-.87,5.64,6),(-2.88,-1.47,5.73,5),(7.95,-6.25,5.74,7),(-5.86,-7.19,5.66,9),(3.12,-.21,5.72,6),(-8.12,1.1,5.7,6)]:
 for j in range(N):
  vine(X+R(-.81,.81),Y+R(-.19,.19),Z,R(.5,3.57),R(-.42,.42),R(-.42,.29))
# Mossy rubble and washed-up leaves, clusters along the drainage paths
for cx,cy,sz in [(-3.23,4.89,1.5),(3.39,5.53,1.9),(-6.4,1.1,1.23),(7.53,-2.87,1.21),(3.6,-6.71,1),(-7.1,8.5,1.9),(6.61,10.2,2.11),(-3.4,-1.77,1.07),(5.08,7.86,1.38),(-4.96,-2.15,.96),(-.81,1.27,1.14),(1.76,-4.92,.88)]:
 for j in range(80):
  a=R(0,tau);r=R(.12,1.22)**1.56*sz
  x,y=cx+r*sin(a),cy+r*cos(a)
  if abs(x)>8.45 or y>11.78 or y<-7.4:continue
  u=V((cos(a*4),sin(a*4),0));v=V((-u.y,u.x,0));scale=R(.015,.22)
  p=V((x,y,R(.0013,.0047)));t=R(.41,1.22)
  if j<31:
   for l,w in [(0,.035),(.38,.27),(.7,.2),(1,.02)]:
    for i in (-1,0,1):
     K=add('fallen',p+(u*l+v*w*i+V((0,0,(abs(i)*.073+l*l*.15))))*scale,(v*(-i*.4)+V((0,0,1))).normalized(),(.5+.49*i,l),t)
     if l and i!=-1:quadidx('fallen',K-4,K-3,K,K-1)
  elif j<57:
   scale*=.49;P=[p,p+u*scale,p+(u*.69+v*.54)*scale,p+(u*.08+v*.27)*scale];C=p+(u*.36+v*.26+V((0,0,R(.07,.48))))*scale
   for i in range(4):poly('chips',[P[i-1],P[i],C],t)
  else:
   scale*=J(.23,.72)
   zDrop=V((0,0,R(.01,.09)))
   poly('shard',[p,p+(u*.63-v*.13)*scale,p+u*scale,p+(u*J(.31,.8)+v*.35+zDrop)*scale,p+(u*.07+v*.18)*scale],t)
# Secondary modeled details are generated separately to keep the architectural layout fixed.
exec(compile((Path(__file__).parent/'details.py').read_text(),'details.py','exec'))
# Scan imports evaluated, reduced, placed, then batched with the authored geometry.
def scanned(name,material,places,ratio,plants=False):
 bpy.ops.import_scene.gltf(filepath=str(D/(name+'.gltf')))
 oo=sorted(bpy.context.selected_objects,key=lambda a:a.name)
 if name=='vintage_suitcase':oo=oo[:4]
 shapes=[]
 for ob in oo:
  if ratio<1:
   mod=ob.modifiers.new('Low relief','DECIMATE');mod.ratio=ratio;mod.use_collapse_triangulate=True
  obj=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
  msh=bpy.data.meshes.new_from_object(obj)
  mat=ob.matrix_world.copy()
  if plants: mat.translation=(0,0,0)
  if name=='vintage_suitcase':mat.translation.x-=.458
  msh.transform(mat);shapes.append(msh)
 for i,(x,y,z,s,a) in enumerate(places):
  for src in ([shapes[i%len(shapes)]] if plants else shapes):
   me=src.copy();me.transform(Matrix.Translation(V((x,y,z)))@Matrix.Rotation(a,4,'Z')@Matrix.Scale(s,4))
   extract(me,material,R(.84,1.12))
   bpy.data.meshes.remove(me)
 for ob in oo:bpy.data.objects.remove(ob,do_unlink=True)
scanned('sofa_03','couch',[(6.62,2.23,.004,1.09,-pi/2-.09),(4.94,.056,.005,.92,pi-.08),(6.59,-4.22,.006,.95,-pi/2+.16),(-6.6,2.77,.007,1.06,pi/2+.048)],1)
scanned('vintage_suitcase','case',[(-4.44,-4.45,.004,1.04,.44),(-4.18,-5.51,.006,.94,-.24),(5.62,3.56,.009,.87,-1.82)],.79)
sites=[(-7.4,4.8),(-3.51,4.73),(3.29,-1.68),(7.68,4.92),(-7.36,-1.16),(7.48,-6.68),(-3.89,-6.92),(3.92,7.27),(-2.88,6.88),(-7.62,10.75),(7.52,9.63),(7.8,-2.68),(-7.44,1.03),(3.42,5.64),(7.74,11.45),(-5.72,11.35),(-7.69,8.66),(5.68,11.72),(7.9,1.3),(-7.61,6.67),(-3.48,-.82),(3.31,-6.91),(-7.33,-6.72)]
def clumps(n,k):
 return [(X+R(-.74,.74),Y+R(-.76,.76),.002,R(.58,1.34)*k,R(-3,3)) for X,Y in sites for _ in range(n)]
scanned('fern_02','fern',clumps(3,1.49)+[(-7.83,-2.63,3.35,1.1,1),(2.8,5.6,2.98,.92,2),(-3.02,-1.28,2.96,.72,1.9),(5.9,11.91,1.219,.84,2)],.7,True)
scanned('calathea_orbifolia_01','hosta',clumps(2,2.31),.39,True)
scanned('anthurium_botany_01','aroid',clumps(1,1.85),.23,True)
# Export the authored meshes. The runtime binary only contains render attributes.
metadata={};i0=v0=0
with open(D/'scene.raw','wb') as f:
 for name,(vv,ff) in B.items():
  vv=np.asarray(vv,np.float32);ff=np.asarray(ff,np.uint32)
  if '--save' in sys.argv:
   me=bpy.data.meshes.new(name);me.from_pydata(vv[:,:3].tolist(),[],ff.tolist());me.update()
   me.normals_split_custom_set_from_vertices(vv[:,3:6].tolist());u=me.uv_layers.new();u.data.foreach_set('uv',np.ascontiguousarray(vv[ff.flatten(),6:8]).flatten())
   o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
   ma=bpy.data.materials.new(name);ma.use_nodes=True;me.materials.append(ma)
   source={'stone':'breccia','pearl':'breccia','basalt':'breccia','dry':'leaf','linen':'chips','china':'breccia','thread':'teak','gold':'oxide','brass':'oxide','celadon':'turq','bronze':'patina','paper':'chips','soil':'leaf','stem':'bark'}.get(name,name)
   fn=os.path.abspath(os.getenv('OUTPUT','dist/assets')+'/'+source+'.jpg')
   if not os.path.isfile(fn):fn=os.path.abspath('dist/assets/'+source+'.jpg')
   if os.path.isfile(fn):
    tex=ma.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(fn,check_existing=True)
    ma.node_tree.links.new(tex.outputs[0],ma.node_tree.nodes.get('Principled BSDF').inputs[0])
  metadata[name]=[v0,len(vv),i0,len(ff)*3]
  print('batch',name,len(vv),len(ff),flush=True)
  v0+=len(vv);i0+=len(ff)*3
  f.write(struct.pack('<III',len(vv),len(ff),int(name not in ['glass','shard','opal','paper','ink','ivy','fallen','blade','fern','aroid','hosta','chips'])))
  f.write(vv.tobytes());f.write(ff.tobytes())
print('TOTAL',v0,i0//3)
(D/'batches.json').write_text(json.dumps(metadata))
np.asarray(lamps,np.float32).tofile(str(D/'lights.raw'));(D/'lights.json').write_text(json.dumps(lamps))
if '--save' in sys.argv:
 me=bpy.data.meshes.new('Promenade');me.from_pydata([(-9,-8,0),(9,-8,0),(9,12,0),(-9,12,0)],[],[(0,1,2,3)])
 bpy.context.collection.objects.link(bpy.data.objects.new('Promenade',me))
 bpy.ops.wm.save_as_mainfile(filepath=str(D/'Marisol.blend'),compress=True)
