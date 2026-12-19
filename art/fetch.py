"""Fetch CC0 texture, sky and prop sources from Poly Haven. Run from the project root."""
import os,json,subprocess,concurrent.futures
from pathlib import Path
D=Path(os.getenv("STUDIO","/tmp/mat"));D.mkdir(exist_ok=True)
def get(url,p):
 p=D/p;p.parent.mkdir(exist_ok=True,parents=True)
 if not p.exists() or p.stat().st_size<600:
  subprocess.run(['curl','--retry','2','-fsSL','--max-time','45',url,'-o',str(p)],check=True)
 return p
def asset(n):
 try:
  k,z=n.split(':');j=json.loads(get('https://api.polyhaven.com/files/'+k,k+'.json').read_bytes())
  if z=='model':
   gl=j['gltf']['1k']['gltf']
   print(k,gl['size'],sum(m['size'] for m in gl['include'].values()))
   get(gl['url'],k+'.gltf')
   for p,m in gl['include'].items():get(m['url'],p)
  elif z=='sky':
   get(j['hdri']['4k']['hdr']['url'],'sky.hdr')
  else:
   for m in ('Diffuse','nor_gl','Rough'):
    if m in j:get(j[m][z+'k']['jpg']['url'],k+'_'+m+'.jpg')
 except Exception as e: print(n,e)
src='anthurium_botany_01:model calathea_orbifolia_01:model fern_02:model sofa_03:model vintage_suitcase:model kloofendal_overcast_puresky:sky worn_mossy_plasterwall:2 damaged_plaster:2 marble_01:2 floor_tiles_06:2 black_walnut_veneer_03:1 palm_bark:1 worn_tile_floor:2 concrete_moss:1 grey_plaster_03:1 dry_decay_leaves:1 blue_plaster_weathered:2 rust_coarse_01:1 grey_cartago_01:1'.split()
with concurrent.futures.ThreadPoolExecutor(12) as ex:list(ex.map(asset,src))
