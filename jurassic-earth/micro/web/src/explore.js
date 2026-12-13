import * as T from 'three';
import {asset,vec,clamp} from './data.js';
import {pilot} from './camera.js';
import shared from '../shaders/shared.glsl';
import mesh from '../shaders/mesh.vert';
import shade from '../shaders/dark.frag';
import matter from '../shaders/matter.frag';
import plane from '../shaders/plane.vert';
import sky from '../shaders/sky.frag';
import finish from '../shaders/grade.frag';

const canvas=document.querySelector('canvas');
const small=matchMedia('(pointer:coarse)').matches||navigator.hardwareConcurrency<5;
const gl=canvas.getContext('webgl2',{alpha:false,antialias:false,powerPreference:'high-performance'});
const I=new T.Matrix4(),Z=vec(0,0,1),F=new T.Matrix4().makeScale(1,1,-1);
const scene={
  targets:[vec(),vec(),vec()].map((p,i)=>Object.assign(p,{radius:[10,49,32][i]})),
  ground(x,y){
    const q=Math.max(52-y,y-493,Math.abs(x)-446+24*Math.sin(y*.021));
    let height=Math.max(0,Math.min(15+q*.19,29-49*Math.exp(-Math.max(q,0)*.021))+5.67*Math.sin(x*.056+y*.011)+3*Math.sin(.19*y+x*.018)-3);
    if(Math.abs(x)<401&&Math.abs(y)<31){
      const bark=42+.038*x+2.8*Math.sin(.021*x)+.62*Math.sin(.041*x+.5);
      height=Math.max(height,bark-31+Math.sqrt(961-y*y));
    }
    return height;
  }
};
function skeleton(data){
  const local=data.rest.slice();
  const nodes=Array.from({length:local.length/11},()=>new T.Matrix4());
  const animated=data.meta.anim.map(([index,start,step,n,lo,delta,first])=>{
    const width=lo.length,values=new Float32Array(n*width);
    const changes=data['t'+index];
    for(let j=0;j<width;j++){
      let x=0;
      for(let i=0;i<n;i++){
        x=(x+changes[j*n+i])&65535;
        values[i*width+j]=lo[j]+delta[j]*x;
      }
    }
    return frame=>{
      const t=clamp((frame-start)/step,0,n-1);
      const i=Math.min(n-2,Math.floor(t)),m=t-i;
      for(let j=0;j<width;j++)local[index*11+first+1+j]=(1-m)*values[i*width+j]+m*values[(i+1)*width+j];
    };
  });
  const p=vec(),s=vec(),q=new T.Quaternion();
  return seconds=>{
    for(const animate of animated)animate(seconds*24);
    for(let i=0;i<nodes.length;i++){
      const j=11*i,parent=local[j];
      p.fromArray(local,j+1);s.fromArray(local,j+8);
      q.set(local[j+5],local[j+6],local[j+7],local[j+4]).normalize();
      nodes[i].compose(p,q,s);
      if(parent>=0)nodes[i].premultiply(nodes[parent]);
    }
    data.meta.targets.forEach((k,i)=>scene.targets[i].setFromMatrixPosition(nodes[k]));
    return nodes;
  };
}
function compile(vertex,fragment){
  const shaderProgram=gl.createProgram();
  const header='#version 300 es\nprecision highp float;\nprecision highp int;\n#define STEPS '+(small?10:16)+'\n'+shared+'\n';
  for(const [type,src] of [[gl.VERTEX_SHADER,vertex],[gl.FRAGMENT_SHADER,fragment]]){
    const shader=gl.createShader(type);gl.shaderSource(shader,header+src);gl.compileShader(shader);
    gl.attachShader(shaderProgram,shader);gl.deleteShader(shader);
  }
  gl.linkProgram(shaderProgram);
  if(!gl.getProgramParameter(shaderProgram,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(shaderProgram)+' '+gl.getAttachedShaders(shaderProgram).map(s=>gl.getShaderInfoLog(s)).join(' '));
  const lookup=new Map();
  const uniform=name=>{
    if(!lookup.has(name))lookup.set(name,gl.getUniformLocation(shaderProgram,name));
    return lookup.get(name);
  };
  gl.useProgram(shaderProgram);
  ['spores','oc0','oc1','cells','lightmap','back','plate','depths'].forEach((name,i)=>gl.uniform1i(uniform(name),i));
  return values=>{
    gl.useProgram(shaderProgram);
    for(const [key,value] of Object.entries(values)){
      const id=uniform(key);if(id==null)continue;
      if(value.isMatrix4)gl.uniformMatrix4fv(id,false,value.elements);
      else if(value.isVector3)gl.uniform3f(id,value.x,value.y,value.z);
      else if(Array.isArray(value))gl.uniform2fv(id,value);
      else gl.uniform1f(id,value);
    }
  };
}
const bind=(i,texture)=>{
  gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,texture);
};
function params(repeat=false,filter=gl.LINEAR){
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,repeat?gl.REPEAT:gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,repeat?gl.REPEAT:gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,filter);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,filter===gl.NEAREST?gl.NEAREST:gl.LINEAR);
}
async function bitmap(file){
  const blob=await fetch('./world/'+file+'.png').then(r=>r.blob());
  return createImageBitmap(blob,{colorSpaceConversion:'none',premultiplyAlpha:'none'});
}
function texture(bmp,i){
  const tex=gl.createTexture();bind(i,tex);
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,bmp);
  gl.generateMipmap(gl.TEXTURE_2D);params(i===0,gl.LINEAR_MIPMAP_LINEAR);bmp.close();
  return tex;
}
function target(w,h,hdr,shadow=false,mip=false){
  const fb=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,fb);
  const z=gl.createTexture();bind(8,z);
  gl.texStorage2D(gl.TEXTURE_2D,1,gl.DEPTH_COMPONENT24,w,h);
  params(false,shadow?gl.LINEAR:gl.NEAREST);
  gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,z,0);
  let color;
  if(shadow){
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL);
    gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE);
  }else{
    color=gl.createTexture();bind(8,color);
    gl.texStorage2D(gl.TEXTURE_2D,mip?5:1,hdr?gl.RGBA16F:gl.RGBA8,w,h);
    params(false,mip?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);
    gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,color,0);
  }
  if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('Could not allocate viewport');
  return {z,color,use(){gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.viewport(0,0,w,h);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);},
    dispose(){gl.deleteFramebuffer(fb);gl.deleteTexture(z);if(color)gl.deleteTexture(color);}};
}
function buffer(kind,data,usage=gl.STATIC_DRAW){
  const v=gl.createBuffer();gl.bindBuffer(kind,v);gl.bufferData(kind,data,usage);return v;
}
function object([key,ids,lo,size,title],data){
  const vao=gl.createVertexArray();gl.bindVertexArray(vao);
  const get=x=>data[key+x];
  const pos=Float32Array.from(get('p'),(v,j)=>v/65535*size[j%3]+lo[j%3]);
  const kind=get('c')[3];
  function attr(i,k,dim,type,norm){
    buffer(gl.ARRAY_BUFFER,k);gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,dim,type,norm,0,0);
  }
  attr(0,pos,3,gl.FLOAT,false);attr(1,get('n'),3,gl.BYTE,true);
  attr(2,get('c'),4,gl.UNSIGNED_BYTE,true);attr(3,get('u'),2,gl.UNSIGNED_SHORT,true);
  const tri=get('t'),count=tri.length,index=tri instanceof Uint32Array?gl.UNSIGNED_INT:gl.UNSIGNED_SHORT;
  buffer(gl.ELEMENT_ARRAY_BUFFER,tri);
  const rows=new Float32Array(12*ids.length);
  const stream=buffer(gl.ARRAY_BUFFER,rows,gl.DYNAMIC_DRAW);
  for(let i=0;i<3;i++){
    gl.enableVertexAttribArray(4+i);gl.vertexAttribPointer(4+i,4,gl.FLOAT,false,48,i*16);gl.vertexAttribDivisor(4+i,1);
  }
  gl.bindVertexArray(null);
  const bounds=vec().fromArray(size),radius=bounds.length()*.5;
  const offset=vec().fromArray(lo).addScaledVector(bounds,.5);
  const sphere=new T.Sphere(),point=vec();
  let used=0;
  return {kind,title,shadow:![7,14,15,18].includes(kind)&&!title.includes('canopy')&&!title.includes('Basin'),
    prepare(nodes,frustum,reflect,casting){
      used=0;
      for(const i of ids){
        const m=nodes[i],e=m.elements;
        sphere.center.copy(offset).applyMatrix4(m);sphere.radius=radius*m.getMaxScaleOnAxis()+2.;
        if(!frustum.intersectsSphere(sphere)&&!reflect.intersectsSphere(sphere)&&!casting.intersectsSphere(sphere))continue;
        let at=12*used++;
        for(let j=0;j<3;j++){
          rows[at++]=e[j];rows[at++]=e[4+j];rows[at++]=e[8+j];rows[at++]=e[12+j];
        }
      }
      if(used){gl.bindBuffer(gl.ARRAY_BUFFER,stream);gl.bufferSubData(gl.ARRAY_BUFFER,0,rows,0,used*12);}
    },
    draw(){if(used){gl.bindVertexArray(vao);gl.drawElementsInstanced(gl.TRIANGLES,count,index,0,used);}}
  };
}
async function start(){
  if(!gl)throw Error('WebGL2 is unavailable');
  const assets=Promise.all([asset('island'),...['spores','ocellus0','ocellus1','lattice'].map(bitmap)]);
  const hdr=Boolean(gl.getExtension('EXT_color_buffer_float'));
  const shadePass=compile(mesh,shade),skyPass=compile(plane,sky),drawPass=compile(mesh,matter),grade=compile(plane,finish);
  const [data,...images]=await assets;
  const maps=images.map(texture);
  const objects=data.meta.table.map(entry=>object(entry,data)).sort((a,b)=>(a.kind===7)-(b.kind===7));
  const motion=skeleton(data);
  const camera=new T.PerspectiveCamera(39,1,.5,6800);camera.up.copy(Z);
  const light=new T.OrthographicCamera(-1,1,1,-1,.01,1580);light.up.copy(Z);
  const size=small?1024:2048;
  const shadows=target(size,size,hdr,true);
  let bufferA,mirror,epoch,hero=0,startTime=0,locked=true,ratio=1;
  const update=pilot(canvas,camera,scene,(value,index)=>{epoch=value;locked=index===0;startTime=hero;});
  const release=()=>{locked=false;};
  canvas.addEventListener('pointerdown',release);
  addEventListener('keydown',e=>{if(e.code!=='KeyR'&&e.code!=='Digit1'&&e.code!=='Home'&&e.code!=='KeyM')release();});
  const resize=()=>{
    const r=ratio*Math.min(1.8,devicePixelRatio,Math.sqrt((small?780000:2160000)/(innerWidth*innerHeight)));
    const w=canvas.width=Math.max(64,Math.round(innerWidth*r)),h=canvas.height=Math.max(64,Math.round(innerHeight*r));
    bufferA?.dispose();mirror?.dispose();bufferA=target(w,h,hdr,false,true);mirror=target(Math.ceil(w*.38),Math.ceil(h*.38),hdr);
    camera.aspect=w/h;camera.updateProjectionMatrix();
  };
  resize();addEventListener('resize',resize);
  const sun=vec(),center=vec(),eye=vec(),shadow=new T.Matrix4(),direct=new T.Matrix4(),ref=new T.Matrix4(),inverse=new T.Matrix4();
  const frustum=new T.Frustum(),reflection=new T.Frustum(),casting=new T.Frustum();
  gl.depthFunc(gl.LEQUAL);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
  const square=()=>{gl.bindVertexArray(null);gl.drawArrays(gl.TRIANGLES,0,3);};
  let previous=0,frames=0,total=0;
  function tick(now){
    if(document.hidden){previous=0;requestAnimationFrame(tick);return;}
    const elapsed=previous?(now-previous)*.001:1/60,dt=Math.min(elapsed,.09);
    if(previous&&elapsed<(small?.031:.014)){requestAnimationFrame(tick);return;}
    previous=now;hero+=dt;
    epoch=locked?32.5+4.4*Math.sin((hero-startTime)*.484):(epoch+dt*.82)%120;
    const t=epoch,nodes=motion(t);
    const facing=update(dt);
    const focus=camera.userData.focus;
    const width=2*Math.tan(camera.fov*Math.PI/360)*camera.aspect;
    direct.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);
    ref.multiplyMatrices(direct,F);
    sun.set(-.55+.69*T.MathUtils.smoothstep(t,56,94),1,.29+.68*Math.sin(Math.PI*Math.min(t,100)/100)+.24*T.MathUtils.smoothstep(t,100,109)).normalize();
    const span=clamp(width*focus*2.46,96,790);
    center.copy(camera.position).addScaledVector(facing,Math.min(focus,480));
    light.left=light.bottom=-span*.5;light.right=light.top=span*.5;light.updateProjectionMatrix();
    light.position.copy(center).addScaledVector(sun,790);light.lookAt(center);light.updateMatrixWorld();
    shadow.multiplyMatrices(light.projectionMatrix,light.matrixWorldInverse);
    for(const k of [12,13])shadow.elements[k]=Math.round(shadow.elements[k]*size*.5)*2/size;
    frustum.setFromProjectionMatrix(direct);reflection.setFromProjectionMatrix(ref);casting.setFromProjectionMatrix(shadow);
    for(const model of objects)model.prepare(nodes,frustum,reflection,casting);
    shadows.use();gl.enable(gl.DEPTH_TEST);shadePass({t,clip:shadow});
    for(const model of objects)if(model.shadow)model.draw();
    bind(4,shadows.z);
    const settings={t,sun,sunClip:shadow,mode:0,refClip:ref,res:[canvas.width,canvas.height]};
    for(const pass of [1,0]){
      const clip=pass?ref:direct;
      bind(5,pass?maps[0]:mirror.color);
      (pass?mirror:bufferA).use();
      eye.copy(camera.position);if(pass)eye.z=-eye.z;
      inverse.copy(clip).invert();
      gl.disable(gl.DEPTH_TEST);
      skyPass({...settings,observer:eye,invClip:inverse});square();
      gl.enable(gl.DEPTH_TEST);
      drawPass({...settings,clip,passKind:pass,observer:eye});
      for(const model of objects){
        if(pass&&model.kind===15)continue;
        if(model.kind===7)gl.enable(gl.BLEND);
        model.draw();
      }
      gl.disable(gl.BLEND);
    }
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,canvas.width,canvas.height);gl.disable(gl.DEPTH_TEST);
    bind(6,bufferA.color);gl.generateMipmap(gl.TEXTURE_2D);bind(7,bufferA.z);
    grade({...settings,observer:eye,invClip:inverse,iris:locked?.015:.007,focus,yScale:width,exposure:1.17});square();
    if(!canvas.classList.contains('active'))canvas.classList.add('active');
    if(hero>1.3){
      frames++;total+=elapsed;
      if(frames>=36){
        const speed=total/frames,next=clamp(ratio+(speed>.049?-.13:speed<.022?.045:0),.53,1);
        if(next!==ratio){ratio=next;resize();}
        frames=0;total=0;
      }
    }
    requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
}
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();document.querySelector('aside').hidden=false;});
canvas.addEventListener('webglcontextrestored',()=>location.reload());
start().catch(error=>{console.error(error);document.querySelector('aside').hidden=false;});
