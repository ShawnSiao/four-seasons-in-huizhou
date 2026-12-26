#version 430
uniform int kind;
uniform int shot;
uniform float t;
uniform float u;
uniform vec4 atmos;
in vec4 seed;
out vec2 uv;
flat out vec4 rnd;
flat out float age;
flat out float blur;
const vec2 corners[4]=vec2[4](vec2(-1.,1.),vec2(1.,1.),vec2(-1.,-1.),vec2(1.,-1.));
void main(){
    rnd=seed;
    float a=seed.w*6.283+t*1.86;
    age=a;
    uv=corners[gl_VertexID];
    float d=.16+.84*pow(seed.z,2.);
    vec2 p;
    vec2 diam;
    blur=.0;
    if(kind==3){
        // Egrets above the tree line. Each bird has its own wing frequency and glide period.
        float x=seed.x;
        float y=seed.y;
        age=seed.z*6.28+t*(11.+seed.w*2.9);
        p=vec2(atmos.x+atmos.z*u+(x-.5)*.28,atmos.y+.32*abs(x-.4)+(y-.5)*.115-.098*u+.007*cos(t*3.+x));
        diam=vec2(.011)*(.6+seed.w)*atmos.w;
    }else{
        p=vec2(seed.x,seed.y)+t*vec2(atmos.x,atmos.y)*d;
        p.x+=d*(.035*sin(a)+.021*cos(3.3*seed.x+1.3*t));
        p.y+=.012*d*sin(a*1.5);
        p=fract(p)*1.26-.13;
        blur=smoothstep(.76,1.,d);
        diam=vec2(atmos.z*(.45+d*1.65)*(1.+1.9*blur));
        if(kind==4){
            p=fract(seed.xy+vec2(.11,1.32)*t*(.65+d))*1.2-.1;
            diam=vec2(.0035,.04)*(.38+d);
        }
    }
    gl_Position=vec4((p+diam*uv*vec2(1.,1.7777778))*2.-1.,.0,1.);
}
