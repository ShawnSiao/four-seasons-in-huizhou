#version 430
in vec2 uv;
flat in vec4 rnd;
flat in float age;
flat in float blur;
uniform int kind;
uniform int shot;
uniform vec4 atmos;
out vec4 col;
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
void main(){
    float a=age;
    vec2 q=uv;
    float alpha=0.;
    vec3 c=vec3(.98,.986,1.);
    if(kind==3){
        q=rot(.21*sin(a*.22))*q;
        float glide=smoothstep(-.48,.3,cos(a*.32));
        float x=abs(q.x);
        float bend=.46*mix(-.25,sin(a),glide)*x+.48*pow(x-.45,2.)-.12;
        float width=.072+.052*sin(x*3.14);
        alpha=(1.-smoothstep(width*.56,width,abs(q.y-bend)))*(1.-smoothstep(.48,.84,x));
        alpha=max(alpha,1.-smoothstep(.086,.127,length(q*vec2(1.75,.48)+vec2(0.,.058))));
        c=shot==1||shot==15?vec3(.14,.15,.17):vec3(.986,.96,.87);
        alpha*=.82;
    }else if(kind==4){
        float r=abs(q.x-.59*q.y);
        alpha=(1.-smoothstep(.02,.18,r))*(1.-smoothstep(.0,1.,abs(q.y)))*(.14+.19*rnd.z);
    }else{
        if(kind==1){
            q=rot(a*1.77)*q;
            q.x/=.19+.69*abs(sin(a*1.45));
            q.y*=1.21;
            q.x*=1.31+.5*q.y;
            if(shot==2)c=mix(vec3(1.,.81,.79),vec3(1.,.968,.94),rnd.y);
            else c=mix(vec3(.63,.148,.019),vec3(1.,.66,.08),.5+.5*sin(a*1.6));
        }
        if(kind==0)q.y*=.77;
        float r=length(q);
        alpha=(1.-smoothstep(.31-.29*blur,.82,r))*(.57+.39*rnd.z)*(1.-.72*blur)*atmos.w;
        if(kind==2){alpha*=.5+.43*sin(a*2.);c=vec3(1.,.87,.54);}
    }
    col=vec4(c,alpha);
}
