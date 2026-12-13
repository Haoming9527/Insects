import {vec, clamp, mix} from './data.js';

export function pilot(canvas,camera,land,resetTime){
  const aim=vec(),front=vec(),velocity=vec(),waypoint=vec();
  const keys=new Set(),pointers=new Map();
  const audio=new Audio('./world/river.m4a');audio.loop=true;audio.preload='none';audio.volume=.6;
  const views=[
    [187,-108,249,94,6,97,32.5,36],
    [-27,-36,59,-51,1,43,8.2,39],
    [-62,28,137,-136,154,84,56.4,41],
    [258,-239,302,2,99,71,34,57],
    [-51,75,130,-121,154,86,79.1,42],
    [-122,-98,234,-145,1300,586,12.6,49],
    // Low side views before the claws release or re-grip the branch.
    [123,-84,104,106,6,100,37.9,24],
    [-87,63,86,-107,154,82,59.6,25],
    [-96,245,88,-115,154,81,76.13,25]
  ];
  let focal=190,baseFov=36;
  let heading,tilt,yaw,pitch,eye,route=false,zoom=1,flying=0,muted=false;
  let sideways=0,ahead=0,pinch=0;
  const pos=camera.position;
  function view(index){
    const [x,y,z,tx,ty,tz,time,fov]=views[index];
    eye=z;pos.set(x,y,z);focal=Math.hypot(tx-x,ty-y,tz-z);baseFov=fov;
    camera.userData.focus=focal;camera.fov=baseFov;
    yaw=heading=Math.atan2(tx-x,ty-y);
    pitch=tilt=Math.atan2(tz-pos.z,Math.hypot(tx-x,ty-y));
    velocity.setScalar(0);zoom=1;route=false;flying=0;camera.userData.seeking=false;
    resetTime(time,index);
  }
  view(0);
  const sound=()=>{if(audio.paused && !muted)audio.play().catch(()=>{});};
  function turn(dx,dy){
    const speed=camera.fov*Math.PI/180/innerHeight;
    heading-=dx*speed*1.35;
    tilt=clamp(tilt+dy*speed*1.35,-1.51,1.51);
  }
  function go(x,y){
    const ray=vec(2*x/innerWidth-1,1-2*y/innerHeight,.5).unproject(camera).sub(pos).normalize();
    let k=1;
    while(k<Math.min(345,18+eye*.93)){
      waypoint.copy(pos).addScaledVector(ray,k);
      if(waypoint.z<=land.ground(waypoint.x,waypoint.y)+.04)break;
      k+=.23+.027*k;
    }
    if(ray.z>.22)waypoint.copy(pos).addScaledVector(ray,82.);
    waypoint.z=clamp(waypoint.z+7.,6.,508.);
    waypoint.lerp(pos,.31);
    route=true;
  }
  const span=()=>{
    const [a,b]=[...pointers.values()];return Math.hypot(a.x-b.x,a.y-b.y);
  };
  canvas.addEventListener('pointerdown',e=>{
    sound();canvas.setPointerCapture(e.pointerId);
    const x=e.clientX,y=e.clientY;
    pointers.set(e.pointerId,{x,y,ox:x,oy:y,move:e.pointerType==='touch'&&x<innerWidth*.4&&y>innerHeight*.55});
    route=false;
    if(pointers.size===2)pinch=span();
  });
  canvas.addEventListener('pointermove',e=>{
    const p=pointers.get(e.pointerId);if(!p)return;
    const x=e.clientX,y=e.clientY,dx=x-p.x,dy=y-p.y;
    p.x=x;p.y=y;
    if(pointers.size===2 && ![...pointers.values()].some(q=>q.move)){
      const gap=span();if(gap>2 && pinch>2)zoom=clamp(zoom*gap/pinch,.69,3.4);pinch=gap;
      for(const point of pointers.values())point.pinched=true;
    }else if(p.move){
      sideways=clamp((x-p.ox)/52,-1,1);
      ahead=clamp((p.oy-y)/52,-1,1);
    }else turn(dx,dy);
  });
  function release(e){
    const p=pointers.get(e.pointerId);if(!p)return;
    pointers.delete(e.pointerId);
    if(p.move)sideways=ahead=0;
    if(!p.pinched && e.type==='pointerup' && Math.hypot(p.x-p.ox,p.y-p.oy)<5)go(p.x,p.y);
  }
  for(const type of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(type,release);
  canvas.addEventListener('wheel',e=>{
    e.preventDefault();zoom=clamp(zoom*Math.exp(-e.deltaY*.00115),.7,3.6);
  },{passive:false});
  window.addEventListener('keydown',e=>{
    if(e.ctrlKey||e.metaKey||e.altKey)return;
    const k=e.code;
    if(k.startsWith('Arrow')||k==='Space')e.preventDefault();
    if(k==='KeyM'&&!e.repeat){muted=!muted;audio.muted=muted;}
    sound();
    if(/^Digit[1-9]$/.test(k)&&!e.repeat)view(+k.at(-1)-1);
    if(k==='KeyR'||k==='Home')view(0);
    if(k==='Escape')route=false;
    keys.add(k);
  });
  window.addEventListener('keyup',e=>keys.delete(e.code));
  window.addEventListener('blur',()=>{keys.clear();pointers.clear();sideways=ahead=0;route=false;});
  document.addEventListener('visibilitychange',()=>{if(document.hidden)audio.pause();else if(audio.currentTime>0)sound();});
  const key=k=>keys.has(k)?1:0;
  function update(dt){
    heading+=dt*(key('ArrowRight')-key('ArrowLeft'))*1.55/zoom;
    tilt=clamp(tilt+dt*(key('KeyI')-key('KeyK')),-1.51,1.51);
    const smoothing=1.-Math.exp(-21.*dt);
    yaw=mix(yaw,heading,smoothing);pitch=mix(pitch,tilt,smoothing);
    const dx=Math.sin(yaw),dy=Math.cos(yaw);
    front.set(dx*Math.cos(pitch),dy*Math.cos(pitch),Math.sin(pitch));
    const speed=(key('ShiftLeft')||key('ShiftRight')?253:82)*clamp(eye*.005,.32,1.62);
    const fw=clamp(key('KeyW')-key('KeyS')+key('ArrowUp')-key('ArrowDown')+ahead,-1,1);
    const rt=clamp(key('KeyD')-key('KeyA')+sideways,-1,1);
    const raise=key('KeyE')+key('Space')-key('KeyQ')-key('KeyC');
    if(fw||rt||raise)route=false;
    if(route){
      aim.copy(waypoint).sub(pos);
      const len=aim.length();if(len<.31)route=false;
      aim.setLength(Math.min(len*2.6,speed*1.55));
    }else{
      aim.copy(front).multiplyScalar(fw).addScaledVector(vec(dy,-dx,0),rt);
      if(aim.length()>1)aim.normalize();
      aim.multiplyScalar(speed);
    }
    flying=mix(flying,raise*speed*.73,1-Math.exp(-10*dt));
    pos.z+=flying*dt;
    velocity.lerp(aim,1.-Math.exp(-9.6*dt));
    pos.addScaledVector(velocity,dt);
    pos.x=clamp(pos.x,-693,693);pos.y=clamp(pos.y,-457,740);
    const ground=land.ground(pos.x,pos.y);
    eye=pos.z=clamp(pos.z,ground+5.1,555.);
    if(fw || rt || raise || route || velocity.length()>4 || Math.abs(heading-yaw)>.003)camera.userData.seeking=true;
    if(camera.userData.seeking){
      let d=6;
      for(;d<735;d+=2.5+d*.031){
        const along=vec().copy(pos).addScaledVector(front,d);
        if(along.z<land.ground(along.x,along.y)+.61)break;
      }
      let hit=d;
      for(const point of land.targets){
        const ray=vec().copy(point).sub(pos);
        const along=front.dot(ray);
        if(along>2&&ray.addScaledVector(front,-along).length()<point.radius)hit=Math.min(hit,along);
      }
      focal=mix(focal,hit,1-Math.exp(-dt*6));camera.userData.focus=focal;
    }
    camera.lookAt(aim.copy(pos).add(front));
    const fov=clamp(Math.max(baseFov,Math.atan(Math.tan(baseFov*Math.PI/360)*1.35/camera.aspect)*360/Math.PI)/zoom,11,112);
    camera.fov=mix(camera.fov,fov,smoothing);
    camera.updateProjectionMatrix();camera.updateMatrixWorld();
    return front;
  }
  return update;
}
