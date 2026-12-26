#version 430
in vec2 uv;
in float near;
out vec4 rgba;
uniform sampler2D plate, noiseT, shape;
uniform int shot;
uniform float t,u;
#define S(a,b,v) smoothstep(a,b,v)
#define sat(x) clamp(x,0.,1.)
float n(vec2 p){return textureLod(noiseT,(p+.5)/512.,0.).r;}
float vapour(vec2 p){
    return .5*n(p)+.26*n(p*2.07)+.15*n(p*4.31)+.09*n(p*8.75);
}
vec3 clouds(vec3 base,vec2 p,vec3 light,float height,float strength){
    float v=0.;
    for(int k=0;k<4;k++){
        float h=float(k);
        vec2 q=(p-.5)*vec2(4.6,13.)*(1.+h*.27)+vec2(11.7*h-t*(.127+.10*h),h*5.+.066*t);
        float x=vapour(q+vapour(q*.8+t*.08));
        float column=exp(-pow(abs(p.y-height+.026*sin(5.5*p.x+h))*4.7,2.));
        v+=(1.-v)*S(.32,.82,x)*column*.52;
    }
    return mix(base,light,strength*v*(1.-S(.14,.49,near))*(shot==1?(1.-.89*S(.36,.65,p.x)*S(.2,.4,p.y)):1.));
}
vec3 water(vec2 p,vec3 base,float mask,float hz,float size){
    float r=max(.012,p.y-hz+.045);
    if(mask<.001)return base;
    vec2 q=vec2((p.x-.5)*10.,23.)/r;
    float a=n(q+vec2(1.4,-3.7)*t)-.5;
    float b=n(q*2.15+vec2(.5,5.7)*t)-.5;
    float c=n(q*.45-vec2(1.3,2.3)*t)-.5;
    vec2 delta=size*mask*pow(r,.73)*vec2(.007*a+.008*c,.018*a+.011*b+.018*c);
    vec3 refl=textureLod(plate,p+delta,.14).rgb;
    float sun=pow(max(a+b-.18,0.),4.)*.89;
    return mix(base,refl+vec3(.97,.92,.76)*sun*sat(.20+refl.r)*mask,mask);
}
// Micro-photography of water shedding from a roof tile, refracted through an ellipsoid.
vec3 drip(vec3 c,vec2 p,vec2 eye,float r,float age){
    float fall=max(0.,age);
    eye.y+=fall*fall*2.7;
    vec2 q=(p-eye)*vec2(1.,.5625)/(r*(.72+.28*S(-.24,.0,age)));
    q.y/=1.+.52*exp(-abs(age)*9.)+.32*fall;
    // A 1/52 s exposure stretches the falling bead along its path.
    q.y/=1.+.52*min(1.,fall*2.6);
    float d=length(q);
    if(d>1.4||age<-.3||fall>.56)return c;
    float z=sqrt(max(.0,1.-d*d));
    vec3 col=textureLod(plate,eye-vec2(.033,.052)*q*(1.+z),1.7).rgb;
    col=mix(col*.7,vec3(.8,.91,.98),.88*pow((1.-z),2.));
    col+=vec3(.9)*exp(-45.*dot(q+vec2(.45,.45),q+vec2(.45,.45)))+.58*exp(-55.*pow(abs(d-.78),2.))*S(.12,.84,q.y);
    return mix(c,col,(1.-S(.83,1.04,d))*S(-.3,-.15,age));
}
void main(){
    vec2 p=uv;
    float lod=0.;
    if(shot==2||shot==12||shot==17)lod=1.72*(1.-S(-.04,.22,u));
    if(shot==19)lod=1.24*(1.-S(0.,.14,u));
    if(shot==4)lod=.84*S(.81,.99,near);
    if(shot==7)lod=.9*(1.-S(0.,.35,u));
    vec3 c=textureLod(plate,p,lod).rgb;
    if(shot==1){
        c=clouds(c,p,vec3(1.,.95,.871),.43,.69);
        // The camera emerges above a moving bank of mist.
        float mist=S(.12,.81,vapour(p*vec2(3.2,5.4)+vec2(-.65*t,.32*t))+.27*p.y+.18*(1.-p.x)-u*1.48);
        c=mix(c,vec3(1.,.93,.83),mist*.77);
        c+=vec3(.13,.075,.02)*exp(-length((p-vec2(.02,.20))*3.))*(.75+.25*cos(t*2.));
    }
    if(shot==3||shot==4||shot==13||shot==14){
        float sun=vapour(vec2(p.x*5.+.49*t,p.y*6.-.32*t));
        c*=1.+(sun-.50)*(shot==14?.205:.134);
    }
    if(shot==5){
        float left=.05+.52*(1.-S(.376,.866,p.y));
        float right=.66+.175*sin(7.*(p.y-.48))-.03*max(p.y-.78,0.);
        float mask=S(.437,.619,p.y)*S(left,left+.04,p.x)*(1.-S(right-.06,right,p.x))*(1.-S(.04,.085,c.g-c.b)*S(.23,.31,c.g));
        mask*=S(.027,.047,length((p-vec2(.71,.67))*vec2(1.,1.7)));
        c=water(p,c,mask,.405,.49);
        c=clouds(c,p,vec3(1.,.94,.82),.24,.36);
    }
    if(shot==6){
        float mask=S(.586,.65,p.y)*(1.-S(1.304,1.43,p.x+.69*p.y));
        c=water(p,c,mask,.562,.99);
        c=clouds(c,p,vec3(.95,.96,.866),.24,.31);
    }
    if(shot==7){
        c=drip(c,p,vec2(.315,.306),.0091,t-.38);
        c=drip(c,p,vec2(.661,.476),.0069,t-.77);
        c=drip(c,p,vec2(.523,.423),.0084,t-1.39);
        c=drip(c,p,vec2(.766,.565),.0045,t-.095);
    }
    if(shot==8){
        vec2 L=(p-vec2(.624,.381))*vec2(1.,.5625);
        float m=n(vec2(atan(L.y,L.x)*9.+.68*t,t*.39));
        c+=vec3(1.,.91,.48)*(.108+.086*m)*exp(-length(L)*4.5)*(.85+.048*sin(t*2.35));
    }
    if(shot==11||shot==15||shot==16||shot==20){
        vec3 light=shot==11?vec3(.99,.92,.83):shot==15?vec3(1.,.83,.76):shot==16?vec3(.90,.93,.98):vec3(.54,.60,.75);
        c=clouds(c,p,light,shot==11?.32:.31,shot==20?.38:.47);
        if(shot==16){
            float mask=S(.62,.74,p.y)*S(.53,.64,p.x+.37*(p.y-.85))*(1.-S(.72,.77,p.x));
            c=water(p,c,mask,.54,.25);
        }
        if(shot==15)c*=vec3(1.05-.095*u,.99-.06*u,1.+.013*u);
    }
    if(shot==18||shot==20){
        float lit=S(.09,.375,c.r-c.b);
        float l=.86+.13*sin(4.1*t+n(uv*(shot==18?5.:23.))*5.)+.032*sin(t*14.);
        if(shot==20)l*=.7+.55*S(.0,.65,u+uv.x*.25);
        c*=mix(vec3(1.),vec3(l,.39+.61*l,.92),lit);
    }
    if(shot==19){
        if(texture(shape,p).r<.5) discard;
        float rim=textureLod(shape,p,1.45).r;
        if(rim<.70)c*=.86+.20*rim;
        if(p.y>.791 && abs(p.x-.52)<.014) {
            float w=.5185-.07*(p.y-.852);
            c=mix(c,mix(vec3(.39,.205,.091),vec3(.115,.048,.022),smoothstep(w-.003,w+.004,p.x)),S(.791,.89,p.y));
        }
        float source=exp(-dot((p-vec2(.543,.539))*vec2(5.7,6.3),(p-vec2(.543,.539))*vec2(5.7,6.3)));
        float flame=.024*sin(5.1*t+p.x*1.1)+.011*cos(11.7*t-.8)+.008*sin(17.3*t);
        c*=.989+flame*(.55+.58*source);
        c+=vec3(.32,.161,.036)*source*(1.-c)*(.68+.30*sin(2.58*t));
    }
    if(shot==21)c=pow(c,vec3(.90,.87,.84))*vec3(1.05,1.055,1.);
    if(shot==22){
        float petal=S(.4,.83,c.r);
        c=mix(vec3(dot(c,vec3(.27,.6,.13))),c,.83)*vec3(.976,1.,.989)+vec3(.0,.021,.012);
        c-=petal*vec3(.024,.024,.039);
    }
    if(shot==23)c=(c-.48)*1.20*vec3(.82,.94,.915)+vec3(.305,.44,.384);
    if(shot==24){
        float l=dot(c,vec3(.26,.64,.1));
        c=mix(vec3(l),c,1.11);
        c=(c-.395)*1.13+.379;
        c+=vec3(.025,.041,.052)*(1.-S(.42,.74,l));
        c+=vec3(.098,.05,.0)*S(.24,.86,l)*exp(-1.8*distance(p,vec2(.26,.23)));
        float bank=exp(-pow(abs(p.y-.14)*6.,2.))*vapour(p*vec2(5.,9.)-vec2(.18*t,.0));
        c=mix(c,vec3(.953,.931,.851),bank*.40);
        c+=vec3(.29,.153,.034)*pow(max(0.,1.-length(p-vec2(.12,.16))),3.);
        c*=vec3(.962+.069*c.r,1.,.973);
        vec2 r=p-vec2(.15,.03);
        float beams=n(vec2(atan(r.y,r.x)*9.3,t*.34));
        c+=vec3(.92,.62,.265)*(.077+.101*beams)*exp(-2.4*length(r))*(.55+.40*u);
        c=mix(c,vec3(1.,.93,.785),.164*S(.62,1.04,u)*vapour(p*vec2(5.,8.)-vec2(u*.75,0.)));
        c+=vec3(.066,.015,-.04)*S(.40,1.11,u);
    }
    if(shot==25){
        float straw=S(.09,.32,c.g-c.b)*S(.25,.60,c.g);
        c*=vec3(1.128,1.,.845);c+=straw*vec3(.085,.013,-.018);
    }
    if(shot==26){
        // Focus on the row of amber roofs. Let the distant retail lights fall out of focus.
        float farField=(1.-S(.245,.42,p.y))*(1.-.57*S(.39,.51,p.x)*(1.-S(.61,.71,p.x)));
        farField=max(farField,(1.-S(.531,.695,p.y+p.x*.44))*(1.-S(.254,.43,p.x)));
        vec3 skyline=textureLod(plate,p,3.82).rgb;
        c=mix(c,skyline,farField*.82);
        c*=1.-.33*farField;
        float night=1.-S(.16,.59,dot(c,vec3(.22,.68,.10)));
        c=pow(max(c,vec3(0.)),vec3(.96,.947,.921))*vec3(.96,.98,1.025);
        c+=night*vec3(-.009,.022,.074);
        c+=vec3(.038,.055,.106)*S(.0,.87,u)*(1.-S(.16,.94,p.y));
        c=mix(c,vec3(dot(c,vec3(.22,.68,.1))),.085+.15*farField);
        c=mix(c,vec3(.238,.299,.423),.225*farField);
    }
    rgba=vec4(c,1.);
}
