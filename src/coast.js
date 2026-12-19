import * as T from 'three/webgpu';
import {positionWorld as P,positionLocal as L,cameraPosition,attribute,uv,vec2,vec3,float,texture,normalize,abs,smoothstep,sin,cos,atan,mix,dot,pow,fract,reflect,saturate,asin} from 'three/tsl';
function spherical(d){return vec2(atan(d.z,d.x).mul(.15915494).add(.726),asin(d.y.clamp(-1,1)).mul(.3183099).add(.5))}
export function coast(scene,t,time){
 const m=new T.MeshBasicNodeMaterial({side:T.BackSide,fog:false,depthWrite:false});
 const V=normalize(P.sub(cameraPosition));
 // Sun breaks behind cloud banks. The silver seam at the horizon has a
 // distinct color from the zenith and from the shadow on the headlands.
 const cloudTex=spherical(V).add(vec2(time.mul(.000284),0));
 const sky=texture(t.sky,cloudTex).rgb;
 const cloud=texture(t.noise,cloudTex.mul(vec2(6,4)).sub(vec2(time.mul(.00184),0)));
 const silver=pow(saturate(dot(V,normalize(vec3(-.39,.123,-.86)))),13.4);
 const zenith=sky.mul(vec3(.966,1.11,1.19)).pow(2.32).mul(3.295);
 const under=smoothstep(.0,.29,V.y).oneMinus();
 const horizon=vec3(.36,.437,.462).mul(under);
 const skyColor=zenith.mul(cloud.r.mul(.23).add(.876)).add(horizon).add(vec3(.87,.823,.71).mul(silver));
 m.colorNode=skyColor;
 const dome=new T.Mesh(new T.SphereGeometry(440,48,28),m);dome.renderOrder=-10;scene.add(dome);
 // Concentrate surface tessellation under the terrace. Deep-water dispersion
 // sets the speed of each swell, with short cross chop riding across its crests.
 const geo=new T.PlaneGeometry(2,2,238,238).rotateX(-Math.PI/2);
 const aPos=geo.attributes.position;
 const stretch=x=>x*(21+193*x*x);
 for(let i=0;i<aPos.count;i++)aPos.setXYZ(i,stretch(aPos.getX(i)),0,stretch(aPos.getZ(i))-12);
 const wm=new T.MeshBasicNodeMaterial({side:T.DoubleSide,fog:false});
 const sea=new T.Mesh(geo,wm);scene.add(sea);sea.position.y=-3.42;
 let y=float(0),shift=vec2(0);
 for(const [x,z,h,phase] of [[.118,.43,.39,.11],[-.29,.74,.224,1.1],[.42,.81,.157,1.52],[.93,1.63,.112,2.83],[-1.51,2.21,.055,4.83],[2.76,3.94,.026,5.47]]){
  const k=Math.hypot(x,z),phi=L.x.mul(x).add(L.z.mul(z)).sub(time.mul(Math.sqrt(9.81*k))).add(phase);
  y=y.add(sin(phi).mul(h));shift=shift.add(vec2(x/k,z/k).mul(cos(phi)).mul(h*.64));
 }
 wm.positionNode=L.add(vec3(shift.x,y,shift.y));
 const uv0=P.xz.mul(vec2(.092,.142));
 const a=texture(t.waves,uv0.add(vec2(time.mul(.021),time.mul(-.053))));
 const b=texture(t.waves,P.zx.mul(vec2(.069,.037)).add(vec2(time.mul(-.036),time.mul(.019))));
 const c=texture(t.waves,P.xz.mul(.0139).sub(vec2(0,time.mul(.015))));
 const ribbons=texture(t.noise,P.xz.mul(vec2(.119,.271)).sub(vec2(time.mul(.028),time.mul(.089))));
 const slope=a.rg.add(b.gr).add(c.rg).sub(1.5).mul(vec2(.448,.601));
 const baseN=normalize(P.dFdx().cross(P.dFdy()));
 const n=normalize(baseN.mul(baseN.y.sign()).add(vec3(slope.x,0,slope.y)));
 const reflected=reflect(V,n);
 const glow=texture(t.sky,spherical(reflected)).rgb;
 const sparkle=pow(saturate(dot(reflected,normalize(vec3(-.39,.138,-.86)))),76);
 const lee=smoothstep(6.8,10.3,abs(P.x)).mul(smoothstep(15,21,abs(P.z)).oneMinus());
 const crest=P.y.add(3.39).mul(.23);
 const foam=smoothstep(.742,.927,a.b.mul(.32).add(b.b.mul(.32)).add(c.b.mul(.21)).add(ribbons.r.mul(.19)).add(crest).add(lee.mul(.17)));
 const glancing=abs(dot(n,V)).oneMinus().pow(4.1);
 const body=vec3(.013,.061,.068).mul(c.b.mul(1.44).add(.24)).add(vec3(.015,.052,.047).mul(crest.add(.22)));
 const ocean=mix(body,glow.mul(vec3(.61,.82,.88)).add(sparkle.mul(.76)),glancing.mul(.68).add(.13));
 const range=P.sub(cameraPosition).length();
 const spray=smoothstep(27,175,range).mul(.97);
 const veil=texture(t.noise,vec2(V.x.mul(2.47).add(time.mul(.013)),V.y.mul(.48).add(.38))).r;
 const glint=vec3(.33,.399,.42).add(silver.mul(.27)).mul(veil.mul(.22).add(.88));
 const haze=smoothstep(128,219,range).mul(.51);
 wm.colorNode=mix(mix(ocean.add(foam.mul(.532)),glint,spray),skyColor,haze);
 // Layered wet basalt headlands recede into the rain.
 let seed=1889;function rnd(){seed=seed*16807%2147483647;return seed/2147483647}
 for(const side of [-1,1]){
  for(let i=0;i<4;i++){
   const g=new T.PlaneGeometry(148,33,880,9);
   const verts=g.attributes.position;
   for(let j=0;j<verts.count;j++){
    const x=verts.getX(j),h=verts.getY(j)/33+.5;
    const peak=Math.sin(x*.081+i)*3.4+Math.sin(x*.21+7*i)*1.28+Math.cos(x*1.19)*.32+Math.cos(x*.46+i)*.56+Math.sin(x*3.17+i)*.128+Math.sin(x*7.02)*.074+.37*rnd();
    const taper=Math.pow(Math.max(0,1-(x/74)**2),1.5);
    verts.setXYZ(j,x,-6.4+h*(4+(14+i*2.9+peak)*taper),Math.sin(x*.12)*5+Math.cos(x*.55+i)*1.37+Math.sin(x*1.33+4*h)*.34+h*.36*rnd());
   }
   g.computeVertexNormals();
   const hill=new T.MeshBasicNodeMaterial({side:T.DoubleSide,fog:false});
   const mist=texture(t.noise,P.xy.mul(.025).add(time.mul(.0018))).r;
   const canopy=texture(t.moss,P.xy.add(P.zy.mul(.533)).mul(.118)).rgb;
   const curtain=texture(t.noise,vec2(P.x.add(P.z.mul(side*-.61)).mul(.033).add(time.mul(.003)),P.y.mul(.018))).g;
   const mask=smoothstep(-2,15,P.y).oneMinus().mul(.195).add(mist.mul(.19)).add(.182+i*.138).add(curtain.mul(.163));
   hill.colorNode=mix(vec3(.012,.041,.036).add(canopy.mul(.37)),vec3(.392,.478,.501),mask.mul(.84).add(.012));
   const island=new T.Mesh(g,hill);island.position.set(side*(68+i*16),0,-44-i*25);island.rotation.y=side*(-.86+i*.055);scene.add(island);
  }
 }
}
export function rain(scene,time){
 const geometry=new T.BufferGeometry(),points=[],field=[],tex=[],idx=[];
 for(let i=0;i<21000;i++){
  const x=(Math.random()-.5)*42,z=Math.random()*36-27;
  if(z> -6.15&&Math.abs(x)<9.06)continue;
  const y=Math.random()*12,k=points.length/3,len=.059+Math.random()*.211,r=.0047+Math.random()*.0098,spd=8.13+Math.random()*4.05;
  for(let j=0;j<4;j++){points.push(x,y,z);field.push(len,r,spd);tex.push(j%2,j>>1)}
  idx.push(k,k+1,k+2,k+2,k+1,k+3)
 }
 geometry.setAttribute('position',new T.Float32BufferAttribute(points,3));geometry.setAttribute('sizeSpeed',new T.Float32BufferAttribute(field,3));geometry.setAttribute('uv',new T.Float32BufferAttribute(tex,2));geometry.setIndex(idx);
 const m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,fog:false,blending:T.NormalBlending});
 const attr=attribute('sizeSpeed','vec3'),h=fract(L.y.sub(time.mul(attr.z)).div(12)).mul(12).sub(3);
 const y=h.add(attr.x.mul(uv().y));const w=uv().x.sub(.5).mul(attr.y);
 // Keep the exposure streak facing the eye at all horizontal viewing angles.
 const side=normalize(vec2(cameraPosition.z.sub(L.z),L.x.sub(cameraPosition.x)).add(.00001));
 const gust=sin(time.mul(1.26).add(L.z.mul(.32))).mul(.17);
 m.positionNode=vec3(L.x.add(w.mul(side.x)).sub(y.mul(.197)).add(gust),y,L.z.add(w.mul(side.y)).sub(y.mul(.065)));
 // A droplet transmits some background and scatters the overcast sky.
 m.colorNode=vec3(.49,.58,.66).mul(attr.z.sub(8.13).mul(.18).add(.53));
 m.opacityNode=sin(uv().y.mul(3.14159)).mul(smoothstep(2,32,P.sub(cameraPosition).length()).oneMinus()).mul(smoothstep(.38,1.85,P.sub(cameraPosition).length())).mul(.354);
 m.forceSinglePass=true;
 const streaks=new T.Mesh(geometry,m);streaks.frustumCulled=false;streaks.renderOrder=5;scene.add(streaks)
}

// Small ejected droplets with ballistic arcs. Their density is highest at
// the drip line. Bundled drops share a single start time for each impact.
export function impacts(scene,time){
 const spots=[],motion=[],phase=[],corners=[],idx=[];
 let seed=7121;
 const r=()=>((seed=seed*16807%2147483647)/2147483647);
 for(let j=0;j<1290;j++){
  const x=r()*17.42-8.71,z=-6.16-r()*(j%4===0?.38:5.64),start=r(),period=.52+r()*.78;
  for(let q=0;q<4;q++){
   const k=spots.length/3,theta=q*1.571+r()*1.14,v=.068+r()*.29,up=.22+r()*.8;
   for(let i=0;i<4;i++){
    spots.push(x,.006,z);motion.push(Math.cos(theta)*v,up,Math.sin(theta)*v);phase.push(start,period);corners.push(i%2,i>>1);
   }
   idx.push(k,k+1,k+2,k+2,k+1,k+3)
  }
 }
 const g=new T.BufferGeometry(),m=new T.MeshBasicNodeMaterial({transparent:true,blending:T.AdditiveBlending,depthWrite:false,side:T.DoubleSide});
 for(const [key,data,dim]of [['position',spots,3],['launch',motion,3],['cycle',phase,2],['uv',corners,2]])g.setAttribute(key,new T.Float32BufferAttribute(data,dim));
 g.setIndex(idx);
 const launch=attribute('launch','vec3'),cycle=attribute('cycle','vec2');
 const age=fract(time.div(cycle.y).add(cycle.x)).mul(cycle.y);
 const lift=age.mul(launch.y.sub(age.mul(4.905)));
 const width=uv().x.sub(.5).mul(.013);
 m.positionNode=L.add(vec3(age.mul(launch.x).add(width),lift.add(uv().y.mul(.016)),age.mul(launch.z).sub(width)));
 m.colorNode=vec3(.78,.892,.955);
 m.opacityNode=smoothstep(0,.011,lift).mul(sin(uv().y.mul(3.14159))).mul(.47);
 m.forceSinglePass=true;
 const obj=new T.Mesh(g,m);obj.frustumCulled=false;obj.renderOrder=4;scene.add(obj);
}
