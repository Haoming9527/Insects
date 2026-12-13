in vec2 st;out vec4 frag;
void main(){
 vec4 p=invClip*vec4(2.*st-1.,.97,1.);
 frag=vec4(sky(normalize(p.xyz/p.w-observer)),1.);
}
