layout(location=0) in vec3 aPos;
layout(location=1) in vec3 aNormal;
layout(location=2) in vec4 aInk;
layout(location=3) in vec2 tex;
layout(location=4) in vec4 rowA;
layout(location=5) in vec4 rowB;
layout(location=6) in vec4 rowC;
out vec3 world,normal,local,paint;
out vec2 uv;
flat out int tag;
void main(){
 mat3 r=transpose(mat3(rowA.xyz,rowB.xyz,rowC.xyz));
 vec3 origin=vec3(rowA.w,rowB.w,rowC.w);
 world=r*aPos+origin;
 normal=r*aNormal;local=aPos;paint=pow(aInk.rgb,vec3(2.2));uv=tex;
 tag=int(aInk.a*255.+.5);
 if(tag==18){
  float phase=float(gl_VertexID/20)*.75218;
  world+=vec3(11.*sin(t*.52+phase)+6.*cos(t*1.39),13.*cos(t*.381+phase),16.*sin(t*.79+phase)+2.1*sin(t*1.7+phase));
 }
 if(tag==12||tag==13||tag==14){
  float sway=min(1.,length(local)*.0033);
  vec2 wind=vec2(sin(1.61*t+world.y*.024),sin(.93*t+world.x*.017));
  world.xy+=wind*sway*sway*(3.6+8.*rain());
 }
 gl_Position=clip*vec4(world,1.);
}
