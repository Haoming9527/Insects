import * as T from 'three';

const TYPES={'<i2':Int16Array,'<u2':Uint16Array,'<i4':Int32Array,'<u4':Uint32Array,'<f4':Float32Array,'|u1':Uint8Array,'|i1':Int8Array};
const files=new Map();
export const clamp=T.MathUtils.clamp, mix=T.MathUtils.lerp, smooth=T.MathUtils.smoothstep;
export const TAU=Math.PI*2;
export const vec=(...args)=>new T.Vector3(...args);
export function seeded(seed=6123){
  let x=seed;
  return ()=>{ x=(Math.imul(x,1664525)+1013904223)>>>0; return x/4294967296; };
}
export function decode(bytes){
  const head=new DataView(bytes).getUint32(0,true);
  const {meta,buffers}=JSON.parse(new TextDecoder().decode(new Uint8Array(bytes,4,head)));
  const arrays={meta};
  for(const [key,[kind,size,start]] of Object.entries(buffers)) arrays[key]=new TYPES[kind](bytes,head+4+start,size);
  return arrays;
}
async function read(name){
  const response=await fetch('./world/'+name+'.bin');
  if(!response.ok) throw new Error('Unable to load '+name);
  let bytes=await response.arrayBuffer();
  if(new Uint8Array(bytes)[0]===31){
    const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
    bytes=await new Response(stream).arrayBuffer();
  }
  return decode(bytes);
}
export function asset(name){
  if(!files.has(name)) files.set(name,read(name));
  return files.get(name);
}
