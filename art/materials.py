"""Pack scanned PBR data, storm sky and periodic surface noise into GPU textures."""
from pathlib import Path
import numpy as np, os
from PIL import Image
from scipy.ndimage import map_coordinates
D=Path(os.getenv('STUDIO','/tmp/mat'))
OUT=Path('dist/assets')
def save(a,fn,q=89):
 if type(a)!=Image.Image:a=Image.fromarray(np.clip(a,0,255).astype('uint8'))
 a.save(OUT/(fn+'.jpg'),quality=q,subsampling=0,optimize=True)
surfaces={'stone':'marble_01','floor':'floor_tiles_06','wall':'worn_mossy_plasterwall','spall':'damaged_plaster','turq':'blue_plaster_weathered','teak':'black_walnut_veneer_03','bark':'palm_bark','dirt':'worn_tile_floor','oxide':'rust_coarse_01','moss':'concrete_moss','chips':'grey_plaster_03','patina':'grey_cartago_01','leaf':'dry_decay_leaves'}
def pic(f,w):
 im=Image.open(D/f).convert('RGB');im.thumbnail((w,w),Image.Resampling.LANCZOS);return im
for id,k in surfaces.items():
 w=2048 if id in ['wall','floor','stone','spall'] else 1024 if id in ['turq','dirt','bark','teak'] else 512
 save(pic(k+'_Diffuse.jpg',w),id,91 if w>1024 else 86)
 if id in ['leaf','moss','patina','oxide']:continue
 w=min(w,1536)
 n=pic(k+'_nor_gl.jpg',w)
 r=pic(k+'_Rough.jpg',w).convert('L')
 save(Image.merge('RGB',(*n.split()[:2],r)),id+'N',90)
for id,k in [('fern','fern_02'),('hosta','calathea_orbifolia_01'),('couch','sofa_03'),('case','vintage_suitcase_01'),('aroid','anthurium_botany_01')]:
 for m,n in [('diff',''),('nor_gl','N')]:
  im=pic('textures/'+k+'_'+m+'_1k.jpg',1024)
  if n:
   rough='rough' if id=='couch' else 'arm'
   r=pic('textures/'+k+'_'+rough+'_1k.jpg',1024).split()[1]
   im=Image.merge('RGB',(*im.split()[:2],r))
  save(im,id+n,90)
np.random.seed(511)
N=1024
yx=np.indices((N,N),dtype='float32')/N
def field(start,octaves,decay=.66):
 s=0
 for i in range(octaves):
  n=start<<i;s=s+decay**i*map_coordinates(np.random.randn(n,n),yx*n,order=3,mode='grid-wrap')
 return s/s.std()
save(np.stack([field(6,7),field(11,6),field(29,5)],axis=2)*46+128,'noise',94)
a=field(9,7,.72);dx,dy=np.gradient(a)
save(np.stack([dx*345+128,dy*345+128,a*45+128],axis=2),'waves',95)
