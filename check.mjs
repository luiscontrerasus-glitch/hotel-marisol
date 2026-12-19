import {readFileSync,existsSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import assert from 'node:assert/strict';
import {controls,walk} from './src/keys.js';
const path='dist/assets/';
const manifest=JSON.parse(readFileSync(path+'scene.json'));
const mesh=gunzipSync(readFileSync(path+'marisol.bin.gz'));
let offset=0,tris=0,vertices=0;
for(const [material,[start,n,idx,k]]of Object.entries(manifest.batches)){
 assert.equal(vertices,start);assert.equal(idx,tris*3);assert.equal(k%3,0);vertices+=n;
 assert(n>0&&k>0);
 offset+=n*16;let v=0;
 for(let i=0;i<k;i++){
  const code=mesh.readUInt16LE(offset);offset+=2;v+=(code>>>1)^-(code&1);
  assert(v>=0&&v<n,'Index outside '+material);
 }
 tris+=k/3;
}
assert.equal(mesh.byteLength,offset);
const names=readFileSync('src/load.js','utf8').match(/const names='(.+?)'/)[1].split(' ');
for(const name of names){
 const file=path+name+'.jpg';
 assert(existsSync(file),name);
 const jpg=readFileSync(file);assert.equal(jpg.readUInt16BE(0),0xffd8);assert.equal(jpg.readUInt16BE(jpg.length-2),0xffd9);
}
assert(!readFileSync('dist/main.js','utf8').includes('"Review",'),'Temporary inspection build');
for(const light of manifest.lights)assert(light.length===4&&light.every(Number.isFinite));
for(const x of [0,-5.6,5.6]){
 let start={x,z:-4.25};
 walk(start,0,-14);assert(start.z<-11&&start.z>=-11.43,'Terrace route '+x);
 walk(start,0,7.1);assert(start.z>=-4.4&&start.z<=-4.2);
}
const p={x:0,z:5.76};walk(p,0,-21);assert.equal(p.z,-11.43);walk(p,0,24);assert.equal(p.z,6.96);
const col={x:2.8,z:3.5};walk(col,0,-4);assert(col.z>1.5);
const desk={x:-3,z:3.5};walk(desk,-8,0);assert(desk.x>-5.14);
const glass={x:2.02,z:-3};walk(glass,0,-6);assert(glass.z>-6);
// Drive the real update loop with synthetic input at two frame rates.
for(const hz of [30,75]){
 const events={},listen=(key,fn)=>{events[key]=fn};
 globalThis.location={search:'?view=entry'};globalThis.addEventListener=listen;
 globalThis.document={addEventListener:listen};globalThis.matchMedia=()=>({matches:hz===30});
 const camera={position:{set(x,y,z){Object.assign(this,{x,y,z})}},rotation:{set(x,y,z){Object.assign(this,{x,y,z})}}};
 const update=controls({addEventListener:listen},camera,()=>{});
 events.keydown({code:'KeyW'});
 let tilt=0;
 for(let i=0;i<hz*8;i++){update(1/hz);tilt=Math.max(tilt,Math.abs(camera.rotation.z))}
 assert.equal(tilt>0,hz===75);assert(camera.position.z<-10.5&&camera.position.z>=-11.43);
 events.keyup({code:'KeyW'});for(let i=0;i<hz*2;i++)update(1/hz);
 assert(Math.abs(camera.rotation.z)<.000001&&Math.abs(camera.position.y-1.58)<.00001);
}
console.log(vertices,'vertices and',tris,'triangles verified.',names.length,'textures verified. Entrance, all three passages, rail, column, desk and broken glazing tested.');
