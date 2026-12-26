#version 430
in vec2 st;
out vec2 uv;
out float near;
uniform sampler2D depthTex;
uniform vec4 lens;
uniform vec2 offset;
uniform int shot;
uniform float t, u;
mat2 spin(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
void main(){
    uv=st;
    float d=textureLod(depthTex,st,0.).r;
    if(shot>20)d=.5;
    if(shot==6)d=.385+.31*smoothstep(.61,1.,st.y)-.13*smoothstep(.78,1.,st.x);
    if(shot==1||shot==11||shot==15||shot==16||shot==20||shot==5){
        // Fit valley and ridge planes to the skyline. Keep the lower canopy rigid.
        d=mix(.085+.78*smoothstep(.25,1.14,st.y),textureLod(depthTex,st,4.4).r,.346);
        if(shot==1||shot==11){
            d=mix(d,.39,.56*smoothstep(.34,.57,st.x));
            d=mix(d,.29+.47*st.y,(1.-smoothstep(.26,.49,st.x))*smoothstep(.22,.49,st.y));
        }
    }
    if(shot==13)d=.092+.78*(1.-smoothstep(.0,.73,st.x-.21*st.y));
    if(shot==18)d=.045+.76*smoothstep(.03,.69,abs(st.x-.361));
    if(shot==7)d=.91-.67*st.x;
    if(shot==8)d=mix(d,.25,.5);
    if(shot==4)d=st.y*.7+st.x*.18;
    if(shot==2||shot==12||shot==14||shot==17)d=mix(textureLod(depthTex,st,3.98).r,.51,.72);
    near=d;
    // One world unit is the width of a 36mm frame at the reference distance.
    vec3 pos=vec3(st.x-.5,(st.y-.5)*.5625,1.)/(.39+d);
    if(shot==19){
        // Fish lantern. Ribs round out its flank, fins trail the bamboo frame.
        vec2 rel=st-vec2(.53,.54);
        float body=sqrt(max(0.,1.-dot(rel*vec2(3.55,5.8),rel*vec2(3.55,5.8))));
        pos=vec3(rel*vec2(1.,.5625),1.012-.082*body);
        // Extrude the lantern support through bottom of frame.
        if(st.y>.830 && abs(st.x-.52)<.014){
            pos.y+=(st.y-.83)*4.5;
            pos.x-=(st.y-.83)*.26;
        }
        float tail=smoothstep(.805,.995,st.x);
        pos.y+=.011*tail*sin(t*4.1-13.*st.x);
        pos.z+=.031*tail*sin(t*4.1-13.*st.x+.8);
        pos.z-=1.;
        pos.xz=spin(.146*sin(2.2*t)-.047)*pos.xz;
        pos.xy=spin(.031*sin(3.15*t)-.026)*pos.xy;
        pos+=vec3(.132-.26*u,.019*cos(3.05*t+.5)-.004,1.174-.15*u);
    }else if(shot==8){
        pos.xy+=.00085*vec2(sin(3.5*st.y+t*2.7),sin(t*2.1+4.*st.x))*(1.-d);
    }
    vec3 P=pos-vec3(offset,lens.z);
    vec2 screen=spin(lens.w)*P.xy;
    gl_Position=vec4(2.*screen*vec2(1.,1.7777778)*lens.x+vec2(0.,lens.y)*P.z,.4*P.z-.46,P.z);
}
