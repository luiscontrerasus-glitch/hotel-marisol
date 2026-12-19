"""Small-scale Blender geometry for the hotel. Executed in hotel.py after the architecture."""
# Damaged account slips with buckled edges. Printed atlas cells are selected per sheet.
def receipt(x,y,z,a,scale,cell,curl):
 U=V((cos(a),sin(a),0));W=V((-sin(a),cos(a),0));P=V((x,y,z))
 phase=J(0,tau)
 for j in range(9):
  for i in range(7):
   s=i/6;t=j/8
   H=curl*((s**6+t**7)*.016+.005*abs(cos(t*6.28+phase))*(1-s)**4)
   N=V((0,0,1))-U*(s**5*curl*.55)-W*(t**6*curl*.46)
   K=add('folio',P+U*((s-.5)*.191*scale)+W*((t-.5)*.254*scale)+V((0,0,H)),N.normalized(),((cell%2+.992*s+.004)*.5,1-(cell//2+.996-t*.992)*.5))
   if i*j:quadidx('folio',K-8,K-7,K,K-1)
for j in range(16):
 receipt(J(-5.18,-3.63),J(-5.8,-1.96),.0019+(j%7)*.00097,J(-2.1,1.6),J(.7,1.22),j%4,J(.19,1.2))
for j in range(4):
 receipt(-5.64+.023*j,-4.38-.046*j,1.217+j*.003,-1.76+.17*j,1.09,j,.47)
# Open folio, shaped spine, cover corners and curved page block
x,y,z=-5.68,-3.827,1.218
box('teak',x,y,z+.009,.38,.543,.017,.0,.55)
for side in (-1,1):
 for k in range(6):
  for j in range(5):
   for i in range(13):
    u=i/12;v=j/4
    co=(x+(v-.5)*.345,y+side*u*.26,z+.022+.0042*k+.027*sin(u*pi*.93)+.003*sin(k+j*.28)*u)
    n=V((0,-side*.29*cos(pi*u),1)).normalized()
    idx=add('folio' if k==5 else 'paper',co,n,((u if side>0 else 1-u)*.486+(.508 if side>0 else .006),.499-v*.49),.92-.022*(5-k))
    if i*j:quadidx('folio' if k==5 else 'paper',idx-14,idx-13,idx,idx-1)
rod('gold',(-5.433,-3.639,1.226),(-5.477,-3.88,1.226),.007)
# Brass reading light with pleated silk diffuser
def shadedLamp(x,y,z):
 turn('gold',x,y,z,[(0,0),(.145,0),(.148,.029),(.122,.042),(.11,.047),(.084,.069),(.051,.094),(.028,.11),(.024,.425),(.062,.457),(.049,.48),(.036,.53)],28)
 for h,r in [(.04,.133),(.125,.035),(.412,.038),(.47,.065),(.692,.149),(.422,.234)]:torus('gold',x,y,z+h,r,.006,32)
 for i in range(81):
  a=tau*i/80;r=.01*(i%2)
  for H,VV in [(.424,.232),(.53,.199),(.692,.146)]:
   N=V((cos(a+.29*(1-2*(i%2))),sin(a+.29*(1-2*(i%2))),.32)).normalized()
   K=add('silk',(x+(VV-r)*cos(a),y+(VV-r)*sin(a),z+H),N,(a/.55,H*2),.83+.17*(i%2))
  if i:
   for k in [K-1,K]:quadidx('silk',k-4,k-1,k,k-3)
 rod('gold',(x,y,z+.518),(x,y,z+.717),.011)
 orb('gold',x,y,z+.729,.023)
 light(x,y,z+.49,.32)
shadedLamp(-6.075,-4.28,1.215)
# Tarnished brass keys and fobs. Number strips share the original room-tag atlas.
for x,y,z,a in [(-5.59,-2.96,1.222,.41),(-5.37,-4.36,1.224,1.61),(-5.71,-2.25,1.223,-.81),(4.61,2.04,.491,-.08)]:
 u=V((cos(a),sin(a),0));v=V((-u.y,u.x,0))
 torus('gold',x,y,z,.022,.0029,18)
 p=V((x,y,z));rod('gold',p+u*.021,p+u*.104,.0046)
 for j in [.079,.091,.102]:rod('gold',p+u*j,p+u*j+v*.013,.003)
 F=p-u*.059
 box('bronze',*F,.081,.035,.009,a)
 for j in (0,1):
  for i in (0,1):
   K=add('tags',F+(i-.5)*.073*u+(j-.5)*.034*v+V((0,0,.005)),(0,0,1),((5+i)/14,1-(3-j)/8))
 quadidx('tags',K-3,K-2,K,K-1)
# Leftover porcelain, partly submerged in the shadow of the sofa.
def china(x,y,z):
 turn('china',x,y,z,[(0,0),(.08,0),(.102,.009),(.107,.018),(.104,.021),(.084,.013),(.063,.008),(0,.007)],32)
 torus('gold',x,y,z+.02,.104,.0018,30)
 turn('china',x,y,z,[(.036,.009),(.036,.016),(.047,.032),(.053,.071),(.06,.093),(.056,.093),(.05,.072),(.042,.039),(.024,.026),(0,.026)],32)
 torus('gold',x,y,z+.093,.058,.0018,32)
 path('china',[(x+.044+.042*cos(a*pi/14),y,z+.056+.027*sin(a*pi/14))for a in range(-7,8)],.006,7)
 cyl('soil',x,y,z+.028,.035,.004)
china(4.61,2.55,.486);china(5.47,-4.66,.461);receipt(4.46,2.144,.489,1.24,.81,2,.53)
# Dried flowers and the brittle remains of the arrangement
for X,Y,Z in [(4.99,2.15,.76),(-5.94,-6.03,1.51)]:
 for j in range(17):
  a=J(0,tau);length=J(.25,.69);width=J(.12,.32)
  U=V((cos(a),sin(a),0));W=V((0,0,1))
  stem=[V((X,Y,Z))+U*width*t**1.9+W*(length*t-.27*t**4*width) for t in (0,.24,.48,.76,1)]
  path('stem',stem,[.0048,.0045,.0034,.002,.001],5)
  for k in range(3):
   p=stem[-1]+U*.016*k;orb('fallen',*p,.017*J(.75,1.29),.033,J(.43,.85),7)
# Torn linen curtains. Folds widen below the brass rings and twist towards the sill.
def linen(x,y,z,wide,length,orientation):
 a=orientation;U=V((cos(a),sin(a),0));N=V((sin(a),-cos(a),0));C=V((x,y,z));up=V((0,0,1))
 rod('gold',C-U*(wide*.52),C+U*(wide*.54),.027)
 phase=J(.1,4)
 cols=54;rows=30
 torn=[J(.006,.048)+(J(.06,.28) if J(0,1)<.117 else 0) for i in range(cols+1)]
 for k in range(9):
  b=C+U*(wide*(k/8-.5))
  path('bronze',[b+N*cos(a*tau/12)*.047+up*sin(a*tau/12)*.047 for a in range(13)],.006,5)
 for j in range(rows+1):
  t=j/rows
  for i in range(cols+1):
   u=i/cols
   folds=u*tau*7.8+.28*sin(phase+t*6+u*4)+.23*sin(u*14+t*1.4)
   shift=(.05+.046*t)*sin(folds)+.22*sin(t*2.6)*t+.036*cos(u*12+t*2)
   co=C+U*(wide*(u-.5)*(1-.14*sin(t*4))+.22*t*t)+N*shift-up*((length+.071*sin(u*9+phase)-.34*(u-.5)-torn[i]*t**4)*t+.03)
   n=(N-U*(cos(folds)*2)+up*.11*sin(phase+5*t)).normalized()
   K=add('linen',co,n,(u,1-t),J(.91,1.05))
   if i*j and not (t>.74 and i in [9,43] or (t>.86 and i in [11,12])):quadidx('linen',K-cols-2,K-cols-1,K,K-1)
linen(8.014,3.867,3.14,1.42,2.37,-pi/2)
linen(8.008,-5.72,3.11,1.48,2.19,-pi/2)
linen(-8.006,1.11,3.17,1.5,2.32,pi/2)
linen(-7.28,5.48,3.1,1.18,2.931,0)
linen(7.05,5.49,3.1,1.38,2.809,0)
# Epiphytic stems and wrapping aerial roots growing down the limestone.
def leaflet(p,angle,size,upright=False):
 U=V((cos(angle),sin(angle),.57 if upright else -.74));W=V((-U.y,U.x,0));H=V((0,0,1))
 twist=J(-.4,.4);tone=J(.56,1.16)
 for j in range(7):
  u=j/6;w=(.036+.379*sin(u*pi)**.66)*(1.2-u*.54)
  for k in (-1,0,1):
   q=p+size*(U*u+W*k*w+H*(.31*sin(u*pi)-.11*abs(k)+twist*k*w))
   n=(H*.83+U*.37+W*(k*.45)).normalized()
   i=add('ivy',q,n,(.5+k*.49,.01+u*.98),tone)
   if j and k!=-1:quadidx('ivy',i-4,i-3,i,i-1)
def climber(x,y,H):
 for i in range(7):
  angle=J(0,tau);spin=J(-2.4,2.4);height=J(.28,H)
  pts=[]
  for j in range(31):
   f=j/30;z=f*height;a=angle+spin*f+.174*sin(f*8+angle)
   r=(.545/max(abs(sin(a)),abs(cos(a))) if z<.69 or z>2.76 else .359+.032*sin(4*f+angle)**2)
   if .65<z<.9:r=max(r,.528-(z-.65)*.64)
   if 2.51<z<2.76:r=max(r,.39+(z-2.51)*.49)
   p=V((x+r*cos(a),y+r*sin(a),z+.01))
   pts.append(p)
   if J(0,1)<.57:leaflet(p,a+J(-1.04,1.04),J(.055,.229),z<.35)
  path('stem',pts,[.018-.012*k/30 for k in range(31)],5,.68)
for x,y,h in [(-2.8,-.85,2.44),(2.8,6,3.15),(-2.8,6,1.25),(7.98,-.85,1.66),(-2.8,-7.17,1.32),(2.8,-.85,.67)]:
 climber(x,y,h)
# Ground-cover clumps, stems and wet leaf litter.
for X,Y,Z,L in [(-2.84,-1.21,.005,1.51),(2.86,-.77,.005,1.12),(2.88,5.44,.003,1.33),(-3.15,6.24,.005,1.24),(3.48,6.95,.006,1.6),(-5.78,10.41,.004,1.83),(6.84,11.69,.002,1.9),(-6.98,-1.54,.002,1.8),(7.73,-6.58,.001,1.27),(-3.72,-6.86,.003,1.22),(6.31,.066,.002,1.21),(-5.61,4.62,.003,.93)]:
 for j in range(14):
  a=J(0,tau);u=V((cos(a),sin(a),0));v=V((u.y,-u.x,0));distance=J(.34,L)
  Q=V((X,Y,Z));pts=[]
  for k in range(8):
   p=Q+u*(distance*k/7)+v*.052*sin(k+j)+V((0,0,.013+.019*sin(k*.76)**2))
   pts.append(p)
   if k<5 or J(0,1)>.56:leaflet(p,a+(-1 if k%2 else 1)*J(.36,1.45),J(.046,.152)*(1.2-.07*k),True)
  path('stem',pts,.005,4,.63)
# Wiry trailing roots, dense along damp arch shoulders, ending at different heights
for X,Y,H in [(-3.51,5.41,5.42),(-2.31,5.48,5.54),(2.17,5.5,5.79),(7.51,5.5,5.47),(-3.1,-1.29,5.59),(6.15,-.35,5.91),(-7.49,-7.17,5.9)]:
 for j in range(12):
  length=J(.62,3.88);a=J(0,tau);pts=[];x0=X+J(-.56,.56)
  for k in range(18):
   t=k/17;pts.append(V((x0+.066*sin(a+t*12)+.135*t,Y+.064*cos(a+t*8),H-t*length)))
   if j%4==0 and k%2==1:leaflet(pts[-1],a+k,J(.064,.18))
  path('stem',pts,[.014-.012*f/17 for f in range(18)],4,.59)
# Twigs, dislodged sections of stone and splintered shutter slats.
for X,Y in [(-3,-1.37),(2.9,5.43),(-4.44,7.56),(6.93,9.45),(-7.01,2.74),(5.91,-1.14),(1.79,11.31),(-4.8,11.24)]:
 for j in range(18):
  x=X+J(-.78,.78);y=Y+J(-.59,.55)
  a=J(0,tau);r=J(.032,.142)
  U=V((cos(a),sin(a),0));W=V((-U.y,U.x,0))
  base=V((x,y,.002));pts=[]
  for i in range(6):
   b=tau*i/6
   pts.append(base+r*(U*cos(b)*J(.54,1)+W*sin(b)*J(.33,.72)))
  high=base+V((0,0,r*J(.14,.58)))
  lip=[p*.68+high*.32+V((0,0,r*J(.064,.167))) for p in pts]
  for i in range(6):
   poly('chips',[pts[i-1],pts[i],lip[i],lip[i-1]],J(.58,.95))
   poly('chips',[lip[i-1],lip[i],high],J(.46,1.12))
 for j in range(12):
  a=J(-.67,.69);x=X+J(-.85,.85);y=Y+J(-.55,.55)
  if j<3:box('teak',x,y,.012+j*.014,J(.26,.87),.041,.018,a,.64)
  else:path('bark',[(x+a*k*.17,y+k*.089+J(-.05,.05),.015+J(0,.022)) for k in range(5)],[.015,.013,.009,.006,.003],5)
# One ripped, fallen palm frond, still joined to its rachis
for x,y,a,b in [(-4.35,4.4,-.659,1.85),(4.4,-2.81,1.69,1.29),(2.6,8.2,-.81,1.94),(-1.65,-.46,-1.99,1.63)]:
 U=V((cos(a),sin(a),0));W=V((-U.y,U.x,0));P=V((x,y,.009));up=V((0,0,1))
 def rachis(t):return P+U*b*t+W*(.22*sin(t*pi))+up*(.016+.069*sin(t*pi)**2)
 path('stem',[rachis(k/16) for k in range(17)],[.022-.02*k/16 for k in range(17)],6)
 for j in range(3,31):
  for side in (-1,1):
   if J(0,1)<.11:continue
   t=j/31;p=rachis(t);r=J(.25,.49)*sin(pi*t)**.48
   for v,w in [(0,.24),(.28,1),(.72,.68),(1,.014)]:
    q=p+(U*.66+W*side*.91)*r*v; q.z=(1-v)*p.z+.007+J(.01,.059)*sin(v*pi)
    for k in [-1,1]:
     K=add('dry',q+U*k*w*.024,(up+U*k*.28).normalized(),(.5+.49*k,v),J(.43,1.16))
    if v:quadidx('dry',K-3,K-1,K,K-2)
