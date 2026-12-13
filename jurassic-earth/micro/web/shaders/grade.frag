in vec2 st;
out vec4 frag;
uniform vec2 res;
uniform float focus,iris,yScale,exposure;
uniform sampler2D plate,depths;
float zAt(vec2 uv){
 float a=texture(depths,uv).r;
 return .5/(1.-a*(1.-.5/6800.));
}
vec3 tone(vec3 c){
 c=max(c,vec3(0.));
 float l=dot(c,vec3(.2126,.7152,.0722));
 c=mix(c,vec3(l),.047);
 c=c*(2.38*c+.021)/(c*(2.16*c+.633)+.192);
 c=mix(c,vec3(dot(c,vec3(.2126,.7152,.0722))),.057);
 c=pow(clamp(c,0.,1.),vec3(.468));
 return c;
}
vec3 blurred(float z,float noise){
 vec3 center=texture(plate,st).rgb;
 vec3 value=center;
 float m=1.;
 float c=clamp(1.-focus/z,-1.3,1.);
 float size=abs(c)*iris*res.x;
 float nearPixel=min(1.,.8*focus/z);
 float radius=clamp(size,.66,.04*res.x);
 float lod=clamp(log2(max(.1,radius))-.5*log2(float(STEPS))+.55,0.,4.5);
 vec2 rot=vec2(cos(noise),sin(noise));
 float ao=0.;
 for(int j=0;j<STEPS;j++){
    float l=sqrt((.43+float(j))/float(STEPS));
    vec2 p=st+rot*radius*l/res;
    float Z=zAt(p);
    float r=clamp(1.-focus/Z,-1.3,1.);
    float w=smoothstep(.0,.15,abs(r)-abs(c)*l+.142);
    if(r<c-.058)w*=.018+.21*smoothstep(.2,.95,-r);
    vec3 col=textureLod(plate,p,lod).rgb;
    w*=1.+smoothstep(.49,1.66,dot(col,vec3(.22,.63,.15)))*.74;
    value+=w*col;
    m+=w;
    if(j<9){
      float k=float(j)+.3;
      float dz=(z-zAt(st+rot*(.39+k*.151)*min(19.,4.5/yScale*55./z)/res));
      ao+=smoothstep(.003,.019,dz/max(10.,z))*(1.-smoothstep(.024,.074,dz/max(10.,z)));
    }
    rot=mat2(-.7373688,.6754903,-.6754903,-.7373688)*rot;
 }
 return value/m*(1.-ao*.048*nearPixel);
}
void main(){
 float z=zAt(st);
 vec2 p=st*2.-1.;
 vec4 curve=invClip*vec4(p,.99,1.);
 vec3 ray=normalize(curve.xyz/curve.w-observer);
 float r=hash2(gl_FragCoord.xy);
 vec3 c=blurred(z,r*2.5);
 float h=sat(dot(ray,sun));
 float shaft=0.;
 float len=min(z,571.);
 for(int i=0;i<9;i++){
    vec3 at=observer+ray*len*(float(i)+r)/9.;
    vec3 q=(sunClip*vec4(at,1.)).xyz*.5+.5;
    if(min(min(q.x,q.y),q.z)>.0&&max(max(q.x,q.y),q.z)<1.)
       shaft+=texture(lightmap,q);
 }
 c+=sunlit()*(shaft*len*.000011)*(.13+pow(h,6.));
 float shower=rain();
 for(int i=0;i<3;i++){
    float k=float(i);
    vec2 tc=(st*vec2(res.x/res.y,1.)-vec2(st.y*.17,0.))*(1.+k*.41);
    if(shower>.0){
        vec2 uv=(tc+vec2(.0,t*(.83+.12*k)))*vec2(47.,3.22);
        uv.y+=hash(floor(uv.x)+29.*k);
        float g=hash2(floor(uv));
        vec2 dist=(fract(uv)-.5)*vec2(17.+k*8.,7.);
        c+=skylit()*.88*shower*smoothstep(.43,1.,g)*exp(-dot(dist,dist))*(.18+.62*smoothstep(11.,77.,z));
    }
 }
 float side=dot(p,p)*.52;
 if(mode<.1||mode>4.5){
   c*=1.-.298*side-.055*side*side;
   c*=mix(vec3(.978,1.,1.04),vec3(1.054,1.011,.937),sat(c.g));
 }
 frag=vec4(tone(c*exposure*(.94+.55*night()))+(r-.5)*.008,1.);
}
