import bpy,numpy as np,os
from pathlib import Path
im=bpy.data.images.load(os.path.join(os.getenv('STUDIO','/tmp/mat'),'sky.hdr'))
w,h=im.size
a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a);a=a.reshape(h,w,4)
print('sky',np.percentile(a[h//2:,:,:3],[1,10,50,95,99,100]))
# Store linear cloud radiance with a soft shoulder and an oceanic tint.
x=a[:,:,:3]/np.median(a[h//2:,:,:3]);a[:,:,:3]=x/(x+1.8)
im.pixels.foreach_set(a.flatten());im.file_format='JPEG';im.filepath_raw=os.path.abspath('dist/assets/sky.jpg');im.save()
