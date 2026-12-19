// Wind, surf and rain bands are synthesized locally and occluded inside the building.
export function soundscape(camera){
 let context,bands=[];
 function begin(){
  if(context){if(context.state==='suspended')context.resume();return}
  try{
   const c=context=new AudioContext(),len=c.sampleRate*7;
   const b=c.createBuffer(2,len,c.sampleRate);
   for(let j=0;j<2;j++){const d=b.getChannelData(j);for(let i=0;i<len;i++)d[i]=Math.random()*2-1}
   for(const [freq,q,level] of [[89,.65,.19],[450,.68,.059],[2700,.45,.023],[6800,.75,.012]]){
    const source=c.createBufferSource(),filter=c.createBiquadFilter(),gain=c.createGain();
    source.buffer=b;source.loop=true;filter.type='bandpass';filter.frequency.value=freq;filter.Q.value=q;gain.gain.value=0;
    source.connect(filter).connect(gain).connect(c.destination);source.start(0,Math.random()*6);
    bands.push({gain,level});
   }
   document.addEventListener('visibilitychange',()=>document.hidden?c.suspend():c.resume())
  }catch{}
 }
 return {begin,update(t){
  let k=Math.max(0,Math.min(1,(-camera.position.z+1)/9));
  bands.forEach(({gain,level},i)=>gain.gain.setTargetAtTime(level*(.44+k*.74)*(.92+Math.sin(t*.67+i)*.09+Math.sin(t*.22)*.08),context.currentTime,.32))
 }};
}
