#version 430
uniform sampler2D take, titles, noiseT;
uniform float t, u, time;
uniform int shot;
in vec2 uv;
out vec4 printPixel;
#define S(a,b,v) smoothstep(a,b,v)
float mistN(vec2 x){return textureLod(noiseT,(x+.5)/512.,0.).r;}
float wisp(vec2 p){
    float r=.0;
    for(int k=0;k<5;k++){
        r+=mistN(p)*exp2(-float(k)-1.);
        p=mat2(1.64,1.3,-1.3,1.64)*p+vec2(22.,7.);
    }
    return r;
}
void main(){
    vec3 c=textureLod(take,uv,0.).rgb;
    vec3 diff=c-textureLod(take,uv,1.6).rgb;
    // Adapt local contrast to image scale. Keep snow whites and fine roof lines soft.
    float low=dot(c,vec3(.23,.68,.09));
    float headroom=S(.025,.19,low)*(1.-S(.73,.967,low));
    c+=clamp(diff*(.075+.11*headroom),-.018,.018);
    vec3 wide=textureLod(take,uv,4.9).rgb;
    vec3 bloom=max(wide-.59,0.)*(1.-c);
    c+=bloom*vec3(.132,.105,.079);
    vec3 warm=textureLod(take,uv,3.15).rgb;
    if(shot==18||shot==19||shot==20||shot==26){
        vec3 bounce=vec3(.215,.087,.019)*max(.0,wide.r-wide.b-.123)
                   +vec3(.072,.039,.01)*max(.0,warm.r-.47);
        c+=bounce*(1.-c);
    }
    vec2 axis=uv-.5;
    float luma=dot(c,vec3(.23,.68,.09));
    float sat=(shot==3||shot==4||shot==8||shot==13)?.892:.955;
    c=mix(vec3(luma),c,sat);
    float noon=S(.55,1.,luma);
    if(shot==3||shot==4||shot==6||shot==8){
        float chlorophyll=S(.05,.37,c.g-c.b)*(1.-S(.0,.23,c.r-c.g));
        c+=vec3(-.032,-.013,.038)*chlorophyll;
    }
    // Roll off whites without flattening the weathered, lime-washed walls.
    c-=max(c-.77,vec3(.0))*noon*.154;
    if (shot==1||shot==11||shot==15||shot==16||shot==24){
        c+=(c-wide)*.064*headroom;
    }
    if(shot==15)c+=vec3(-.011,.0,.012)*S(1.72,3.25,t);
    if(shot==16||shot==17)c+=vec3(.012,.01,.004)*noon;
    c=mix(c,vec3(.052,.091,.145),.126*(1.-S(.06,.55,luma)));
    c=clamp(c,0.,1.);
    c*=1.-dot(axis,axis)*.24;
    if(shot==1||shot==6||shot==11||shot==16||shot==20){
        bool end=shot==20;
        float start=end?.02:.19, finish=end?3.20:2.82;
        vec2 p=uv-vec2(0.,.012*pow(1.-S(start,start+.82,t),2.));
        vec2 title=textureLod(titles,p,0.).rg;
        float x=end?(uv.x-.29)*2.4:(uv.x-.083)*3.7;
        float fade=S(.0,.49,t-start-clamp(x,0.,1.)*.28)*(1.-S(finish,finish+.54,t));
        float shade=end?exp(-dot(axis*vec2(3.35,4.2)+vec2(0.,.54),axis*vec2(3.35,4.2)+vec2(0.,.54))):exp(-dot((uv-vec2(.214,.76))*vec2(5.,5.9),(uv-vec2(.214,.76))*vec2(5.,5.9)));
        c*=1.-shade*fade*(end?.28:.49);
        float shadow=textureLod(titles,p-vec2(.0007,.002),2.4).r;
        c*=1.-shadow*.69*fade;
        c=mix(c,vec3(.755,.131,.081),title.g*fade);
        c=mix(c,vec3(1.,.976,.902),title.r*fade);
    }
    if(abs(time-45.)<1.05) {
       // Crossing a moving cloud at the ridge. Amber in the west, icy-blue in the east.
       float dt=time-45.;
       vec2 q=uv*vec2(2.6,4.2)+vec2(.89*dt,.26*dt);
       float m=wisp(q+vec2(.9,.64)*wisp(q*1.8-.24*dt));
       float v=abs(dt)*1.65+.16*abs(uv.y-.5)-.59*(m-.5)+.25*dt*(uv.x-.5);
       float air=1.-S(-.22,1.18,v);
       vec3 cloud=mix(vec3(.98,.89,.844),vec3(.78,.846,.95),S(-.39,.23,dt));
       c=mix(c,cloud*(.775+.239*m),mix(.874*air,1.,1.-S(.021,.164,abs(dt))));
    }
    if(shot==19){
        float aura=S(.08,.49,wide.r-wide.b);
        c+=vec3(.12,.045,.007)*aura*(1.-c);
    }
    float grain=textureLod(noiseT,(gl_FragCoord.xy+floor(3367.*time))/512.,0.).g-.5;
    c+=grain*(.006+.004*headroom);
    c*=1.-S(59.34,59.966,time);
    printPixel=vec4(c,1.);
}
