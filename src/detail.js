import * as T from 'three/webgpu';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {positionWorld as P, texture, vec2, vec3, mix, smoothstep, normalMap, uv} from 'three/tsl';

// Wet, eroded rock outcrops under the bluff and behind the lateral windows.
export function rocks(scene,t){
 let seed=691;
 function random(){return (seed=seed*16807%2147483647)/2147483647}
 const group=[];
 const island=(x,y,z,r,h,d)=>{
  const g=new T.IcosahedronGeometry(1,7),a=g.getAttribute('position');
  for(let j=0;j<a.count;j++){
   const u=a.getX(j),v=a.getY(j),w=a.getZ(j);
   const irregular=1+Math.sin(u*5+w*3+z)*.09+Math.sin(v*16+x)*.034+Math.cos(w*15+u*11)*.064+Math.sin(u*32-v*12)*.038;
   a.setXYZ(j,x+r*u*irregular,y+h*v*irregular,z+d*w*irregular);
  }
  g.computeVertexNormals();group.push(g)
 };
 for(const s of [-1,1]){
  for(let j=0;j<24;j++)island(s*(11+random()*3.5),-3.5,random()*24-16,2.4+random()*2,2.5+random()*1.48,2.1+random()*2);
  for(let j=0;j<18;j++)island(s*(5+random()*6),-3.79,-13-random()*4,1.6+random()*2.3,1.62+random()*1.92,1.5+random()*2.4);
  for(let j=0;j<8;j++)island(s*(18+random()*6),-3.1,random()*14-4,4+random()*4,3.6+random()*2.32,4+random()*3);
 }
 const mat=new T.MeshStandardNodeMaterial({roughness:.58});
 const st=P.xz.mul(.24).add(P.yy.mul(vec2(.12,.186)));
 const map=texture(t.wall,st),cover=texture(t.moss,st.mul(.56));
 mat.colorNode=mix(map.rgb.mul(vec3(.24,.31,.34)),cover.rgb.mul(.92),smoothstep(-2.3,.7,P.y).mul(.72));
 mat.normalNode=normalMap(vec3(texture(t.wallN,st).rg,1),vec2(1));
 mat.emissiveNode=mat.colorNode.mul(.32);
 scene.add(new T.Mesh(mergeGeometries(group),mat))
}
// Scatter light around each lit glass sleeve in the damp air.
export function diffusion(scene,lights){
 const c=document.createElement('canvas');c.width=c.height=200;
 const ctx=c.getContext('2d'),gradient=ctx.createRadialGradient(100,100,0,100,100,100);
 for(const [r,a] of [[0,.92],[.11,.52],[.25,.21],[.51,.072],[.78,.018],[1,0]])gradient.addColorStop(r,'rgba(255,255,255,'+a+')');
 ctx.fillStyle=gradient;ctx.fillRect(0,0,200,200);const map=new T.CanvasTexture(c);
 for(const [x,y,z,p] of lights){
  const mat=new T.SpriteMaterial({color:0xffaf5e,map,transparent:true,opacity:p>1?.097:.135,depthWrite:false,blending:T.AdditiveBlending,toneMapped:false});
  const sprite=new T.Sprite(mat);
  sprite.position.set(x,z+(p>1?.49:0),-y);sprite.scale.setScalar(p>1?4.6:1.51);sprite.renderOrder=7;scene.add(sprite);
 }
}
export function glassEdges(scene,geo){
 const edge=new T.LineBasicMaterial({color:0xbdd7cb,transparent:true,opacity:.085,depthWrite:false});
 for(const n of ['glass','shard']){
  const g=new T.EdgesGeometry(geo[n],12);
  scene.add(new T.LineSegments(g,edge));
 }
}
