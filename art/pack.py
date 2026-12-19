from pathlib import Path
import os,json,struct,gzip
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
D=Path(os.getenv('STUDIO','/tmp/mat'));out=Path(os.getenv('OUTPUT','dist/assets'))
B=json.loads((D/'batches.json').read_text());L=np.fromfile(D/'lighting.raw',np.float32).reshape(-1,3)
def quant(x,f=32767):return np.clip(np.round(x*f),-32767,32767).astype('<i2')
with open(D/'scene.raw','rb')as f,gzip.open(out/'marisol.bin.gz','wb',compresslevel=5) as dest:
 for m,(v0,n,i0,k) in B.items():
  nv,nt,opaque=struct.unpack('III',f.read(12));assert nv==n
  v=np.frombuffer(f.read(n*36),dtype='<f4').reshape(n,9);idx=np.frombuffer(f.read(k*4),dtype='<u4')
  a=quant(v[:,[0,2,1]]*[1,1,-1],1800);normal=quant(v[:,[3,5,4]]*[1,1,-1],127).astype(np.int8)
  uv=quant(v[:,6:8],1200)
  li=np.clip(np.sqrt(L[v0:v0+n])*v[:,8:9]**.5*111,0,255).astype('uint8')
  for block in [a.T,normal.T,uv.T,li.T]:dest.write(np.ascontiguousarray(block).tobytes())
  # signed zig-zag coding of local triangle strip deltas
  d=np.diff(idx.astype(np.int32),prepend=0)
  dest.write((np.where(d<0,-2*d-1,2*d)%65536).astype('<u2').tobytes())
  assert abs(d).max()<32767,(m,abs(d).max())
  print(m,n,np.mean(L[v0:v0+n],axis=0))
(out/'scene.json').write_text(json.dumps({'batches':B,'lights':json.loads((D/'lights.json').read_text())}))
a=np.fromfile(D/'paving.raw',np.float32).reshape(1080,972,3)
b=gaussian_filter(a,(.88,.88,0))
Image.fromarray(np.uint8(np.clip(np.sqrt(b)*111,0,255))).save(out/'light.jpg',quality=97,subsampling=0)
