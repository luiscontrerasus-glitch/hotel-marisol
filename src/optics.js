// Expose a linear HDR buffer once. Filter the mip chain before tone mapping
// to get optical diffusion without opaque halos around light fixtures.
import * as T from 'three/webgpu';
import {uv,vec2,vec3,texture,mix,pow,dot,screenCoordinate,fract,sin,uniform,smoothstep,float} from 'three/tsl';
export function cameraPass(renderer,scene,camera,time,msaa){
 const film=new T.RenderTarget(2,2,{type:T.HalfFloatType,samples:msaa?4:0,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter});
 const mat=new T.MeshBasicNodeMaterial({depthWrite:false,depthTest:false,fog:false});
 const adapt=uniform(1.33),point=uv().sub(.5),r2=dot(point,point);
 const coords=point.mul(r2.mul(.102).add(.952)).add(.5);
 const at=(level,st=coords)=>texture(film.texture,st).level(level).rgb;
 const halo=at(3.1).min(3).mul(.022).add(at(4.7).min(2).mul(.027)).add(at(6.2).min(.85).mul(.018));
 const offset=point.mul(r2).mul(.00149);
 const center=at(0);
 const raw=vec3(at(0,coords.add(offset)).r,center.g,at(0,coords.sub(offset)).b);
 const deep=at(1.14);
 const fine=raw.sub(deep);
 const edge=smoothstep(.18,.78,dot(fine.abs(),vec3(.2126,.7152,.0722)));
 const clear=msaa?raw:mix(raw,deep,edge.mul(.137));
 const crisp=clear.add(fine.clamp(-.15,.15).mul(.213)).max(0);
 const exposed=crisp.mul(.95).add(halo.mul(vec3(1.06,1,.94))).mul(adapt);
 const density=dot(exposed,vec3(.2126,.7152,.0722));
 const grade=mix(vec3(density),exposed,.86).mul(vec3(1.018,1,.978));
 const grain=fract(sin(dot(screenCoordinate.add(time.mul(14).floor()),vec2(.0361,.9131))).mul(1761.753)).sub(.5);
 const lift=vec3(.0022,.0036,.0049).mul(smoothstep(0,.105,density).oneMinus());
 mat.colorNode=grade.mul(float(1.055).sub(r2.mul(.41))).add(lift).add(grain.mul(density.mul(.021).add(.00199))).max(0);
 const quad=new T.QuadMesh(mat),size=new T.Vector2(),direction=new T.Vector3();
 let then=0;
 return function expose(){
  renderer.getDrawingBufferSize(size);
  if(film.width!==size.x||film.height!==size.y)film.setSize(size.x,size.y);
  camera.getWorldDirection(direction);
  const open=T.MathUtils.smoothstep(-camera.position.z,2.7,8.7);
  const sea=T.MathUtils.smoothstep(-direction.z,-.75,.55);
  const interior=1.29+.30*(1-sea);
  const target=interior*(1-open)+(.785+(.14*(1-sea)))*open;
  const now=performance.now();const dt=(now-then)*.001;then=now;
  adapt.value+= (target-adapt.value)*(1-Math.exp(-3.2*dt));
  renderer.setRenderTarget(film);renderer.render(scene,camera);
  renderer.setRenderTarget(null);quad.render(renderer)
 };
}
