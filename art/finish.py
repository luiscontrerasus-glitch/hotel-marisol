"""Pack the editable Blender master and set up its inspection camera. Run on Marisol.blend."""
import bpy,os,math
from pathlib import Path
D=Path(os.getenv('STUDIO','/tmp/mat'))
scene=bpy.context.scene
for o in list(scene.objects):
 if o.type!='MESH':continue
 if o.name=='Promenade':
  u=o.data.uv_layers.new()
  for i,lo in enumerate(o.data.loops):
   v=o.data.vertices[lo.vertex_index].co;u.data[i].uv=((v.x+v.y)*.246,(v.x-v.y)*.246)
  ma=bpy.data.materials.new('Inlaid marble');ma.use_nodes=True;o.data.materials.append(ma)
  tex=ma.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(os.path.abspath('dist/assets/floor.jpg'))
  ma.node_tree.links.new(tex.outputs[0],ma.node_tree.nodes.get('Principled BSDF').inputs[0])
 ma=o.data.materials[0];bs=ma.node_tree.nodes.get('Principled BSDF')
 ma.diffuse_color=(.23,.19,.14,1)
 if o.name in ['gold','brass','bronze']:bs.inputs['Metallic'].default_value=.72
 if o.name in ['glass','shard']:
  bs.inputs['Transmission Weight'].default_value=.92;bs.inputs['Roughness'].default_value=.08
 if o.name in ['opal','silk']:
  bs.inputs['Emission Color'].default_value=(1,.46,.17,1);bs.inputs['Emission Strength'].default_value=3
 if o.name in ['blade','ivy','fallen']:
  tex=ma.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(os.path.abspath('dist/assets/hosta.jpg' if o.name!='fallen' else 'dist/assets/leaf.jpg'),check_existing=True)
  ma.node_tree.links.new(tex.outputs[0],bs.inputs[0])
 if o.name in ['blade','ivy']:
  for a in o.data.uv_layers.active.data:
   a.uv.x=.01+a.uv.x*.48;a.uv.y=.506+a.uv.y*.48
 if o.name in ['stone','wall','turq','spall','teak','basalt','bark']:
  r={'stone':1.69,'wall':4.66,'turq':3.85,'spall':4.2,'teak':1.21,'basalt':1.55,'bark':1.19}[o.name]
  for a in o.data.uv_layers.active.data:a.uv/=r
 if o.name=='basalt':
  ma.node_tree.links.remove(bs.inputs[0].links[0]);bs.inputs[0].default_value=(.04,.064,.061,1)
import json
for x,y,z,p in json.loads((D/'lights.json').read_text()):
 bpy.ops.object.light_add(type='POINT',location=(x,y,z-.29 if p>1 else z));light=bpy.context.object.data;light.energy=p*75;light.shadow_soft_size=.42 if p>1 else .12;light.color=(1,.49,.19)
bpy.ops.object.camera_add(location=(-.14,-5.76,1.57),rotation=(math.pi/2+.033,0,-.028))
scene.camera=bpy.context.object;scene.camera.data.lens=16
scene.world=bpy.data.worlds.new('Storm');scene.world.use_nodes=True
tree=scene.world.node_tree;env=tree.nodes.new('ShaderNodeTexEnvironment');env.image=bpy.data.images.load(os.path.abspath('dist/assets/sky.jpg'))
tree.links.new(env.outputs[0],tree.nodes.get('Background').inputs[0]);tree.nodes.get('Background').inputs[1].default_value=1.8
scene.render.engine='CYCLES';scene.cycles.samples=32
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.overlay.show_overlays=False
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(D/'Hotel-Marisol.blend'),compress=True)
