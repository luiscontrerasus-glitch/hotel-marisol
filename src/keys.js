// Two-dimensional swept walking on the continuous floor slab. +Z is inland.
const obstacles=[];
const rect=(x,z,w,d,rot=0)=>obstacles.push({x,z,w:w*.5,d:d*.5,s:Math.sin(rot),c:Math.cos(rot)});
const circle=(x,z,r)=>obstacles.push({x,z,r});
for(const x of [-2.8,2.8,-8.4,8.4])for(const z of [.85,-6])rect(x,z,1.03,1.03);
for(const x of [-5.6,0,5.6])for(const side of [-1,1])rect(x+side*2.02,-6,.94,.16);
rect(-5.89,4.02,1.32,3.49);for(const z of [2.28,5.76])circle(-5.89,z,.66);
rect(-8.09,4.12,.92,5);
for(const [x,z,k,r] of [[6.62,-2.23,1.09,-1.66],[4.94,-.056,.92,3.06],[6.59,4.22,.95,-1.41],[-6.6,-2.77,1.06,1.62]])rect(x,z,2.68*k,.92*k,r);
for(const [x,z,r]of [[4.8,-2.33,.71],[5.13,4.49,.58],[-7.29,-4.73,.56],[-3.62,-4.94,.39],[3.79,1.82,.52],[7.54,-5.03,.48],[-7.36,1.16,.48],[7.41,6.62,.54],[-3.88,6.86,.45],[3.87,-6.95,.4]])circle(x,z,r);
for(const [x,z]of [[-4.44,4.45],[-4.18,5.51],[5.62,-3.56]])rect(x,z,.68,.24);
const clamp=(a,l,h)=>Math.max(l,Math.min(a,h));
export function walk(p,dx,dz) {
 const steps=1+Math.floor(Math.hypot(dx,dz)/.085);
 for(let j=0;j<steps;j++){
  p.x+=dx/steps;p.z+=dz/steps;
  for(let it=0;it<2;it++){
   p.z=clamp(p.z,-11.43,6.96);
   p.x=clamp(p.x,p.z< -6.44?-8.21:-7.98,p.z< -6.44?8.21:7.98);
   for(const o of obstacles){
    const u=p.x-o.x,v=p.z-o.z;let x=u,z=v;
    if(!o.r){
     const a=clamp(u*o.c-v*o.s,-o.w,o.w),b=clamp(u*o.s+v*o.c,-o.d,o.d);
     x-=a*o.c+b*o.s;z-=b*o.c-a*o.s;
    }
    const r=(o.r||0)+.226,d=Math.hypot(x,z);
    if(d<r&&d>0){p.x+=x*(r/d-1);p.z+=z*(r/d-1)}
   }
  }
 }
 return p;
}
export function controls(canvas,camera,beginSound){
 const keys=new Set(),touches=new Map(),p=camera.position;
 let yaw=0,pitch=.018,velX=0,velZ=0,phase=0,startX=0,startY=0,drag=false;
 const reduce=matchMedia('(prefers-reduced-motion: reduce)');
 let stride=0;
 const params=new URLSearchParams(location.search);
 const views={entry:[-.14,1.57,5.76,-.028,.033],lounge:[3.12,1.54,-3.87,-2.09,-.13],desk:[-2.46,1.52,2.75,1.81,-.11],sea:[.18,1.57,-8.11,.05,-.03],facade:[.1,1.6,-10.9,Math.PI,.15],hall:[.34,1.64,-4.46,3.12,.039],floor:[-.92,1.38,-.77,-.36,-.66],plants:[-1.35,1.46,-3.62,.98,-.13],doors:[1.07,1.58,.3,2.94,.07]};
 const view=views[params.get('view')]||views.entry;
 p.set(...view.slice(0,3));yaw=view[3];pitch=view[4];
 camera.rotation.order='YXZ';
 function look(x,y,f=.0021){yaw-=x*f;pitch=clamp(pitch-y*f,-1.53,1.52)}
 addEventListener('keydown',e=>{
  if(e.metaKey||e.ctrlKey||e.altKey)return;
  keys.add(e.code);if(['Space','ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(e.code))e.preventDefault();
  if(!e.repeat)beginSound();
 });
 addEventListener('keyup',e=>keys.delete(e.code));
 addEventListener('blur',()=>{keys.clear();touches.clear();drag=false});
 canvas.addEventListener('pointerdown',e=>{
  canvas.focus();beginSound();
  startX=e.clientX;startY=e.clientY;
  if(e.pointerType==='touch'){
   touches.set(e.pointerId,{x:startX,y:startY,u:startX,v:startY,walk:startX<innerWidth*.43});
  }else drag=true;
  if(!document.pointerLockElement)canvas.setPointerCapture(e.pointerId);
 });
 canvas.addEventListener('pointermove',e=>{
  const t=touches.get(e.pointerId);
  if(t){if(!t.walk)look(e.clientX-t.u,e.clientY-t.v,.0043);t.u=e.clientX;t.v=e.clientY}
  else if(drag&&!document.pointerLockElement)look(e.movementX,e.movementY,.0038);
 });
 document.addEventListener('mousemove',e=>{if(document.pointerLockElement===canvas)look(e.movementX,e.movementY)});
 canvas.addEventListener('pointerup',e=>{
  if(drag&&!document.pointerLockElement&&Math.hypot(e.clientX-startX,e.clientY-startY)<4&&e.pointerType!=='touch'){
   try{canvas.requestPointerLock?.()?.catch(()=>{})}catch{}
  }
  drag=false;touches.delete(e.pointerId);
 });
 canvas.addEventListener('pointercancel',e=>{touches.delete(e.pointerId);drag=false});
 document.addEventListener('pointerlockchange',()=>{drag=false;keys.clear()});
 return dt=>{
  const held=k=>+keys.has(k);
  let x=held('KeyD')-held('KeyA'),z=held('KeyS')-held('KeyW');
  yaw+=dt*1.61*(held('ArrowLeft')-held('ArrowRight'));
  pitch=clamp(pitch+dt*1.23*(held('ArrowUp')-held('ArrowDown')),-1.52,1.52);
  for(const t of touches.values())if(t.walk){x+=(t.u-t.x)/59;z+=(t.v-t.y)/59}
  let crouch=held('KeyC'),speed=(crouch?1:held('ShiftLeft')?3.68:2.13)/Math.max(1,Math.hypot(x,z));
  const damp=1-Math.exp(-dt*15);
  velX+=((x*Math.cos(yaw)+z*Math.sin(yaw))*speed-velX)*damp;
  velZ+=((-x*Math.sin(yaw)+z*Math.cos(yaw))*speed-velZ)*damp;
  const ox=p.x,oz=p.z;walk(p,velX*dt,velZ*dt);
  const dist=Math.hypot(ox-p.x,oz-p.z);phase+=dist*4.69;
  // Dampen the heel strike at low speeds and settle completely when stopped.
  const drive=reduce.matches?0:Math.min(1,dist/(Math.max(dt,.0001)*2.08));
  stride+=(drive-stride)*(1-Math.exp(-dt*9.4));
  const weight=Math.sin(phase*.5);
  const bob=(Math.sin(phase)*.0165+Math.sin(phase*2-.75)*.0029)*stride;
  p.y+=(1.58-.65*crouch+bob-p.y)*damp;
  camera.rotation.set(pitch+.0024*stride*Math.cos(phase-.6),yaw+.0018*stride*weight,.0047*stride*Math.sin(.5*phase+.59),'YXZ');
 };
}
