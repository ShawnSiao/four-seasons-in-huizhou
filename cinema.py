"""四季徽州 · GPU projection, compositing, animated atmosphere, 24 fps conform."""
from timeline import *
import numpy as np, moderngl as gl, cv2 as cv
from PIL import Image,ImageFont,ImageDraw
cv.setNumThreads(2)
def lantern():
    # Silhouette of the wire frame in the reference camera at 1000px.
    outline=[(306,272),(317,270),(350,248),(382,230),(418,218),(492,202),(510,169),(532,146),(558,128),(593,118),(670,111),(651,119),(642,130),(640,141),(647,155),(684,176),(706,201),(757,217),(732,222),(721,234),(719,244),(727,262),(750,271),(792,280),(818,279),(835,272),(862,232),(877,215),(897,199),(922,188),(944,186),(977,197),(958,202),(940,217),(932,252),(925,285),(914,315),(915,331),(932,351),(944,373),(950,401),(959,418),(976,432),(992,441),(970,451),(943,453),(920,447),(884,429),(853,394),(826,361),(747,373),(754,389),(752,418),(760,449),(725,435),(698,414),(675,386),(613,397),(566,399),(570,433),(551,421),(529,410),(523,535),(512,535),(520,405),(498,385),(482,383),(482,409),(485,431),(461,421),(444,410),(432,390),(429,374),(390,359),(351,340),(322,316),(310,311),(311,305),(325,300),(308,280)]
    img=np.zeros((1126,2000),np.uint8)
    cv.fillPoly(img,[np.asarray(outline,np.int32)*2],255,lineType=cv.LINE_AA)
    return img
def textAtlas(i):
    a,b=[Image.new('L',(3840,2160)) for _ in range(2)]
    if i not in chapters:return np.zeros((4,4,2),np.uint8)
    front,stamp=ImageDraw.Draw(a),ImageDraw.Draw(b)
    brush=lambda size:ImageFont.truetype(str(font_lib/'MaShanZheng.ttf'),size)
    def spaced(s,font,x,y,space):
        sizes=[font.getlength(l) for l in s]
        x-=(sum(sizes)+(len(s)-1)*space)/2
        for l,w in zip(s,sizes):
            if l!=' ':front.text((round(x+w*.5),y),l,font=font,fill=255,anchor='mm')
            x+=w+space
    if i==20:
        spaced(chapters[i],brush(356),1920,753,22)
        font=ImageFont.truetype(str(font_lib/'cormorantgaramond.ttf'),68)
        font.set_variation_by_axes([580])
        spaced('HUIZHOU   ·   CHINA',font,1920,1030,16)
    else:
        y=1660
        spaced(chapters[i][1:],brush(218),940,y,13)
        stamp.rounded_rectangle((307,y-66,435,y+64),radius=14,fill=255)
        stamp.rounded_rectangle((313,y-60,429,y+58),radius=12,outline=87,width=3)
        front.text((371,y-2),chapters[i][0],font=brush(108),fill=255,anchor='mm')
    return np.stack((a,b),axis=2)
def uniform(prog,**kw):
    for k,v in kw.items():
        if k in prog:prog[k].value=v
def init_video(i,start=0):
    file,seek,step=films[i]
    cap=cv.VideoCapture(str(file))
    w,h=[int(cap.get(k)) for k in (3,4)]
    cap.set(cv.CAP_PROP_POS_FRAMES,round(seek*cap.get(5))+start*step)
    return cap,w,h,step
def tick(cap,step):
    if step>1:
        for k in range(step-2):assert cap.grab()
        ok,pre=cap.read()
        assert ok
    ok,b=cap.read()
    assert ok
    if step>1:cv.addWeighted(b,.57,pre,.43,0.,dst=b)
    return cv.cvtColor(b,cv.COLOR_BGR2RGB)
class Studio:
    def __init__(self,w):
        self.size=(w,w*9//16)
        g=self.g=gl.create_standalone_context(require=430)
        print(g.info['GL_RENDERER'],self.size,flush=True)
        def prog(v,f):
            return g.program(vertex_shader=(P/v).read_text('utf8'),fragment_shader=(P/f).read_text('utf8'))
        self.sc=prog('film.vert','film.frag')
        self.print=prog('base.vert','print.frag')
        self.bg=prog('base.vert','background.frag')
        self.fx=prog('air.vert','air.frag')
        uniform(self.sc,plate=0,depthTex=1,noiseT=2,shape=3)
        uniform(self.bg,alley=4)
        uniform(self.print,take=5,titles=6,noiseT=2)
        self.film=g.texture(self.size,4,dtype='f2')
        self.film.repeat_x=self.film.repeat_y=False
        self.film.build_mipmaps(0,5)
        self.frame=g.framebuffer(self.film,g.depth_renderbuffer(self.size))
        self.out=g.simple_framebuffer(self.size,4)
        self.air=g.buffer(np.random.default_rng(57764).random((4096,4)).astype('f4').tobytes())
        self.sky=g.vertex_array(self.fx,[(self.air,'4f/i','seed')])
        self.flats=g.vertex_array(self.bg,[])
        self.final=g.vertex_array(self.print,[])
        def mesh(nx,ny):
            points=np.stack(np.meshgrid(np.linspace(0.,1.,nx),np.linspace(0.,1.,ny)),axis=-1).astype('f4')
            ind=np.arange(nx*ny,dtype='i4').reshape(ny,nx)[:-1,:-1].ravel()[:,None]+np.array([0,1,nx,nx,1,nx+1],np.int32)
            return g.vertex_array(self.sc,[(g.buffer(points.tobytes()),'2f','st')],g.buffer(ind.tobytes()))
        self.mesh=mesh(683,385)
        self.simple=mesh(2,2)
        self.nt=self.tex(np.random.default_rng(12).integers(0,256,(512,512,2),dtype=np.uint8),False)
        self.nt.repeat_x=self.nt.repeat_y=True
        self.mask=self.tex(lantern())
        self.alley=self.tex(self.im(18))
        self.scenery=[]
        self.cap=None
        for tx,k in [(self.nt,2),(self.mask,3),(self.alley,4),(self.film,5)]:tx.use(k)
    def im(self,i):
        return np.array(Image.open(next(I.glob(f'{i:02}-*.png'))).convert('RGB'))
    def tex(self,a,mip=True):
        tx=self.g.texture((a.shape[1],a.shape[0]),a.shape[2] if a.ndim>2 else 1,np.ascontiguousarray(a).tobytes(),alignment=1,dtype='f4' if a.dtype==np.float32 else 'f1')
        tx.repeat_x=tx.repeat_y=False
        if mip:tx.build_mipmaps()
        return tx
    def load(self,k,offset=0):
        self.k=k
        self.begin=cuts[k-1][1] if k else 0
        i,self.end,_,aa,bb=cuts[k]
        self.i=i
        self.aa,self.bb=np.array(aa),np.array(bb)
        for a in self.scenery:a.release()
        if self.cap is not None:self.cap.release()
        if i in films:
            self.cap,w,h,self.step=init_video(i,offset)
            self.main=self.g.texture((w,h),3)
            self.main.repeat_x=self.main.repeat_y=False
            dep=self.tex(np.zeros((4,4),np.float32),False)
        else:
            self.cap=None
            self.main=self.tex(self.im(i))
            dep=self.tex(np.load(W/f'{i:02}.npy'),False)
        self.scenery=[self.main,dep,self.tex(textAtlas(i))]
        for tx,n in zip(self.scenery,[0,1,6]):tx.use(n)
