import * as T from 'three/webgpu';
const names='breccia brecciaN court age folio tags sky light noise waves floor floorN dirt dirtN stone stoneN turq turqN wall wallN spall spallN teak teakN bark barkN chips chipsN leaf moss patina oxide fern fernN hosta hostaN couch couchN case caseN aroid aroidN'.split(' ');
async function data(url) {
 const res=await fetch(url);if(!res.ok)throw Error(url+' '+res.status);
 let buf=await res.arrayBuffer();
 if(new Uint8Array(buf)[0]===31)buf=await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 return buf;
}
export async function load(progress){
 const textures={},loader=new T.TextureLoader();let done=0;
 const [manifest,buf]=await Promise.all([fetch('assets/scene.json').then(r=>r.json()),data('assets/marisol.bin.gz'),
  ...names.map(async name=>{
   const t=await loader.loadAsync('assets/'+name+'.jpg');
   t.wrapS=t.wrapT=T.RepeatWrapping;
   t.colorSpace=/N$|^(noise|waves|light|age|court)$/.test(name)?T.NoColorSpace:T.SRGBColorSpace;
   t.flipY=true;t.anisotropy=['floor','floorN','dirt','stone','teak'].includes(name)?4:1;
   if(name==='sky'||name==='light')t.wrapT=T.ClampToEdgeWrapping;
   if(name==='court')t.wrapS=t.wrapT=T.ClampToEdgeWrapping;
   t.name=name;textures[name]=t;progress(.75*(++done)/names.length);
  })
 ]);
 let byte=0;const geo={};
 for(const [m,[,n,,k]] of Object.entries(manifest.batches)){
  const g=new T.BufferGeometry();
  const field=(id,C,q,d)=>{
   const src=byte%C.BYTES_PER_ELEMENT?new C(buf.slice(byte,byte+n*q*C.BYTES_PER_ELEMENT)):new C(buf,byte,n*q),out=new Float32Array(n*q);byte+=src.byteLength;
   for(let j=0;j<q;j++)for(let i=0;i<n;i++)out[q*i+j]=src[n*j+i]/d;
   g.setAttribute(id,new T.BufferAttribute(out,q));
  };
  field('position',Int16Array,3,1800);field('normal',Int8Array,3,127);field('uv',Int16Array,2,1200);field('irr',Uint8Array,3,111);
  const src=new Uint16Array(buf,byte,k),idx=new (n>65535?Uint32Array:Uint16Array)(k);byte+=src.byteLength;
  for(let i=0,prev=0;i<k;i++){
   prev+=(src[i]>>>1)^-(src[i]&1);
   if(prev<0||prev>=n)throw Error('Invalid mesh index for '+m);
   idx[i]=prev;
  }
  g.setIndex(new T.BufferAttribute(idx,1));geo[m]=g;
 }
 if(byte!==buf.byteLength)throw Error('Geometry length mismatch');
 return {textures,geo,lights:manifest.lights};
}
