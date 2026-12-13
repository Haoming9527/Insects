in vec3 world,normal,local,paint;
in vec2 uv;
flat in int tag;
out vec4 frag;
uniform sampler2D back;
uniform vec2 res;
vec3 wobble(vec3 v,vec3 n,vec3 q){
 vec3 tangent=cross(vec3(.34,.64,.49),n);
 return n+q.x*tangent+q.y*cross(tangent,n)+q.z*v;
}
vec3 shell(vec3 albedo,vec3 n,vec3 v,float detail,float nv){
 float spectral=clamp(.12+.78*nv+.29*(detail-.48)+.191*sin(local.x*.31),0.,1.);
 vec3 a=mix(vec3(.043,.125,.24),vec3(.019,.30,.228),smoothstep(.02,.54,spectral));
 a=mix(a,vec3(.195,.353,.044),smoothstep(.544,.89,spectral));
 a=mix(a,vec3(.68,.30,.067),smoothstep(.84,1.03,spectral));
 return a;
}
void main(){
 if(passKind>.5 && world.z<0.)discard;
 vec3 delta=observer-world;float dist=length(delta);
 vec3 v=delta/dist;
 vec3 n=normalize(normal);if(dot(n,v)<0.)n=-n;
 vec3 v0=n;float nv=sat(dot(n,v));
 vec3 col=paint;
 float opacity=1.,spec=.04,rough=.44,scatter=.0,metal=.0,coat=.0,ao=1.;
 vec2 q=local.xy+local.z*vec2(.53,.86);
 vec4 a=texture(spores,q*.034);
 vec4 b=texture(spores,q*.138);
 vec4 fine=texture(spores,q*.0117);
 float mott=.61*a.r+.23*a.b+.16*fine.a;
 float wet=smoothstep(76.,81.,t)*(1.-smoothstep(88.,108.,t));
 float stipple=a.g-.5;
 float smoothness=.02;
 if(tag==18){frag=vec4((skylit()*.52+sunlit()*.96)*(.4+.6*nv),1.);return;}
 if(tag==1){
   ao=.3+.7*clamp(paint.g/.19,0.,1.);
   col=shell(col,n,v,mott,nv)*ao;
   vec2 beetleUV=vec2(local.x,atan(local.y,local.z-3.31)*4.1);
   vec4 plate=texture(spores,beetleUV*.23);
   vec4 fineG=texture(spores,beetleUV*.083);
   float wells=smoothstep(.64,.76,plate.b*.71+fineG.r*.29);
   float scratches=1.-smoothstep(.11,.16,fineG.a*.76+plate.g*.24);
   col*=.44+.64*plate.r+.34*plate.g+.22*fineG.a;
   col*=1.-wells*.67;
   col+=scratches*.075;
   n=normalize(wobble(v,n,vec3((plate.gb-.5)*.17*(1.+wells*2.),0.)));
   col*=.67+.58*a.b+.4*stipple;
   spec=.215;metal=.68;rough=.189+.19*b.r;coat=.24;smoothness=.134;
 }else if(tag==3||tag==9){
   vec3 z=tag==9?vec3((local.x-1.05)/4.48,(abs(local.y)-3.564)/4.297,(local.z-1.95)/4.73):
     vec3((local.x-6.525)/1.429,(abs(local.y)-2.285)/.995,(local.z-3.681)/1.362);
   z=normalize(z);
   vec2 g=vec2(atan(z.x,z.y),asin(z.z))*(tag==9?51.:32.);
   float w=1.-smoothstep(.23,1.3,fwidth(g.y));
   vec2 p=vec2(g.x+.5*mod(floor(g.y*1.154),2.),g.y*1.154);
   vec2 cell=fract(p)-.5;
   float lens=1.-smoothstep(.27,.51,length(cell));
   if(tag==9){
     col=mix(vec3(.012,.018,.017),vec3(.095,.24,.15),sat(.6-.56*z.z+.18*a.r));
     col=mix(col,vec3(.234,.092,.032),smoothstep(.21,.86,z.z+.28*(a.r-.5)));
     col*=.52+.51*smoothstep(.0,.37,length(z.xy-vec2(.77,.56)));
   }
   col*=1.+w*(.61*lens+.43*hash2(floor(p))-.61);
   n=normalize(wobble(v,n,vec3(cell*w*.35,0.)));
   rough=.174;coat=.72;spec=.079;ao=.36+.64*clamp(paint.r/(tag==9?.013:.0048),0.,1.);col*=ao;
 }else if(tag==2||tag==4||tag==8||tag==17){
   vec4 creases=texture(spores,q*.209+fine.ba*.005);
   float relief=creases.b*.43+creases.g*.25+creases.r*.32;
   col*=.31+.59*mott+.29*stipple+.68*relief;
   float scars=smoothstep(.705,.81,relief+.024*a.g);
   col*=1.-.65*scars;
   n=normalize(wobble(v,n,vec3((creases.gb-.5)*(.23+.62*scars),0.)));
   if(tag==2)col*=.84;
   smoothness=.171;metal=.148;rough=.227+.21*relief;coat=.16;
   if(tag==8){rough=.23;metal=.35;}
 }else if(tag==5||tag==6){
    vec4 wing=tag==5?texture(oc0,uv):texture(oc1,uv);
    col=pow(wing.rgb,vec3(2.17));
    col*=1.-.4*wing.a;
    scatter=.93;rough=.45;spec=.026;smoothness=.142;coat=.154;
 }else if(tag==7){
    vec4 E=texture(cells,uv);
    vec3 R=reflect(-v,n);
    float ir=sin(18.*nv+5.*a.r+12.*uv.x+23.*uv.y);
    col=mix(vec3(.145,.214,.238),vec3(.44,.207,.041),clamp(E.g*1.3,0.,1.));
    col*=vec3(1.07-.19*ir,1.+.43*ir,1.+.26*cos(4.*ir));
    col=mix(col,vec3(.057,.028,.011),E.r);
    opacity=sat(.124+E.g*.39+.72*E.r+.17*(1.-nv));
    spec=.188;rough=.192;coat=.57;scatter=.41;
 }else if(tag==10){
    vec2 h=vec2(local.x*.013,(local.y+.83*local.z)*.019);
    vec4 l=texture(spores,h*.32+.008*a.br);
    vec4 raw=texture(spores,h*2.16+vec2(.16,.21)*l.r);
    float stria=.44*l.a+.26*raw.a+.17*a.a+.13*raw.b;
    float cracks=smoothstep(.16,.44,stria);
    col*=.19+.48*cracks+.79*smoothstep(.36,.88,stria);
    col=mix(col,vec3(.058,.082,.018),smoothstep(.584,.81,mott+.17*raw.r)*.81);
    col*=.36+.69*a.b+.46*raw.b+.33*stipple;
    n=normalize(n+vec3(.091*(a.b-.5),.67*(raw.a-.5),.42*(a.g-.5)));
    vec4 grain=texture(spores,vec2(local.x*.039,local.y*.25+.096*local.z)+.024*l.rb);
    float trough=smoothstep(.038,.28,grain.r+.46*(raw.a-.5));
    float ridge=smoothstep(.5,.76,grain.b);
    col*=.14+.56*trough+.29*ridge+.49*grain.g;
    col+=vec3(.043,.025,.009)*smoothstep(.68,.81,grain.r*.41+grain.b*.59);
    n=normalize(n+vec3(.14*(grain.g-.5),.8*(grain.r-.5),.33*(grain.b-.5)));
    rough=.52+.23*grain.b;ao=.72+.28*cracks;smoothness=.41;
 }else if(tag==11){
    col*=.48+a.b*.86+.3*a.r;smoothness=.56;rough=.69;
 }else if(tag==12||tag==13){
    float d=texture(spores,world.xy*.0026+world.z*.0006).r;
    float ny=.54*fine.g+.46*a.a;
    float tissue=sin(4.32*local.x+1.25*local.y+local.z+.65*fine.r);
    col*=.46+.39*d+.61*ny+.35*mott+.19*stipple+.074*tissue;
    col*=vec3(1.06,.96,.76);
    col=mix(col,vec3(.16,.064,.013),smoothstep(.69,.835,a.b*.54+fine.r*.46)*.65);
    scatter=tag==12?.87:.36;rough=.473;spec=.033;
    ao=mix(.36,1.,smoothstep(-.3,12.,local.z));
    smoothness=.19;
 }else if(tag==14){
    vec3 r=reflect(-v,n);
    float mir=pow(sat(1.-nv),3.);
    vec3 env=sky(r)*(.39+.64*texture(spores,r.xy*.7).r);
    vec3 caustic=sunlit()*pow(sat(dot(normalize(v-sun*.76),n)),12.)*.33;
    vec3 probe=refract(-v,n,.751);
    vec3 through=normalize(2.25*probe+v*1.14-n*.39);
    float h=through.z+.17;
    vec2 uu=vec2(atan(through.x,through.y),h);
    vec4 forest=texture(spores,uu*.44);
    float silhouette=smoothstep(.2,.77,forest.r*.8+forest.b*.35+h*.55);
    vec3 glow=mix(vec3(.016,.046,.005),sky(through)*.63,silhouette);
    vec3 wood=mix(vec3(.023,.01,.003),vec3(.19,.066,.015),forest.a);
    vec3 jewel=mix(wood,glow,smoothstep(-.17,.19,h))*.68;
    col=mix(jewel,env,mir*.7+smoothstep(-.1,1.,r.z)*.3)+caustic;
    rough=.091;spec=.081;coat=.21;
 }else if(tag==15){
    vec2 flow=world.xy*.004;
    vec2 sh=texture(spores,flow-vec2(.019,.027)*t).rb-.5;
    vec2 ed=texture(spores,flow*.34+vec2(.017,-.016)*t).rg-.5;
    vec2 wave=sh*.071+ed*.024;
    float rings=0.;
    for(int j=0;j<8;j++){
       float x=float(j);
       float f=fract(t*1.45+x*.125);
       vec2 c=vec2(-174.+x*48.,198.+93.*cos(x*51.+7.));
       vec2 p=world.xy-c;float q=length(p)-f*84.;
       vec2 hit=normalize(p)*cos(.868*q)*exp(-abs(q)*.156)*(.75-f*.56);
       wave+=hit*rain()*.21;rings+=length(hit);
    }
    n=normalize(vec3(wave,1.));
    vec4 pp=refClip*vec4(world,1.);
    vec2 fp=.5+.5*pp.xy/pp.w+wave;
    vec3 reflection=texture(back,clamp(fp,.001,.999)).rgb;
    vec3 layer=mix(vec3(.029,.071,.046),vec3(.061,.137,.121),.43+.49*ed.x)*skylit();
    float F=.135+.83*pow(1.-sat(dot(n,v)),3.6);
    col=mix(layer,reflection,F)+sunlit()*pow(sat(dot(reflect(-v,n),sun)),1342.)*3.;
    col+=skylit()*.2*rings*rain();
    frag=vec4(col,1.);return;
 }
 n=normalize(wobble(v,n,vec3((a.gb-.5)*smoothness,.0)));
 float nl=dot(n,sun);
 vec3 h=normalize(v+sun);
 float leaf=clamp(scatter,0.,1.);
 float light=shade(world+v0*(.064+.13*(1.-abs(nl))));
 light=mix(light,light*.43+.18,rain());
 float canopy=texture(spores,(world.xy-sun.xy*world.z)*.0013+t*.00053).r;
 float sunGap=smoothstep(.17,.51,canopy);
 light*=.38+.62*sunGap;
 rough*=1.-wet*.29;
 col*=1.-wet*.22;
 float a2=pow(rough,4.);
 float nh=sat(dot(n,h));float D=a2/max(.0000003,3.141593*sq(nh*nh*(a2-1.)+1.));
 float vh=sat(dot(v,h));
 float f=spec+(1.-spec)*pow(1.-vh,5.);
 vec3 gloss=mix(vec3(f),col*1.15,metal);
 float visibility=.25/max(.097,(nv*.79+.21)*(sat(nl)*.79+.21));
 vec3 reflected=reflect(-v,n);
 vec2 skyUV=vec2(atan(reflected.x,reflected.y),reflected.z);
 float occ=texture(spores,skyUV*.53+world.xy*.00033).r;
 float card=smoothstep(.11,.76,reflected.z)*(.37+1.3*occ);
 float fill=smoothstep(.32,.75,reflected.z)*smoothstep(.35,.73,occ);
 card+=fill*2.31;
 card+=1.6*smoothstep(.80,.94,dot(reflected,normalize(vec3(.54,-.51,.72))));
 float fresnel=.037+.841*pow(1.-nv,4.);
 float sheen=pow(sat(dot(reflected,normalize(vec3(-.54,-.33,.63)))),16.);
 vec3 env=skylit()*(card+.31+sheen*2.14);
 vec3 film=env*(gloss+coat*vec3(fresnel))*(1.-rough*.81);
 float tr=sat(-nl+.29)*(.33+1.46*pow(sat(dot(-v,sun)),3.4))*leaf;
 vec3 amb=skylit()*mix(vec3(.23,.149,.073),vec3(.93,1.,.98),sat(.5+n.z*.5));
 amb+=vec3(.073,.062,.013)*(1.-night());
 float wraps=sat(nl*.91+.09);
 vec3 c=col*((amb*(.61+.39*light))*ao+sunlit()*(wraps+tr)*light)*(1.-metal*.4);
 c+=film*ao+gloss*min(23.,D*visibility)*sat(nl)*sunlit()*light;
 if(tag==9||tag==3)c+=skylit()*.4*pow(sat(dot(reflected,normalize(vec3(-.31,-.25,.83)))),148.);
 if(tag==7)c+=env*vec3(.11,.17,.2);
 if(tag==14)c+=col*.61+vec3(1.,.96,.78)*pow(sat(dot(n,normalize(v+vec3(-.61,-.1,.95)))),275.)*2.;
 float haze=1.-exp(-max(dist-111.,0.)*(.00041+.00053*rain())*(.8+.3*mott));
 c=mix(c,mist(-v),haze*(tag==16?.14:1.));
 if(mode>.5 && mode<1.5)c=(.34+sat(nl)*.41)*vec3(.89,.72,.48)*light+vec3(.09);
 if(mode>1.5 && mode<2.5)c=.12+.74*v0;
 if(mode>2.5 && mode<3.5)c=col;
 frag=vec4(c,opacity);
}
