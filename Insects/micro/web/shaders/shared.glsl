uniform mat4 clip,sunClip,invClip,refClip;
uniform vec3 observer,sun;
uniform float t,passKind,mode;
uniform sampler2D spores,oc0,oc1,cells;
uniform highp sampler2DShadow lightmap;
float sat(float a){return clamp(a,0.,1.);}
float sq(float x){return x*x;}
float hash(float x){return fract(sin(x*126.1+7.64)*54741.5);}
float hash2(vec2 p){return fract(52.982*fract(dot(p,vec2(.06711056,.00583715))));}
float rain(){return smoothstep(74.,80.,t)*(1.-smoothstep(84.,89.,t));}
float gold(){return max((1.-smoothstep(3.,26.,t)),smoothstep(85.,96.,t)*(1.-smoothstep(100.,106.,t)));}
float night(){return smoothstep(98.,109.,t);}
vec3 sunlit(){
 vec3 c=mix(vec3(3.02,2.48,1.65),vec3(4.6,2.01,.59),gold());
 c=mix(c,vec3(.51,.58,.67),rain());
 return mix(c,vec3(.14,.37,.68),night());
}
vec3 skylit(){return mix(mix(vec3(.48,.59,.67),vec3(.48,.49,.50),gold()),vec3(.059,.12,.21),night());}
vec3 mist(vec3 v){
 float q=pow(max(0.,dot(v,sun)),7.);
 return skylit()*.53+sunlit()*(.036+q*.41);
}
vec3 sky(vec3 v) {
 float g=max(0.,dot(v,sun));
 vec2 id=v.xy/max(.1,.28+v.z);
 float f=texture(spores,id*.18+t*.00073).r;
 vec3 fade=mix(vec3(1.,.85,.65),vec3(.45,.68,.92),sat(v.z*1.81));
 vec3 c=mix(fade,vec3(.039,.105,.184),night())*(.69+.5*f);
 c+=sunlit()*( .18*pow(g,5.)+.67*pow(g,60.)+7.*pow(g,870.)+21.*smoothstep(.99960,.99981,g));
 return c*mix(1.,.67,gold());
}
float shade(vec3 p){
 vec3 q=(sunClip*vec4(p,1.)).xyz*.5+.5;
 vec3 bounds=.5-abs(q-.5);
 float a=smoothstep(.0,.07,min(bounds.x,min(bounds.y,bounds.z)));
 if(a<.001)return .81;
 vec2 stepper=1./vec2(textureSize(lightmap,0));
 q.z-=.000062;
 float v=texture(lightmap,q);
 vec3 z=vec3(stepper*vec2(.29,1.03),0.);
 v+=texture(lightmap,q+z)+texture(lightmap,q-z);
 z=vec3(z.y,-z.x,0.);
 v+=texture(lightmap,q+z)+texture(lightmap,q-z);
 return mix(.81,v*.2,a);
}
