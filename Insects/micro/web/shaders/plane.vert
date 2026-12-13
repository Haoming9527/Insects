out vec2 st;
void main(){
 st=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
 gl_Position=vec4(st*2.-1.,0.,1.);
}
