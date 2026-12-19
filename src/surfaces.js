import {batch} from './partition.js';
import * as T from 'three/webgpu';
import {attribute,output,vec4,uv,vec2,vec3,float,texture,positionWorld as P,positionLocal as L,normalWorldGeometry as N,normalMap,cameraPosition,mix,abs,dot,normalize,reflect,max,min,saturate,fract,smoothstep,sin,cos,pow,atan,length,screenUV,reflector} from 'three/tsl';
// Scan, real-world repeat (metres), linear tint, perceptual roughness, metalness.
const recipes={
 stone:['breccia',1.69,[.94,.98,.99],.37],
 basalt:['breccia',1.55,[.083,.132,.136],.26],
 wall:['wall',5.24,[.98,1.02,.989],.87],
 turq:['turq',3.85,[.62,.65,.57],.76],
 spall:['spall',4.2,[.99,1.03,1.02],.88],
 teak:['teak',1.21,[.79,.63,.46],.4],
 bronze:['patina',1.3,[.36,.37,.25],.42,.67],
 gold:['oxide',.83,[2.21,3.18,1.92],.27,.76],
 brass:['oxide',1.4,[2.96,4.18,2.39],.27,.63],
 celadon:['turq',1.12,[.21,.32,.23],.21],
 bark:['bark',1.19,[1,.99,1],.83],
 stem:['bark',.65,[.71,1.07,.31],.68],
 soil:['leaf',1.44,[.43,.41,.31],.9],
 chips:['chips',.5,[1.11,1.33,1.54],.8],
 paper:['chips',.38,[2.1,2.43,2.22],.82],
 ink:['chips',.24,[.23,.25,.21],.69],
 couch:['couch',1,[1.39,1.51,1.46],.69],
 case:['case',1,[1.08,1.18,1.22],.56],
 hosta:['hosta',1,[.79,1.02,.69],.39],
 fern:['fern',1,[.79,1.22,.81],.47],
 aroid:['aroid',1,[.96,1.34,.89],.46],
 blade:['hosta',1,[.46,.66,.41],.41],
 ivy:['hosta',1,[.81,.97,.62],.44],
 fallen:['leaf',1,[1.4,1.18,.74],.38],
 pearl:['breccia',.4,[.82,.82,.68],.17],
 dry:['leaf',1,[1.34,1.47,.99],.49],
 linen:['chips',.62,[1.73,1.97,2.24],.79],
 silk:['chips',.75,[1.5,1.66,1.88],.52],
 folio:['folio',1,[1.19,1.12,1.14],.71],
 tags:['tags',1,[1.38,1.36,1.21],.41,.57],
 china:['breccia',.48,[1.25,1.28,1.34],.17],
 opal:['stone',.6,[1,1,1],.19]
};
const leaves=['fern','hosta','aroid','blade','ivy','dry'];
export function interior(scene,{textures:t,geo},clock){
 const view=normalize(cameraPosition.sub(P)),irr=attribute('irr','vec3').pow(2);
 for(const [name,g] of Object.entries(geo)){
  let m;
  if(name==='glass'||name==='shard'){
   m=new T.MeshStandardNodeMaterial({side:T.DoubleSide,transparent:true,depthWrite:false,roughness:.143,metalness:.19});
   const f=abs(dot(N,view)).oneMinus().pow(3),rain=texture(t.waves,P.xy.add(P.zy).mul(vec2(2.1,.29)).add(vec2(0,clock.mul(.12))));
   m.colorNode=vec3(.24,.41,.36);m.normalNode=normalMap(vec3(rain.rg,1),vec2(.27));
   m.opacityNode=name==='glass'?float(.081).add(f.mul(.47)).add(rain.b.mul(.084)):float(.25).add(rain.r.mul(.23));
   const drip=texture(t.age,P.xy.add(P.zy).mul(vec2(.267,.647))).r;
   m.emissiveNode=irr.mul(vec3(.067,.083,.092)).add(f.mul(.122)).add(smoothstep(.57,.78,drip).mul(.088));
  }else{
   const [map,period,tint,rough,metal=0]=recipes[name];
   m=new T.MeshStandardNodeMaterial({side:T.DoubleSide,metalness:metal,roughness:rough});
   let st=uv().div(period);
   if(name==='blade'||name==='ivy')st=uv().mul(vec2(.48,.48)).add(vec2(.01,.506));
   const scan=texture(t[map],st);
   let albedo=scan.rgb.mul(vec3(...tint));
   const weather=['stone','basalt','wall','turq','spall','teak','celadon','bronze','gold','couch','brass','bark'].includes(name);
   const co=P.xz.add(P.yy.mul(vec2(.148,.89))).add(P.zz.mul(vec2(.62,-.72)));
   let pits=float(0),saturation=float(0);
   if(weather){
    const speck=texture(t.noise,co.mul(.551)),broad=texture(t.noise,co.mul(.113));
    const weatherUv=vec2(P.x.add(P.z.mul(.827)).mul(.298),P.y.mul(.31).add(P.z.mul(.042)));
    const age=texture(t.age,weatherUv);
    const foot=saturate(float(1.02).sub(P.y.mul(1.66)).add(speck.b.sub(.55).mul(1.38)));
    const drip=smoothstep(.51,.84,age.r.mul(.5).add(broad.r.mul(.31)).add(speck.r.mul(.19))).mul(.72);
    const humidity=smoothstep(.48,.78,age.g.mul(.39).add(broad.b.mul(.38)).add(speck.b.mul(.23)).add(foot.mul(.214)).add(drip.mul(.2)));
    const lichen=texture(t.moss,co.mul(1.22)).rgb;
    const dirt=mix(vec3(.34,.326,.26),lichen.mul(vec3(1.57,1.58,1.32)),speck.g);
    pits=age.b.mul(.85).add(speck.g.sub(.5).mul(.24)).clamp();
    saturation=humidity.mul(.61).add(foot.mul(.18)).add(drip.mul(.17));
    const stained=albedo.mul(mix(vec3(1),dirt,humidity.mul(.74))).mul(drip.mul(-.49).add(1));
    albedo=stained.mul(foot.mul(-.138).add(1)).mul(pits.mul(-.64).add(1));
    if(name==='wall'||name==='turq'||name==='spall'){
     const paint=smoothstep(.36,.67,age.g.mul(.74).add(speck.g.mul(.33)).sub(drip.mul(.18)));
     const mineral=texture(t.chips,weatherUv.mul(1.6)).rgb;
     albedo=mix(albedo,mineral.mul(name==='turq'?vec3(.47,.85,.85):vec3(1.13,1.21,1.26)).mul(foot.mul(-.48).add(1)),paint.mul(.51));
    }
    if(name==='stone'||name==='basalt'){
     const edge=smoothstep(.51,.74,age.b.mul(.61).add(speck.b.mul(.39)));
     albedo=mix(albedo,vec3(.153,.136,.108),edge.mul(.88));
     albedo=albedo.mul(mix(vec3(.94,.94,.94),vec3(1.11,1.096,1.075),age.g));
    }
    if(name==='couch'){
     const wear=smoothstep(.53,.76,broad.g.mul(.5).add(speck.r.mul(.36)).add(foot.mul(.17)));
     albedo=mix(albedo,vec3(.096,.087,.056),wear.mul(.65));
    }
    if(name==='gold'||name==='brass')albedo=mix(albedo,vec3(.05,.122,.105),smoothstep(.50,.75,broad.g.mul(.37).add(speck.r.mul(.53)).add(age.b.mul(.27))).mul(.89));
   }
   if(t[map+'N']){
    const detail=texture(t[map+'N'],st);
    const nudge=vec2(pits.dFdx(),pits.dFdy()).clamp(-.21,.21);
    m.normalNode=normalMap(vec3(detail.rg.add(nudge.mul(.29)),1),vec2(name==='stone'?1.06:.91));
    m.roughnessNode=detail.b.mul(.42).add(rough*.58).add(pits.mul(.39)).sub(saturation.mul(.31)).clamp(.14,.92);
    albedo=albedo.mul(detail.r.sub(.5).mul(.44).add(detail.g.sub(.5).mul(.19)).add(1));
   }
   if(leaves.includes(name)){
    let bend=sin(clock.mul(2.38).add(L.x.mul(1.35)).add(L.z.mul(.75))).mul(.5).add(sin(clock.mul(1.42).add(L.z)));
    const exposure=smoothstep(3.6,8.,abs(L.z).max(abs(L.x))).mul(.89).add(.11);
    const amount=exposure.mul(bend).mul(name==='blade'||name==='dry'?uv().y.mul(.073).add(.004).mul(smoothstep(.21,1.34,L.y)):name==='ivy'?.014:.018);
    const translucency=abs(dot(view,N)).oneMinus().pow(2);
    albedo=albedo.mul(mix(vec3(.96,1,.96),vec3(1.42,1.26,.96),translucency));
    m.roughnessNode=float(.38).add(scan.r.mul(.21)).sub(exposure.mul(.084));
    m.positionNode=L.add(vec3(amount,amount.mul(.38),amount.mul(-.24)));
   }
   if(name==='linen'){
    const freeEnd=uv().y.oneMinus().pow(2);
    const blow=sin(clock.mul(1.82).add(L.z.mul(3.51))).mul(.077).add(.074).mul(freeEnd);
    m.positionNode=L.add(vec3(blow.mul(L.x.sign()).mul(-1),blow.mul(.21),blow.mul(.68)));
    const fade=texture(t.age,uv()).g;
    albedo=albedo.mul(mix(vec3(.37,.317,.19),vec3(1),smoothstep(.02,.33,uv().y.add(fade.mul(.29)).sub(.123))));
   }
   m.colorNode=albedo;
   m.aoNode=irr.g.mul(.76).add(.034).clamp(.034,1);
   if(['stone','basalt','wall','spall'].includes(name)){
    const splash=smoothstep(5.36,6.48,P.z.negate()).max(smoothstep(7.66,8.47,abs(P.x)));
    const slope=smoothstep(.52,.95,N.y);
    m.roughnessNode=m.roughnessNode.mul(splash.mul(slope.mul(.47).add(.16)).oneMinus()).max(.15);
   }
   m.emissiveNode=albedo.mul(irr).mul(metal?.84:1.29);
   if(name==='teak'||name==='case')m.emissiveNode=albedo.mul(irr.mul(1.34).add(vec3(.027,.032,.035)));
   if(name==='folio'||name==='tags')m.emissiveNode=albedo.mul(irr.add(.061)).mul(1.41);
   if(name==='linen')m.emissiveNode=albedo.mul(irr.mul(1.17).add(.146));
   if(name==='silk')m.emissiveNode=vec3(1.71,.98,.46).mul(albedo.add(.13)).mul(irr.r.mul(2.31).add(.64));
   if(leaves.includes(name)){
    const back=abs(dot(view,N)).oneMinus().mul(.164);
    const wax=texture(t.waves,st.mul(4.73));
    const drops=smoothstep(.761,.895,wax.b);
    m.emissiveNode=albedo.mul(irr.mul(1.024).add(.077).add(back)).add(irr.mul(drops).mul(.028));
    m.roughnessNode=m.roughnessNode.sub(drops.mul(.14)).max(.19);
   }
   if(name==='opal'){
    // Aged glass shades have darkened ends and uneven opacification.
    const clouding=texture(t.age,co.mul(2.6)).g;
    const transmission=clouding.mul(.51).add(.61).mul(scan.rgb.mul(1.58).add(.137));
    const shade=abs(dot(view,N)).mul(.93).add(.241);
    m.emissiveNode=vec3(2.86,1.61,.73).mul(transmission).mul(irr.r.add(.39).min(1.39)).mul(shade);
   }
   if(name==='brass')m.emissiveNode=albedo.mul(irr.add(vec3(.126,.101,.058)));
  }
  m.outputNode=vec4(output.rgb.clamp(0,7),output.a);
  batch(scene,g,m,name);
 }
}
// A pair of staggered lattices gives each rain impact its own radius and phase.
function ringField(coords,time,t){
 const grid=coords.floor(),r=texture(t.noise,grid.mul(.037).add(.214)).rgb;
 const age=fract(time.mul(1.67).add(r.b.mul(11)));
 const delta=fract(coords).sub(.5).sub(r.rg.sub(.5).mul(.52));
 const d=length(delta),k=d.sub(age.mul(.42));
 const pulse=sin(k.mul(113)).mul(smoothstep(0,.091,abs(k)).oneMinus()).mul(age.oneMinus()).mul(smoothstep(.27,.49,d).oneMinus());
 return delta.div(d.add(.001)).mul(pulse);
}
export function paving(scene,t,clock,scale){
 const m=new T.MeshBasicNodeMaterial();
 const floor=new T.Mesh(new T.PlaneGeometry(18,20).rotateX(-Math.PI/2),m);
 floor.position.z=-2;scene.add(floor);
 const st=vec2(P.x,P.z.negate()),outside=smoothstep(4.85,6.42,st.y);
 const tile=vec2(st.x.add(st.y),st.x.sub(st.y)).mul(.246);
 const d=texture(t.dirt,st.mul(.283)),slab=texture(t.floor,tile),n=texture(t.floorN,tile);
 const damp=texture(t.noise,st.mul(.131)),grain=texture(t.noise,st.mul(.89));
 const mold=texture(t.wall,st.mul(.29));
 const sparkle=texture(t.waves,st.mul(.61).add(clock.mul(.014)));
 const courtUV=vec2(st.x.add(9).div(18),st.y.add(8).div(20).oneMinus());
 const map=texture(t.court,courtUV);
 const chipped=texture(t.age,st.mul(.564));
 const feet=map.g,slit=map.b;
 const silicate=texture(t.breccia,st.mul(.61));
 const leak=smoothstep(0,1,length(st.sub(vec2(-.58,-1.65)).mul(vec2(.39,.43)))).oneMinus();
 const baseWet=map.r.add(leak.mul(.39)).add(grain.b.sub(.51).mul(.11)).add(damp.b.sub(.46).mul(.085));
 const puddle=smoothstep(.515,.567,baseWet);
 const meniscus=smoothstep(.39,.529,baseWet).mul(smoothstep(.53,.588,baseWet).oneMinus());
 const wet=puddle.mul(.72).add(smoothstep(.2,.48,baseWet).mul(.22)).add(.044);
 const dirt=smoothstep(.34,.85,feet.mul(.83).add(grain.g.mul(.24)).add(chipped.g.mul(.12)));
 const worn=slit.mul(.795).add(chipped.b.mul(.19)).clamp();
 let marble=slab.rgb.mul(vec3(1.21,1.29,1.33)).mul(mold.rgb.mul(.9).add(.846));
 marble=marble.mul(silicate.rgb.mul(.66).add(.649));
 marble=mix(marble,d.rgb.mul(1.73),outside);
 // Joints darken where runoff enters the substrate.
 const jointUV=mix(tile,st.mul(.283),outside).mul(4);
 const gap=abs(fract(jointUV).sub(.5));
 const groove=smoothstep(.488,.499,gap.x.max(gap.y)).mul(grain.g.mul(.54).add(.4));
 marble=marble.mul(groove.mul(-.47).add(1));
 // Black marble border and a sixteen-point compass inlaid with brass.
 const pin=abs(st.x.abs().sub(2.27)),ring=length(st.sub(vec2(0,2.55)));
 const inside=smoothstep(6,6.2,st.y).oneMinus();
 const edge=smoothstep(.124,.133,pin).oneMinus().mul(inside);
 marble=mix(marble,texture(t.stone,st.mul(.64)).rgb.mul(vec3(.096,.19,.21)),edge);
 const angle=atan(st.x,st.y.sub(2.55));
 const ray=cos(angle.mul(8)).mul(.5).add(.5).pow(2.).mul(cos(angle.mul(4)).mul(.24).add(.64)).add(.26);
 const star=smoothstep(-.008,.008,ring.sub(ray)).oneMinus();
 const band=(radius,w)=>smoothstep(w,w+.006,abs(ring.sub(radius))).oneMinus();
 const inlay=band(1.36,.018).max(band(1.27,.013)).max(band(1.21,.011)).max(band(.216,.027)).max(star.mul(smoothstep(.18,.19,ring))).max(smoothstep(.012,.018,abs(pin.sub(.106))).oneMinus().mul(inside));
 const brass=texture(t.oxide,st.mul(.71)).rgb.mul(vec3(2.9,3.5,1.53));
 marble=mix(marble,marble.mul(vec3(.16,.35,.38)),band(1.28,.097).max(star));
 marble=mix(marble,brass,inlay);
 const lichen=texture(t.moss,st.mul(.88));
 const darken=mix(vec3(1),lichen.rgb.mul(vec3(.77,.94,.65)).add(vec3(.19,.171,.152)),dirt);
 marble=marble.mul(darken).mul(worn.mul(-.97).add(1));
 const light=texture(t.light,courtUV).rgb.mul(255/111).pow(2);
 const V=normalize(cameraPosition.sub(P));
 const fresnel=pow(V.y.oneMinus().clamp(),4.82);
 const skyRain=smoothstep(4.75,6.1,st.y).max(smoothstep(6.9,8.61,abs(st.x))).max(leak.mul(.24));
 const rings=ringField(st.mul(2.21),clock.mul(.83),t).add(ringField(st.mul(3.65).add(3.7),clock.mul(.93),t)).mul(skyRain);
 const impact=rings.mul(.036).mul(puddle.mul(.68).add(.25));
 const striation=texture(t.dirtN,st.mul(.283));
 const normal=mix(n.rg,striation.rg,outside).sub(.5);
 const chipNormal=vec2(worn.dFdx(),worn.dFdy()).clamp(-.48,.48);
 const lens=normal.mul(.097).add(chipNormal.mul(.064)).add(grain.rg.sub(.5).mul(.014));
 const seam=vec2(meniscus.dFdx(),meniscus.dFdy()).clamp(-.4,.4);
 const warp=lens.mul(puddle.oneMinus().mul(.84).add(.09)).add(seam.mul(.024)).add(damp.rb.sub(.5).mul(.008))
  .add(sparkle.rg.sub(.5).mul(outside.mul(.0091).add(.0013))).add(impact);
 const mirror=reflector({resolutionScale:scale,generateMipmaps:true,bounces:false});
 mirror.target.rotation.x=-Math.PI/2;scene.add(mirror.target);
 mirror.uvNode=screenUV.flipX().add(warp).clamp(.002,.998);
 mirror.levelNode=mix(float(3.7),float(.23),wet).add(grain.b.mul(.38)).add(dirt.mul(.81));
 const reflection=mirror.rgb;
 const strength=fresnel.mul(.88).add(.058).mul(wet.mul(.79).add(.18)).add(inlay.mul(.12)).mul(dirt.mul(-.47).add(1));
 const diffuse=marble.mul(light).mul(wet.mul(-.53).add(1.26).sub(meniscus.mul(.11)));
 m.colorNode=mix(diffuse,reflection,strength.clamp(0,.94)).add(abs(impact.y).mul(.38));
}
