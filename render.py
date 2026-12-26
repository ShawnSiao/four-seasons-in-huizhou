"""Four Seasons in Huizhou | 24 shots, 1440 frames."""
import argparse
import subprocess as sp
import cinema as c
from cinema import gl, np, cv, uniform, FPS, cuts
from timeline import cam, O
# Lock the chapter grid and camera endpoints independently. Lower truck/roll in high frequency foliage.
OPTICS={
    2:(cam(1.121,.053,.049,.005,.025),cam(1.092,.070,.0,-.002,-.014)),
    3:(cam(1.068,.01),cam(1.074,.04,.081,.0,-.012,-.005)),
    4:(cam(1.145,.02,.031,.009,.022),cam(1.131,-.009,.0,-.006,-.018)),
    6:(cam(1.122,-.027,.027,.0,-.028),cam(1.112,.016,.0,.0,.027)),
    8:(cam(1.177,.0,.044,-.049),cam(1.164,.0,.106,.056)),
    12:(cam(1.104,.0,.04,.0,.019),cam(1.096,.0,.018,.0,-.018)),
    13:(cam(1.154,.02,.030,.003,-.027),cam(1.124,.023,.0,-.002,.018)),
    14:(cam(1.122,.011,.0,.0,-.012),cam(1.107,.0,.036,.0,.021)),
    18:(cam(1.075,.0),cam(1.099,-.014,.098,.0,-.03)),
    21:(cam(1.149,-.115),cam(1.171,-.131)),
    22:(cam(1.084,.014,.0,.0,.009),cam(1.043)),
    23:(cam(1.142,-.04),cam(1.085,-.022)),
    24:(cam(1.165,-.101,.0,.0,.018),cam(1.135,-.062,.0,.0,-.005)),
    26:(cam(1.218,-.174),cam(1.178,-.138))
}
AIR=dict(c.fx)
AIR[26]=[(0,650,(-.054,.237,.00145,.72))]
AIR[18]=[(0,846,(-.056,.232,.00203,.76))]
AIR[19]=[(0,515,(-.059,.252,.00184,.70))]
AIR[20]=[(0,965,(-.048,.214,.00164,.78))]
AIR[7]=[(4,194,(0,0,0,0))]
class Grade(c.Studio):
    def __init__(self,w):
        super().__init__(w)
        self.exposure=self.g.texture(self.size,4,dtype='f2')
        self.exposure.repeat_x=self.exposure.repeat_y=False
        self.exposure.build_mipmaps(0,5)
        self.sum=self.g.framebuffer(self.exposure)
        self.acc=self.g.program(vertex_shader=(c.P/'base.vert').read_text(),fragment_shader="""#version 430
            uniform sampler2D sampleTex;
            uniform float weight;
            in vec2 uv;
            out vec4 outSum;
            void main(){
                vec3 a=textureLod(sampleTex,uv,0.).rgb;
                outSum=vec4(a*weight,weight);
            }""")
        self.add=self.g.vertex_array(self.acc,[])
        uniform(self.acc,sampleTex=5)
    def load(self,k,offset=0):
        super().load(k,offset)
        if self.i in OPTICS:self.aa,self.bb=map(np.array,OPTICS[self.i])
        self.nt.use(2);self.mask.use(3);self.alley.use(4)
    def expose(self,f):
        g=self.g
        i=self.i
        t=(f-self.begin)/FPS
        u=(f-self.begin+.5)/(self.end-self.begin)
        self.frame.use()
        g.disable(gl.BLEND|gl.DEPTH_TEST)
        self.frame.clear(.0,.0,.0,1.,depth=1.)
        if i==19:
            uniform(self.bg,u=u)
            self.flats.render(gl.TRIANGLES,vertices=3)
        # Move steadily across each shot. Let the tight turns settle at the cut.
        ease=.35 if i in (3,4,8,13,18) else .24
        k=(1.-ease)*u+ease*u*u*(3.-2.*u)
        lens=self.aa*(1.-k)+self.bb*k
        uniform(self.sc,shot=i,t=t,u=u,lens=tuple(lens[:4]),offset=tuple(lens[4:]))
        g.enable(gl.DEPTH_TEST)
        (self.simple if self.cap is not None else self.mesh).render(gl.TRIANGLES)
        g.disable(gl.DEPTH_TEST)
        g.enable(gl.BLEND)
        g.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        for kind,count,atmos in AIR.get(i,[]):
            uniform(self.fx,kind=kind,shot=i,t=t,u=u,atmos=atmos)
            self.sky.render(gl.TRIANGLE_STRIP,vertices=4,instances=count)
        g.disable(gl.BLEND)
    def render(self,f):
        g=self.g
        if self.cap is not None:
            self.main.write(c.tick(self.cap,self.step).tobytes(),alignment=1)
            if self.i==26:self.main.build_mipmaps(0,4)
        self.film.use(5)
        # Integrate the moving camera, projected geometry and particles before applying
        # the type and grain. Do not blend across shot boundaries or resample real video twice.
        if self.i in (2,3,4,6,7,8,11,12,13,14,17,18,19):
            tap=[-.177,0.,.177] if self.i in (4,7,8,13,19) else [-.132,.132]
            self.sum.clear(0.,0.,0.,0.)
            for delta in tap:
                self.expose(f+delta)
                self.sum.use()
                g.enable(gl.BLEND)
                g.blend_func=gl.ONE,gl.ONE
                uniform(self.acc,weight=1./len(tap))
                self.add.render(gl.TRIANGLES,vertices=3)
                g.disable(gl.BLEND)
            buffer=self.exposure
        else:
            self.expose(f)
            buffer=self.film
        self.out.use()
        buffer.build_mipmaps(0,5)
        buffer.use(5)
        uniform(self.print,t=(f-self.begin)/FPS,u=(f-self.begin+.5)/(self.end-self.begin),time=f/FPS,shot=self.i)
        self.final.render(gl.TRIANGLES,vertices=3)
        return self.out.read(components=3,alignment=1)

def proof(width):
    a=Grade(width)
    shots=[]
    for k,(i,end,*_) in enumerate(cuts):
        start=cuts[k-1][1] if k else 0
        if i in c.films and not c.films[i][0].is_file():
            tile=np.zeros((225,400,3),np.uint8)
            label='External clip '+c.films[i][0].name
            cv.putText(tile,label,(45,116),cv.FONT_HERSHEY_SIMPLEX,.62,(210,210,210),1,cv.LINE_AA)
        else:
            offset=(end-start)//2
            a.load(k,offset)
            frame=np.frombuffer(a.render(start+offset),'u1').reshape(a.size[1],width,3)
            tile=cv.resize(frame[:,:,::-1],(400,225),interpolation=cv.INTER_AREA)
        shots.append(tile)
    sheet=np.vstack([np.hstack(shots[i:i+4]) for i in range(0,24,4)])
    (O/'proof.jpg').write_bytes(cv.imencode('.jpg',sheet,[cv.IMWRITE_JPEG_QUALITY,94])[1].tobytes())

def movie(action,width):
    if action=='film':
        missing=[str(file) for file,*_ in c.films.values() if not file.is_file()]
        if missing:
            raise SystemExit('Missing original clips. See CREDITS.md and supply '+', '.join(missing))
    sequence=[k for k,cut in enumerate(cuts) if action=='film' or cut[0]==19]
    start=cuts[sequence[0]-1][1] if sequence[0] else 0
    end=cuts[sequence[-1]][1]
    a=Grade(width)
    path=O/f'{action}-{a.size[1]}p.mp4'
    args=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24',
          '-s',f'{width}x{a.size[1]}','-r',str(FPS),'-i','-',
          '-ss',str(start/FPS),'-i',str(c.P/'assets/music.flac'),'-map','0:v','-map','1:a',
          '-t',str((end-start)/FPS),
          '-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=bicubic+accurate_rnd,format=yuv420p',
          '-c:v','libx264','-crf','15','-preset','fast','-threads','6','-g','48',
          '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
          '-c:a','aac','-b:a','320k','-movflags','+faststart',str(path)]
    with sp.Popen(args,stdin=sp.PIPE,bufsize=2**22) as proc:
        for k in sequence:
            a.load(k)
            for f in range(a.begin,a.end):
                proc.stdin.write(a.render(f))
            print(f'{k+1:02}/24  frames {a.begin} to {a.end-1}',flush=True)
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError('FFmpeg encode failed')
    print(path)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['proof','demo','film'])
    parser.add_argument('--width',type=int,default=0,help='16:9, multiple of 32')
    args=parser.parse_args()
    width=args.width or (1920 if args.action=='film' else 960)
    if width<320 or width%32:
        parser.error('Width must be >=320 and a multiple of 32.')
    assert len(cuts)==24 and [cuts[k][1] for k in (5,11,17,23)]==[360,720,1080,1440]
    O.mkdir(parents=True,exist_ok=True)
    if args.action=='proof':
        proof(width)
    else:
        movie(args.action,width)
