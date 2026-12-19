"""Procedural surface synthesis. Units in the court map are metres measured from the entrance."""
import numpy as np, math, os, random
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter, map_coordinates
from pathlib import Path
out=Path(os.getenv('OUTPUT','dist/assets'));out.mkdir(exist_ok=True,parents=True)
D=Path(os.getenv('STUDIO','/tmp/mat'))
rng=np.random.default_rng(87);random.seed(21)
def save(name,a,q=92):
 im=a if isinstance(a,Image.Image) else Image.fromarray(np.uint8(np.clip(a*255+.5,0,255)))
 im.save(out/(name+'.jpg'),quality=q,subsampling=0,optimize=True)
def sat(x):return np.clip(x,0,1)
def ns(w,h=None):
 h=h or w
 a=rng.standard_normal((h,w),dtype='float32')
 return np.asarray(Image.fromarray(a).resize((N,N),Image.Resampling.BICUBIC))
def fb(w,n=6,f=.625):
 return sum(ns(w<<i)*f**i for i in range(n))
def fracture(draw,x,y,a,scale,width,steps,level=0):
 old=a
 for i in range(steps):
  d=random.uniform(.55,1.3)*scale
  a=a*.71+old*.29+random.uniform(-.7,.7)
  u,v=x+d*math.sin(a),y+d*math.cos(a)
  w=width*(1-.84*i/steps)*random.uniform(.41,1.6)
  draw.line([x,y,u,v],int(218*min(1,w*1.2)),max(1,int(w)))
  if random.random()<.075 and level<2:
   fracture(draw,x,y,a+random.choice([1,-1])*random.uniform(.39,1.21),scale*.56,w*.64,int(steps*random.uniform(.23,.55)),level+1)
  x,y=u,v
N=2048
Y,X=np.mgrid[:N,:N].astype('float32')/N
# A non-repeating map of cracks, sediment and potential standing water.
U=X*18-9;V=Y*20-8
field=fb(5,9,.67);silt=fb(11,8,.68);micro=fb(95,5,.81)
edge=np.minimum(8.26-abs(U),np.minimum(V+7.45,11.74-V))
for y in [-.85,6.]:
 for x in [-2.8,2.8]:
  edge=np.minimum(edge,np.maximum(abs(U-x),abs(V-y))-.51)
for x,y,r in [(-7.3,4.8,.52),(-3.64,4.96,.38),(3.82,-1.84,.49),(7.44,5.1,.49),(3.85,6.97,.34),(4.87,2.3,.26),(-7.34,-1.17,.5),(-3.8,-6.84,.5),(7.39,-6.67,.46),(5.16,-4.52,.26),(-7.5,9.9,.44),(6.5,10.51,.41)]:
 edge=np.minimum(edge,np.sqrt((U-x)**2+(V-y)**2)-r)
edge=np.minimum(edge,np.sqrt((U+5.89)**2+np.maximum(abs(V+4.02)-1.74,0)**2)-.58)
bank=np.exp(-np.maximum(0,edge)*1.65)
muck=sat(bank*.88+.18+silt*.16+micro*.089+field*.082)
# wind-driven water enters at the centre bay and a pair of lateral openings
deposit=.25+.48*sat((V+1.4)/8.5)+.4*np.exp(-((U+.43*V-1.5)**2/2.55+(V-2.7)**2/12.6))+.37*np.exp(-((U-1.4)**2/4.1+(V+3.48)**2/1.4))
deposit+=.35*np.exp(-((U+5.2)**2/4.3+(V-2.47)**2/1.44))+.26*np.exp(-((U-6)**2/2+(V-2.1)**2/6))
wet=sat(.16*field+.073*silt+.026*micro+deposit-bank*.19)
breaks=Image.new('L',(N*2,N*2));d=ImageDraw.Draw(breaks)
for i in range(57):
 a=random.random()*6.28;x=random.uniform(130,3930);y=random.uniform(103,3840)
 for k in range(random.randint(1,4)):
  fracture(d,x,y,a+k*2.38,random.uniform(6,13),random.uniform(1,5.4),random.randint(17,58))
crack=np.array(breaks.resize((N,N),Image.Resampling.LANCZOS),np.float32)/255.
crack=sat(crack*1.52+gaussian_filter(crack,2)*.84+gaussian_filter(crack,5)*1.28)
muck=sat(muck+crack*.29)
save('court',np.stack([wet,muck,crack],2),96)
# Directionally washed calcium streaks, pore scale erosion and shear fractures.
N=1536;Y,X=np.mgrid[:N,:N].astype('float32')/N
rain=ns(240,10)*.6+ns(780,19)*.37+ns(48,5)*.71+ns(35,31)*.21
grain=fb(37,6,.79)
erode=fb(7,8,.68)
pit=sat((grain+.47*erode-1.33)*.83)
br=Image.new('L',(N,N));d=ImageDraw.Draw(br)
for i in range(17):
 x=random.uniform(0,N);y=random.uniform(0,N)
 for j in range(2):fracture(d,x,y,random.random()*3+j*3,6,random.uniform(1,3.4),random.randint(18,78))
line=np.float32(br)/255
mix=sat(np.minimum(np.minimum(X,1-X),np.minimum(Y,1-Y))*14)
scale=sat(.52+erode*.148+grain*.039)
save('age',np.stack([.5+rain*.233*mix, .5+(scale-.5)*mix,sat(pit*.73+line+gaussian_filter(line,1.1))*mix],2),94)
# Polished cream breccia. Warp multiple bands of calcite through fine limestone grain.
def warpNoise(n,m):
 return map_coordinates(rng.standard_normal((n,m),dtype='float32'),(Y*n,X*m),order=3,mode='grid-wrap')
def weave(n,k=6,f=.59):
 return sum(warpNoise(n<<i,n<<i)*f**i for i in range(k))
def band(n,weight):
 a=weave(n,6)
 w=np.sin(np.pi*2*(X*2-Y*3)+a*.83+warpNoise(9,9)*.68)
 return np.exp(-abs(w)*weight)
v=weave(6,7,.57);fine=weave(79,4,.87)
strand=band(4,9);spine=band(4,47)
vein=sat(strand*.39+spine*.42+np.exp(-abs(v)*22)*.44+np.exp(-abs(v)*4.6)*.24)
value=.735+v*.032+fine*.017-vein*.326
base=np.stack([value*1.01+strand*.034,value*.962,value*.88-spine*.025],2)
save('breccia',base,93)
bump=gaussian_filter(value,.68)+fine*.012;dy,dx=np.gradient(bump)
save('brecciaN',np.stack([.5-dx*1.41,.5+dy*1.41,.41+vein*.19+v*.041+fine*.036],2),93)
# Printed guest cards with hand-set type, ledger lines and a stamped folio.
N=1024
im=Image.new('RGB',(N,N),'#c5b493');pen=ImageDraw.Draw(im)
def font(size,s='Serif'):return ImageFont.truetype('/usr/share/fonts/truetype/liberation/Liberation'+s+'-Regular.ttf',size)
for i in range(4):
 x=i%2*512;y=i//2*512
 ink='#443e2c'
 pen.rectangle((x+19,y+17,x+493,y+495),outline='#836e4d',width=2)
 pen.text((x+256,y+44),'H O T E L    M A R I S O L',font=font(29),anchor='mm',fill=ink)
 pen.text((x+256,y+81),['REGISTRO DE HUÉSPEDES','CUENTA DE HABITACIÓN','REGISTRE DES VOYAGEURS','GUEST REGISTRATION'][i],font=font(17,'Sans'),anchor='mm',fill=ink)
 for j in range(11):
  yy=y+109+j*31;pen.line((x+33,yy,x+480,yy),fill='#706957',width=1)
  if j and i not in (0,3):
   for k in range(5):pen.line((x+56+85*k,yy,x+56+85*k,yy-31),fill='#797059')
  elif j<8 and i in (0,3):
   pen.text((x+39,yy+7),['Nombre','Nacionalidad','Domicilio','Pasaporte','Entrada','Salida','Habitación','Firma'][j] if not i else ['Name','Nationality','Residence','Passport No.','Arrival','Departure','Room','Signature'][j],font=font(14),fill=ink)
  if j>0 and random.random()>.37:
   a=x+random.randint(145,250);b=yy-11
   for k in range(random.randint(18,40)):
    q=a+random.randint(-1,6);r=yy+random.randint(-20,-5);pen.line((a,b,q,r),fill='#565059',width=1);a,b=q,r
 pen.text((x+42,y+444),'FOLIO   '+str(1921+i),font=font(18,'Mono'),fill='#854536')
 pen.ellipse((x+357,y+377,x+463,y+477),outline='#723d2d',width=3)
 pen.text((x+410,y+429),'M',font=font(48),fill='#723d2d',anchor='mm')
im=np.float32(im)/255;spots=fb(12,6);im*=sat(1.02-abs(spots)*.055-sat(spots-1.01)*.281)[:,:,None]
save('folio',im,95)
# Aged brass number tags
im=Image.new('RGB',(1536,1024),'#a28a51');pen=ImageDraw.Draw(im)
for j in range(8):
 for i in range(14):
  x=int((i+.5)*1536/14);y=(j+.5)*128
  pen.rectangle((x-51,y-51,x+51,y+51),outline='#4e3b1b',width=3)
  pen.text((x,y),str((j+1)*100+i+1),font=font(48),fill='#211709',anchor='mm')
save('tags',im,92)
