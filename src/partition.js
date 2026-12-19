// Keep a single set of vertex buffers per finish, but cull groups in space.
import * as T from 'three/webgpu';
export function batch(scene,g,m,name){
 function attach(geometry){
  const mesh=new T.Mesh(geometry,m);mesh.name=name;scene.add(mesh)
 }
 if(g.index.count<37000){attach(g);return}
 const cellSize=5.65,cells=new Map(),p=g.attributes.position.array,idx=g.index.array;
 for(let f=0;f<idx.length;f+=3){
  const i=3*idx[f],j=3*idx[f+1],k=3*idx[f+2];
  const x=(p[i]+p[j]+p[k])/3,z=(p[i+2]+p[j+2]+p[k+2])/3;
  const tag=Math.floor((x+8.48)/cellSize)+128*Math.floor((z+11.56)/cellSize);
  let cell=cells.get(tag);
  if(!cell){cell={index:[],box:new T.Box3()};cells.set(tag,cell)}
  for(let corner=0;corner<3;corner++){
   const v=idx[f+corner],q=v*3;cell.index.push(v);
   const {min,max}=cell.box;
   min.x=Math.min(min.x,p[q]);min.y=Math.min(min.y,p[q+1]);min.z=Math.min(min.z,p[q+2]);
   max.x=Math.max(max.x,p[q]);max.y=Math.max(max.y,p[q+1]);max.z=Math.max(max.z,p[q+2]);
  }
 }
 for(const {index,box} of cells.values()){
  const local=new T.BufferGeometry();
  for(const [key,attr] of Object.entries(g.attributes))local.setAttribute(key,attr);
  local.setIndex(new T.BufferAttribute(new idx.constructor(index),1));
  local.boundingBox=box.expandByScalar(.35);local.boundingSphere=box.getBoundingSphere(new T.Sphere());
  attach(local)
 }
}
