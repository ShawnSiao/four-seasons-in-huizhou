#version 430
uniform sampler2D alley;
uniform float u;
in vec2 uv;
out vec4 rgba;
void main(){
   vec2 p=vec2(.47+.07*u,.47)+(uv-.5)*.93;
   vec3 c=textureLod(alley,p,3.2).rgb;
   rgba=vec4(c*vec3(.80,.72,.68),1.);
}
