import * as T from 'three/webgpu';
import {uniform} from 'three/tsl';
import {rocks,diffusion,glassEdges} from './detail.js';
import {cameraPass} from './optics.js';
import {load} from './load.js';
import {controls} from './keys.js';
import {soundscape} from './storm.js';
import {interior,paving} from './surfaces.js';
import {coast,rain,impacts} from './coast.js';
const canvas=document.querySelector('canvas'),veil=document.querySelector('#veil'),bar=veil.querySelector('b');
const progress=n=>{bar.style.width=n*100+'%'};
function fail(error){console.error(error);veil.classList.remove('hide');let p=document.createElement('p');p.textContent=error.message||String(error);veil.append(p)}
async function main(){
 const scene=new T.Scene(),camera=new T.PerspectiveCamera(66,1,.035,610);
 const previewGL=!navigator.gpu?document.createElement('canvas').getContext('webgl2'):null;
 const software=previewGL&&previewGL.getExtension('WEBGL_debug_renderer_info')&&/swiftshader|llvmpipe|software/i.test(previewGL.getParameter(0x9246));
 previewGL?.getExtension('WEBGL_lose_context')?.loseContext();
 const renderer=new T.WebGPURenderer({canvas,antialias:!software,alpha:false,powerPreference:'high-performance'});
 const [assets]=await Promise.all([load(progress),renderer.init()]);
 const gpu=renderer.backend.isWebGPUBackend===true;
 console.log('Marisol | '+(gpu?'WebGPU':'WebGL 2'));
 renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.04;
 const time=uniform(0);
 scene.fog=new T.FogExp2(0x839fa5,.0154);
 const env=assets.textures.sky;
 const small=document.createElement('canvas');small.width=768;small.height=384;
 small.getContext('2d').drawImage(env.image,0,0,768,384);
 const indirect=new T.CanvasTexture(small);indirect.colorSpace=T.SRGBColorSpace;indirect.mapping=T.EquirectangularReflectionMapping;
 scene.environment=indirect;scene.environmentIntensity=.54;
 const rim=new T.DirectionalLight(0xcce1e9,.084);rim.position.set(5,8,-14);scene.add(rim);
 for(const [x,y,z,k]of assets.lights.filter(a=>a[3]>1)){
  const point=new T.PointLight(0xffbb78,1.12,5.2,2);point.position.set(x,z-.29,-y);scene.add(point);
 }
 const deskLight=new T.PointLight(0xffc785,.71,2.88,2);deskLight.position.set(-6.06,1.67,4.28);scene.add(deskLight);
 const uaSmall=matchMedia('(pointer:coarse)').matches;
 let target=software?580000:uaSmall?1050000:gpu?2900000:1780000;
 function size(){
  const w=innerWidth,h=innerHeight;
  camera.aspect=w/h;camera.fov=w<h?79:65;camera.updateProjectionMatrix();
  renderer.setPixelRatio(Math.min(devicePixelRatio,Math.sqrt(target/(w*h))));renderer.setSize(w,h,false)
 }
 addEventListener('resize',size);size();
 interior(scene,assets,time);
 rocks(scene,assets.textures);diffusion(scene,assets.lights);glassEdges(scene,assets.geo);
 coast(scene,assets.textures,time);paving(scene,assets.textures,time,software?.42:uaSmall?.45:gpu?.79:.64);rain(scene,time);impacts(scene,time);
 // In the WebGL fallback the mip chain is generated before MSAA resolve.
 // Keep that target single-sampled so every diffusion level is from this frame.
 const expose=cameraPass(renderer,scene,camera,time,gpu&&!uaSmall);
 function renderView(){
  rim.intensity=.078+.009*Math.sin(time.value*.18);
  deskLight.intensity=.72+.013*Math.sin(time.value*2.47);
  expose();
 }
 const audio=soundscape(camera),motion=controls(canvas,camera,audio.begin);
 progress(.87);motion(0);
 await new Promise(r=>requestAnimationFrame(r));
 renderView();progress(1);veil.classList.add('hide');
 let last=performance.now(),frames=0,windowStart=last;
 function draw(now){
  const dt=Math.min(.125,Math.max(0,(now-last)*.001));last=now;
  if(document.hidden)return;
  time.value=now*.001;motion(dt);audio.update(time.value);
  renderView();

  if(++frames%36===0){
   const fps=36000/(now-windowStart);windowStart=now;
   if(fps<26&&target>680000){target=Math.max(670000,target*.76);size()}
  }
 }
 renderer.setAnimationLoop(draw);
}
main().catch(fail);
