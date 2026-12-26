"""An Echo in the Mountains. Four eight-bar phrases in 6/8, dotted quarter = 64.
Usage: python score.py [output] [VSCO samples] [field recordings]
Use the filenames and checksums in sources.json. For each field recording only
the listed prefix_bytes are needed. All three WAV outputs share a start frame.
"""
from pathlib import Path
from hashlib import sha256
from functools import lru_cache
from io import BytesIO
import json, warnings, subprocess as sp, re, sys
import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'rebuild'
BANK = Path(sys.argv[2]) if len(sys.argv)>2 else ROOT/'samples'
FIELD = Path(sys.argv[3]) if len(sys.argv)>3 else ROOT/'ambience'
OUT.mkdir(parents=True,exist_ok=True)
DATA = json.loads((ROOT/'sources.json').read_text(encoding='utf-8-sig'))
FS = 48000
N = 60*FS
P = np.pi*2
beat = .3125
rng = np.random.default_rng(19771102)
u = rng.uniform
events, src = [], set()
def tvec(d): return np.arange(round(FS*d))/FS
def soft(x):
    x = np.clip(x,0,1)
    return x*x*(3-2*x)
def ramp(t,a,b): return soft(t/a)*soft((t[-1]-t)/b)
def rms(x): return np.sqrt(np.mean(x*x))
def filt(y,lo,hi,sr=FS,n=2):
    return signal.sosfilt(signal.butter(n,[lo,hi],'bandpass',fs=sr,output='sos'),y,axis=0)
def haze(t,a,b):
    n = filt(rng.normal(size=len(t)),a,b)
    return n/n.std()
def buf(): return np.zeros((N,2),np.float32)
score, fx, large, small, valley = [buf() for _ in range(5)]
def add(at,x,g,p=0,h=.25,b=.11,*,amb=False,measure='moment'):
    i = round(FS*at)
    if i<0: x=x[-i:]; i=0
    x=x[:N-i]
    if not len(x): return
    if measure=='moment':
        a = x**2 if x.ndim==1 else np.mean(x*x,axis=1)
        amp = np.sqrt(uniform_filter1d(a,min(round(.042*FS),len(x)),mode='constant').max())
    else: amp=rms(x)
    x = x if x.ndim==2 else x[:,None]
    y = (x*(.001*g/amp)*np.sqrt([1-p,1+p])).astype('f')
    a = slice(i,i+len(y))
    if amb: fx[a]+=y; valley[a]+=y*h
    else: score[a]+=y; large[a]+=y*h; small[a]+=y*b

# Independent concert-pitch offsets and register names in the source bank.
ids={
'p':{i*2+21:f'{i:03d}' for i in [10,12,14,16,18,20,22,24,26,28]},
'h':{45:'A2',52:'E3',55:'G3',59:'B3',62:'D4',65:'F4',69:'A4',72:'C5',79:'G5'},
'c':{36:'C1',40:'E1',43:'G1',47:'B1',50:'D2',53:'F2',57:'A2',60:'C3'},
'a':{55:'G2',59:'B2',62:'D3',65:'F3',69:'A3'},
'v':{62:'D3',66:'Fs3',69:'A3',72:'C4',76:'E4',79:'G4',83:'B4',86:'D5'},
'V':{69:'A3',72:'C4',76:'E4',79:'G4',83:'B4',86:'D5'},
'z':{55:'G2',59:'B2',62:'D3',65:'F3'},
'f':{64:'E3',69:'A3',72:'C4',76:'E4',81:'A4',84:'C5'}}
correction={'h':{45:.05,52:.05,55:.11,59:.13,62:.12,65:.01,69:.10,72:.11,79:.06},
            'p':{41:.07,45:.10,49:.01,53:.02,57:0,61:-.01,65:-.02,69:-.02,73:-.05,77:-.05,81:-.06,89:-.13},
            'z':{55:.1,59:.06,62:-.08}}
@lru_cache(None)
def load(k,n):
    name=next(s for s in DATA['instruments'] if s.startswith(k+'-') and '_'+ids[k][n]+('.' if k=='p' else '_') in s)
    raw=(BANK/name).read_bytes()
    assert sha256(raw).hexdigest()==DATA['instruments'][name]['sha256'], name
    src.add(name)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',wavfile.WavFileWarning)
        sr,x=wavfile.read(BytesIO(raw))
    x=x.astype(float)
    x=filt(x/abs(x).max(),min(175,440*2**((n-69)/12)*.54),15600,sr,3)
    j=max(0,np.argmax(abs(x).max(axis=1)>.017)-round(sr*.004))
    x=x[j:]
    # Correct inter-mic delay on solo notes with a weak mono fundamental.
    if k in 'hfp' and np.corrcoef(x[:sr].T)[0,1]<.30:
        c=signal.correlate(x[:sr,0],x[:sr,1])
        lag=int(c[sr-97:sr+96].argmax())-96
        if lag>0: x=np.c_[x[lag:,0],x[:-lag,1]]
        if lag<0: x=np.c_[x[:lag,0],x[-lag:,1]]
    x=x/(x[:sr].std(axis=0)**.58)
    return sr,x.astype('f')

def note(k,at,n,d,g,p,*,shift=0,shine=1.,rise=0.,swell=0.,send=None):
    bow=k in 'cavV'
    tap=k in 'phz'
    base=min(ids[k],key=lambda m:abs(m-n))
    sr,x=load(k,base)
    t=tvec(d)
    rate=sr/FS*2**((n-base+correction.get(k,{}).get(base,0)+u(-.011,.011))/12)
    if k=='f':
        pitch=shift*np.exp(-(t/.049)**2) - .09*soft((t-d+.09)/.09)
        pitch+=.026*np.sin(P*(u(4.7,5.5)*t+u(0,.4)))*soft((t-.10)/.18)
        pos=np.cumsum(rate*2**(pitch/12))+sr*u(.052,.116)
    elif shift:
        pitch=shift*soft((t-.1)/.26)*np.exp(-np.maximum(0,t-.36)*2.3)
        pitch+=.052*np.sin(t*P*4.83)*soft((t-.27)/.27)
        pos=np.cumsum(rate*2**(pitch/12))
    else:
        pos=t*FS*rate+(sr*u(.32,2.3) if bow else 0)
    if pos[-1]>=len(x)-1:
        end=np.argmax(pos>=len(x)-1)
        pos=pos[:end];t=t[:end];d=len(t)/FS
    j=pos.astype(int)
    w=x[j]+(x[j+1]-x[j])*(pos-j)[:,None]
    hi={'p':3400,'h':6800,'f':5750,'v':4500,'V':4950,'a':3550,'c':2850,'z':3700}[k]
    w=filt(w,30,hi*shine)
    width={'p':.66,'h':.48,'f':.23,'v':.69,'V':.74,'a':.74,'c':.62,'z':.55}[k]
    w=width*w+(1-width)*w.mean(axis=1,keepdims=True)
    attack=rise or (.001 if tap else .24 if bow else .04)
    release=.34 if bow else .095 if k=='f' else .38
    env=ramp(t,min(attack,d*.39),min(release,d*.36))
    if k in 'ph':env*=np.exp(-t*(.13 if k=='p' else .22))
    if bow:env*=1+.05*np.cos(P*((t+at)/1.875-.23))
    if k=='f':
        w+=.024*w.std()*haze(t,1750,5600)[:,None]*(1+1.8*np.exp(-t/.041))[:,None]
    env*=1+swell*soft((t-.08)/(d*.83))
    send=send if send is not None else (.32 if bow else .43 if k=='f' else .33)
    add(at,w*env[:,None],g,p,send)
    events.append((round(at,4),k,n,round(d,4),round(g,3)))

def silk(at,n,g,p=.13,bend=0,d=2.2):
    # Pressed zither doubling a real pluck, with a softly damped bridge.
    note('h',at,n,d,g*.83,p,shift=bend,shine=1.18,send=.45)
    t=tvec(d)
    f=440*2**((n-69)/12)
    slide=bend*soft((t-.1)/.26)*np.exp(-np.maximum(0,t-.36)*2.3)
    slide+=.098*np.exp(-t/.046)+.062*np.sin(t*P*4.83)*soft((t-.27)/.27)
    ph=P*f/FS*np.cumsum(2**(slide/12))
    pos=u(.107,.183)
    y=sum(np.sin(ph*j*np.sqrt(1+.000048*j*j))*np.sin(np.pi*pos*j)/j**1.15*
          np.exp(-t*(1.82+.21*j+.012*j*j+f/785)) for j in range(1,min(16,int(16000/f))))
    y+=.036*haze(t,980,6850)*np.exp(-t*94)
    add(at+.002,y*ramp(t,.001,.24),g*.49,p+.055,.46)


# Each group of six is one measure. First two inner notes are also the
# viola and violin voice-leading, selected independently of the bass.
chords=[
(43,59,69,50,62,67), (42,57,69,50,62,66), (40,55,71,47,62,67), (38,57,69,50,64,66),
(36,55,71,48,64,67), (47,55,67,50,62,69), (45,55,72,52,60,67), (38,57,67,50,62,69),
(40,55,71,47,62,66), (47,54,69,50,62,66), (36,55,71,48,64,67), (38,55,71,50,62,67),
(45,60,67,52,64,69), (43,59,67,47,64,71), (36,55,64,48,62,67), (38,57,66,50,62,69),
(43,59,67,50,62,69), (42,57,66,50,62,69), (40,55,67,47,62,71), (47,54,66,50,62,69),
(36,55,64,48,62,67), (38,57,66,50,62,69), (43,59,67,50,62,71), (40,55,67,47,62,71),
(36,55,71,48,64,67), (47,55,67,50,62,71), (45,55,72,52,64,69), (38,57,67,50,62,69),
(43,59,67,50,62,69), (38,60,67,50,62,69), (43,59,67,50,62,69), (43,59,67,50,62,69)]
def at(bar,j=0): return 1.875*bar+beat*j
def keys(x,n,g,d=2.7,p=0):
    note('p',x,n,d,g,p+np.clip((n-60)*.012,-.17,.17),shine=.88 if n<54 else 1.15)
def strings():
    levels=[8,10,13,12,14,16,15,16,16,16,17,16,18,17,20,22,
            26,24,27,25,28,29,28,19,4,6,8,11,17,16,17,0]
    for i,(low,mid,top,fifth,a,b) in enumerate(chords):
        if i==31:break
        x=at(i)
        m=levels[i]
        dyn=m/24
        if i!=24:
            note('c',x+(.04 if i==0 else -.105),low,2.36 if i!=30 else 3.51,m*1.43,.21,
                 rise=.31 if i<16 or i>23 else .16,swell=.26 if i%2==0 else .06)
        if i>=2 and i not in [24,25]:
            note('a',x-.18+u(-.04,.04),mid,2.33 if i!=30 else 3.39,m*.84,-.24,
                 rise=.36, swell=.37)
        if i>=4 and i!=24:
            note('v',x-.18+u(-.04,.04),top,2.34 if i!=30 else 3.5,m*.71,-.35,
                 rise=.35,swell=.24)
        if 14<=i<=22 or 27<=i<=30:
            note('c',x-.115,fifth,2.13 if i!=30 else 3.,m*.64,-.14,rise=.33,shine=1.14)
        if 16<=i<=22:
            note('a',x-.061,mid+12,2.01,m*.42,.4,rise=.23,swell=.18)
        # Hand-played, uneven piano arpeggiation. The second half of
        # the bar is left open wherever a woodwind phrase turns over.
        strength=[21,14,19,15,20,17,17,16,21,18,20,18,21,20,22,21,
                  29,27,26,26,30,29,32,18,14,13,13,15,21,19,27][i]
        p=.19*u(-1,1)
        keys(x+u(.011,.039) if i else .147,low,strength*1.24,3.09,p*.2)
        if 24<=i<=27:
            if i in [24,26]:keys(x+.071,a,9,3.15)
            continue
        if i==30:
            for dt,n,g in [(.045,50,19),(.071,59,21),(.106,62,20),(.136,67,25),(.163,74,19)]:
                keys(x+dt,n,g,3.8)
            continue
        if i==0:
            keys(.201,50,15)
            continue
        pattern=[(1,fifth,.72),(2,mid,.57),(3,a,.78),(4.04,b,.57),(5,mid,.48)]
        if i in [1,3,5,7]:pattern=pattern[::2]
        elif i in [2,4,6,8,10,18,20,28]:pattern=pattern[:3]+[(5,top,.58)]
        elif i in [9,11,13,15,17,19,21,23,29]:pattern=[(.15,fifth,.55),(1.98,mid,.62),(3,b,.69),(4,a,.57)]
        if i in [7,15,23]:pattern=pattern[:2]
        for dt,n,f in pattern:
            keys(x+dt*beat+u(-.019,.019),n,f*strength*u(.96,1.04),2.07,p)
        if 8<=i<=22:
            for j,n,f in ([(0,mid,1.),(3,a,.76),(5,mid,.49)] if i>=12 else [(3,mid,.9)]):
                note('z',x+j*beat+u(-.01,.02),n,.77,14*f*dyn,.32)
        if 12<=i<=22:
            # The harp plays around, rather than doubling, the piano pulses.
            for dt,n,f in [(.48,mid,.84),(1.5,a,.76),(2.5,b,.88),(3.49,top,.78),(4.5,b,.67),(5.47,a,.63)]:
                if i<16 and dt<2:continue
                note('h',x+dt*beat+u(-.012,.012),n,1.38,12*dyn*f,-.31)
def theme():
    # The spring phrase opens upward (B D E) then releases by a fifth.
    for i,j,n,g,b in [
        (0,1,59,32,.04),(0,2,62,33,.0),(0,3,64,46,.36),(0,5.38,66,17,.0),
        (1,.04,69,36,.06),(1,2.88,66,27,.1),(1,4,62,28,-.1),
        (2,0,59,36,.47),(2,2,55,25,.0),(2,3,62,32,.17),(2,4,64,34,.1),
        (3,.06,57,30,.07),(3,2.06,62,31,.2),(3,4.65,64,21,-.1),
        (4,0,67,35,.15),(4,2.02,64,23,.0),(4,3,62,24,.04),
        (5,.04,59,28,.2),(5,3,55,24,.12),(6,0,57,24,.0),(6,3.01,60,19,.0),
        (7,0,57,24,.05),(7,2,62,27,.36),
        (9,3,66,20,.0),(9,5,62,17,.2),(10,3.07,64,19,.11),(11,5,62,17,.23),
        (12,0,57,19,.23),(13,2,59,18,.26),(14,0,60,20,.02),
        (16,0,67,33,.0),(16,2,71,31,.0),(16,3,74,35,.14),(17,0,69,24,.0),
        (18,0,71,31,.0),(18,3.04,67,25,.0),(19,.03,66,28,.0),
        (20,.04,64,29,.17),(21,0,62,34,.11),(22,0,67,35,.17),(23,0,64,24,.09),
        (24,.4,71,21,.0),(24,2.17,74,21,.06),(24,3.33,76,27,.12),
        (25,1.2,71,21,.06),(25,4.0,67,20,.15),(26,0,64,26,.12),
        (26,2,62,19,-.1),(26,3.06,60,19,.19),(27,0,57,26,.14),(27,2.07,62,29,.22),
        (28,0,59,26,.13),(28,2,62,29,.0),(28,3,64,32,.32),
        (29,.06,69,26,.09),(29,2,67,23,.06),(29,3,64,22,.16),(29,4.8,62,22,.0),
        (30,.0,55,29,.0),(30,.21,62,29,.03),(30,.6,67,38,.13),(30,2.77,79,17,.0)
    ]:silk(at(i,j)+u(-.012,.012),n,g,.15 if i<16 else -.12,b)
    # Answers, a breath, then a brighter statement in the upper register.
    for i,j,n,d,g in [
        (3,5.07,69,.85,12),(4,0,71,1.95,22),(4,2,74,1.09,21),(4,3,76,3.,26),
        (5,0,74,3.17,22),(5,3.,71,1.86,21),(5,4.83,67,1.18,19),
        (6,0,69,4.71,23),(6,5.06,67,.85,16),(7,0,69,2.05,20),(7,2,74,2.36,22),
        (7,5.37,74,.65,15),(8,0,76,3.04,29),(8,3,79,1.92,28),(8,4.95,76,1.04,23),
        (9,0,74,3.98,27),(9,4.13,71,1.87,24),(10,0,72,1.94,23),(10,2,74,1.04,25),
        (10,3,76,3.1,28),(11,0,74,4.16,26),(11,4.92,71,1.06,19),
        (12,0,69,2.,27),(12,2,72,1.02,21),(12,3,76,2.89,28),(13,0,71,2.99,26),
        (13,3,67,1.87,22),(13,4.93,69,1.15,20),(14,0,67,2.92,24),
        (14,3,64,1.8,22),(14,4.92,67,1.0,18),(15,0,69,2.07,25),(15,2,74,2.2,30),
        (16,0,71,1.91,28),(16,1.98,74,1.15,27),(16,3.,76,2.96,31),
        (17,0,81,3.14,28),(17,3.,78,1.65,23),(17,4.88,74,1.08,21),
        (18,0,79,4.86,29),(18,5,76,.9,23),(19,0,74,3.9,27),
        (20,0,76,2.91,27),(20,3,79,2.97,25),(21,0,81,2.96,29),
        (21,3,78,1.89,21),(21,5,74,1.03,19),(22,0,79,4.21,28),
        (22,4.05,74,1.9,22),(23,0,76,3.73,21),
        (27,4.85,69,1.0,13),(28,0,71,2.0,19),(28,2,74,1.09,17),
        (28,3,76,2.85,21),(29,.03,74,3.11,19),(29,3.1,69,2.53,16),(30,0,67,5.6,21)
    ]:
        note('f',at(i,j)+u(-.012,.015),n,d*beat+.036,g,-.08,shift=u(-.44,-.06),swell=.19)
        if 16<=i<24 and d>=1.65:
            note('V',at(i,j)-.142,n,d*beat+.32,g*1.03,.22,rise=.24,swell=.32)
    for x,seq,g in [(14.36,[50,55,57,62,67,69,74],19),(29.04,[47,50,54,57,62,66,69,74,78],27),
                    (37.0,[54,59,62,66,71,74],19),(52.06,[50,57,62,67,69],17)]:
        for j,n in enumerate(seq):
            note('h',x+(j/len(seq))**.86*(np.ceil(x)-x),n,1.16,
                 g*(.56+.43*j/len(seq)),.37-.48*j/len(seq))


def drum(x,n,g,p=.05):
    t=tvec(1.27)
    f=440*2**((n-69)/12)
    y=np.zeros_like(t)
    for m,a,k in [(1,.80,4.77),(1.48,.44,6.65),(1.73,.36,9.2),(2.31,.25,12.7),(3.06,.15,17.)]:
        y+=a*np.sin(P*f*m*(t+.0073*(1-np.exp(-30*t))))*np.exp(-k*t)
    y+=.16*haze(t,97,1610)*np.exp(-58*t)+.11*haze(t,73,310)*np.exp(-9*t)
    add(x,y*ramp(t,.0018,.27),g,p,.39,.23)
def percussion():
    for i in [0,8,12,14,15,16,17,18,19,20,21,22,23,28,30]:
        n=chords[i][0]
        v=15 if i in [0,28,30] else 24 if i<16 or i==23 else 39 if i in [16,20,22] else 31
        drum(at(i)+.026 if i else .153,n if n<43 else n-12,v)
        if i in [15,16,17,18,19,20,21]:
            drum(at(i,3)+.017,43,19,.17)
            if i in [15,18,21]:drum(at(i,5.04),50,12,-.25)
    # A soft shaker accompanies the harvest. Wood on the offbeat.
    for i in range(14,23):
        for j in range(6):
            t=tvec(.191)
            y=haze(t,3850,12200)*ramp(t,.029,.146)
            g=[3.6,1.6,2.8,3.5,1.9,2.6][j]
            add(at(i,j)+u(-.024,.006),y,g*u(.78,1.16),.37,.1,.1)
        for j in ([1.05,4.5] if i%2 else [1.98,4.97]):
            t=tvec(.17)
            y=haze(t,390,3500)*np.exp(-79*t)
            y+=sum(np.sin(P*f*t)*np.exp(-k*t) for f,k in [(536,48),(980,83),(2050,127)])
            add(at(i,j)+u(-.013,.01),y*ramp(t,.0006,.051),7.9,-.37,.27,.27)
    for x,d,g in [(13.63,1.43,4.5),(27.41,2.71,6.),(36.07,1.43,4.3),(40.25,1.16,5.),
                   (43.29,1.66,4.4),(50.42,2.12,4.7),(54.24,2.03,3.9)]:
        t=tvec(d)
        for s in [-1,1]:
            y=haze(t,2450,10200)*.34+haze(t,192,1670)
            add(x,y*ramp(t,d*.93,.143),g,s*.5,.35)
    # A continuous, bowed low octave anchors the changes of harmony.
    for i,(n,*_) in enumerate(chords[:31]):
        if i in (23,24,25,26):continue
        if n>=41:n-=12
        d=2.46 if i<30 else 3.7
        t=tvec(d)
        fr=440*2**((n-69)/12)
        wave=np.sin(P*fr*t)+.23*np.sin(2*P*fr*t+.1)+.14*np.sin(P*3*fr*t+.4)
        add(at(i)-.18,wave*ramp(t,.4,.53),14 if i<16 or i>22 else 22,0,.032,.04)
def bell(x,n,g,p=.23,d=4.,amb=False):
    t=tvec(d); f=440*2**((n-69)/12)
    y=np.zeros_like(t)
    for m,a,k in [(1.,.93,1.18),(2.004,.83,1.38),(2.382,.15,2.1),(3.01,.46,2.3),
                  (4.035,.35,3.4),(5.49,.21,4.1),(6.91,.11,4.93),(8.66,.066,6.21)]:
        if m*f>15500:continue
        y+=a*np.exp(-k*t*4/d)*(np.sin(P*t*f*m)+.82*np.sin(P*t*(f*m+.68*m**.5)))
    y+=.19*haze(t,max(92,f*.61),min(14300,f*4))*np.exp(-63*t)
    add(x,y*ramp(t,.006,.7),g,p,.62,.09,amb=amb)
def outside():
    def field(name,x,a,d,g,pan,lo,hi,att,rel):
        m=DATA['field'][name]
        assert sha256((FIELD/name).read_bytes()[:m['prefix_bytes']]).hexdigest()==m['sha256']
        raw=sp.check_output(['ffmpeg','-v','quiet','-i',str(FIELD/name),'-ss',str(a),'-t',str(d),
                             '-ar',str(FS),'-ac','2','-f','f32le','-'])
        w=np.frombuffer(raw,dtype='<f4').reshape(-1,2)
        t=np.arange(len(w))/FS
        assert len(w)>=round((d-.035)*FS)
        w=filt(w,lo,hi)*ramp(t,att,rel)[:,None]
        add(x,w,g,pan,.051,amb=True,measure='rms')
    field('birds.wav',.02,31.14,4.46,3.64,-.16,500,6150,.27,1.46)
    field('birds.wav',3.46,8.54,2.86,2.35,.26,670,5450,.58,.93)
    field('birds.wav',8.09,18.43,2.72,2.15,-.31,620,5700,.48,1.03)
    field('wind.wav',.01,5.,14.,7.,.10,85,3450,.32,2.6)
    field('wind.wav',8.2,17.05,8.46,6.3,-.24,157,7300,1.12,1.56)
    field('water.mp3',11.66,.43,10.54,9.25,.12,165,7750,.94,1.81)
    field('water.mp3',26.41,32.87,4.09,6.3,.26,210,6500,.96,1.11)
    field('birds.wav',16.74,38.22,2.58,2.85,.31,720,5700,.72,.95)
    field('wind.wav',24.11,1.29,17.82,6.5,-.03,112,4600,.54,3.)
    field('wind.wav',41.63,17.18,9.64,6.8,-.19,81,2820,2.12,1.84)
    field('water.mp3',47.91,31.42,10.09,4.9,.16,165,4400,2.2,2.25)
    bell(.14,55,13.,.19,6.5,True)
    # Tea tips, thumb and forefinger, then the bamboo sieve at the harvest.
    for x,d,g,p in [(10.09,.216,6.5,.17),(10.32,.113,3.3,.22),(10.82,.416,4.3,.24),
                  (11.39,.208,4.,.23),(36.97,.77,5.,-.24),(37.78,.53,3.9,-.14),(38.57,.42,4.4,.23)]:
        t=tvec(d)
        y=haze(t,1800,9690)*(.7+.17*haze(t,49,169))+.54*haze(t,780,1950)
        add(x,y*ramp(t,d*.26,d*.67),g,p,.14,amb=True)
    # Shoes against wet stone enter under the alley, then the festival drum.
    for i,x in enumerate([50.71,51.19,51.63,52.12]):
        t=tvec(.33)
        y=haze(t,103,291)*np.exp(-t*22)+.57*haze(t,351,1510)*np.exp(-t*29)
        y+=.125*haze(t,1250,7600)*np.exp(-((t-.055)/.054)**2)
        add(x,y*ramp(t,.005,.044),u(8.8,11.7),-.29+i*.129,.297,amb=True)
    for i,x in enumerate([52.51,53.14,53.44,54.36,54.69,55.32,55.93,56.25]):
        t=tvec(.61)
        y=np.sin(P*98*(t+.0045*(1-np.exp(-t*38))))*np.exp(-t*8.04)
        y+=.35*haze(t,154,762)*np.exp(-39*t)
        y+=.29*np.sin(P*174*t)*np.exp(-10*t)
        y+=.08*haze(t,870,3190)*np.exp(-56*t)
        add(x,y*ramp(t,.002,.143),14.3 if i in [0,3,7] else 8.1,.23,.51,amb=True)
    # Rain stipple over several bands with a few closer droplets.
    x=20.32
    for s in [-1,1]:
        t=tvec(4.65)
        y=haze(t,480,2400)*.84+.5*haze(t,2000,8600)
        y*=ramp(t,.97,.92)*(.83+.132*np.sin(P*(t*.42+s*.11)))
        add(x,y,4.94,.56*s,.09,amb=True)
    for _ in range(640):
        j=u(.15,4.62)
        t=tvec(u(.018,.065))
        n=u(370,1800)
        y=haze(t,n,n*u(1.5,5.4))*np.exp(-t*u(72,145))
        g=u(.3,2.75)*soft(j/.86)*soft((4.65-j)/.84)
        add(x+j,y*ramp(t,.0005,.018),g,u(-.85,.85),.11,amb=True)
    for x,n,g in [(14.88,451,8),(15.09,671,5),(18.97,670,7.3),(19.25,918,4.5),
                  (20.64,753,8.3),(21.37,535,7.5),(21.43,668,4.5),(22.54,378,11.3),(22.69,552,8.5),(23.31,810,5.8),(23.58,491,7.4),(24.09,671,5.5),(27.11,483,5.6)]:
        t=tvec(.33)
        y=(np.sin(P*n*(t+1.89*t*t))+.34*np.sin(P*1.81*n*(t+1.98*t*t)))*np.exp(-37*t)
        y+=.44*haze(t,1050,6900)*np.exp(-151*t)
        add(x,y*ramp(t,.0007,.12),g,u(-.51,.51),.31,amb=True)
    # Rice heads brushing past. Winter falls quiet. The final procession
    # emerges behind a single distant bell; no recorded speech in this mix.
    for x,d,g in [(5.43,2.4,3.9),(24.18,2.69,7.3),(29.32,2.97,4.4),(33.46,2.94,6.1),(36.83,1.83,4.),(39.29,1.13,4.)]:
        t=tvec(d)
        for s in [-1,1]:
            y=haze(t,1160,7300)*(.9+.21*haze(t,15,79))
            y*=ramp(t,.54*d,.45*d)*(.8+.18*np.sin(P*1.27*t))
            add(x+.13*s,y,g,.55*s,.19,amb=True)
    bell(45.21,79,6.6,-.42,3.47,True)
    bell(48.76,84,5.2,.37,2.89,True)
    bell(51.53,50,9.,.33,6.,True)
    for x,n,g in [(52.52,67,6.4),(53.43,74,4.1),(54.4,67,5.1),(55.33,74,4.6),(56.36,79,5.2)]:
        bell(x,n,g,u(-.46,-.19),2.57,True)
    for x,n,g in [(4.7,83,6.),(15,88,9.),(30.01,83,10.),(37.5,88,6.),(41.26,91,7.5),(56.31,86,7.)]:
        bell(x,n,g,-.26,3.22)

def room(bus,rt,delay,hi):
    t=tvec(rt)
    z=buf()
    for j in [0,1]:
        ir=haze(t,147,hi)*np.exp(-6.93*t/rt)
        ir+=.5*haze(t,2340,11400)*np.exp(-13.35*t/rt)
        ir*=soft((t-delay)/.036)
        ir/=np.linalg.norm(ir)
        for x,g in [(.011,.24),(.022,.15),(.031,.13),(.062,.08)]:
            ir[round((x+delay+u(-.004,.004))*FS)]+=g
        send=bus[:,j]*.64+bus[:,1-j]*.36
        z[:,j]=signal.oaconvolve(send,ir.astype('f'))[:N]
    return z
fmt=['-f','f32le','-ar',str(FS),'-ac','2','-i','pipe:0']
def meter(y):
    p=sp.run(['ffmpeg','-hide_banner','-nostats',*fmt,'-af','ebur128=peak=true:framelog=verbose','-f','null','-'],
             input=y.astype('<f4').tobytes(),stderr=sp.PIPE,check=True)
    summary=p.stderr.decode(errors='ignore').rsplit('Summary:',1)[-1]
    return dict(zip(['LUFS','dBTP','LRA'],[float(re.search(label+r':\s*([-\d.]+)',summary)[1])
                 for label in ('I','Peak','LRA')]))
def save(name,y):
    sp.run(['ffmpeg','-v','error','-y',*fmt,'-c:a','pcm_s24le',str(OUT/name)],input=y.astype('<f4').tobytes(),check=True)
def master():
    t=tvec(60)
    mus=score+.85*room(large,3.21,.036,4550)+.96*room(small,.67,.008,7900)
    nat=fx+.79*room(valley,2.16,.069,3300)
    mus=filt(mus,30,18200,n=3)
    mus+=.17*filt(mus,2800,12400)
    nat=filt(nat,54,16700)
    fader=np.interp(t,[0,3,6,9,14,16,22,27,30,35,39,42,44,45.1,48,51,54,56,58,60],
                    [1.26,1.22,1.12,1.,.88,.95,.93,.94,.93,.91,.93,.955,.89,.92,1.22,1.26,1.08,1.,1.03,1.03])
    gain=ramp(t,.052,1.37)
    mus*=(fader*gain)[:,None]
    nat*=(.78*gain)[:,None]
    z=mus+nat
    # Slow bus compressor; stems retain their relative gains through the peak stage.
    energy=uniform_filter1d(np.mean(z*z,axis=1),round(.11*FS))
    comp=(1+energy/.005)**(-.224)
    comp*=10**((-15.55-meter(z*comp[:,None])['LUFS'])/20)
    peaks=maximum_filter1d(abs(z).max(axis=1)*comp,size=round(.037*FS))
    limiter=np.minimum(1.,.769/(peaks+1e-8))
    limiter=uniform_filter1d(limiter,round(.019*FS))
    comp*=limiter
    mus*=comp[:,None];nat*=comp[:,None]
    y=mus+nat
    check=meter(y)
    check['stems']={'score':meter(mus),'atmos':meter(nat)}
    check['seconds']=len(y)/FS
    check['sample_frames']=len(y)
    check['sample_rate']=FS
    check['stereo_correlation']=round(float(np.corrcoef(y.T)[1,0]),4)
    check['verified_samples']=sorted(src)
    check['averages_dB']=np.round(10*np.log10((y.reshape(60,-1)**2).mean(axis=1)),1).tolist()
    check['min_limiter_dB']=round(float(20*np.log10(limiter.min())),3)
    print(check)
    assert np.isfinite(y).all() and y.shape==(2880000,2)
    assert check['dBTP']<=-1.4 and -16.2<check['LUFS']<-15
    for name,a in [('score.wav',mus),('atmos.wav',nat),('mix.wav',y)]:save(name,a)
    check['mix_sha256']=sha256((OUT/'mix.wav').read_bytes()).hexdigest()
    (OUT/'audio-check.json').write_text(json.dumps(check,indent=1),encoding='utf8')
    (OUT/'events.json').write_text(json.dumps(sorted(events),indent=1),encoding='utf8')
if __name__=='__main__':
    strings()
    theme()
    percussion()
    outside()
    master()
