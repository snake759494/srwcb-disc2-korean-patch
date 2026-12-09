"""글리프 → 문자 자동 매칭 (MS Gothic 렌더와 비교)"""
import numpy as np
from PIL import Image,ImageFont,ImageDraw
from scipy.ndimage import binary_dilation
E=open('work/ex/SLPS_007.87','rb').read()
FONT=0x72958
def glyph2(k):  # 2바이트 코드 → 16x16
    a=FONT+0x1000+k*32; g=np.unpackbits(np.frombuffer(E[a:a+32],np.uint8)).reshape(2,16,8)
    return np.concatenate([g[0],g[1]],1)
def glyph1(c):
    a=FONT+c*16; return np.unpackbits(np.frombuffer(E[a:a+16],np.uint8)).reshape(16,8)
def cands():
    cs=[]
    for hi in range(0x81,0xa0):
        for lo in range(0x40,0xfd):
            try: ch=bytes([hi,lo]).decode('cp932')
            except: continue
            cs.append(ch)
    for hi in range(0xe0,0xeb):
        for lo in range(0x40,0xfd):
            try: cs.append(bytes([hi,lo]).decode('cp932'))
            except: pass
    return cs
def norm(g):
    ys,xs=np.nonzero(g)
    if len(ys)==0: return None
    c=g[ys.min():ys.max()+1,xs.min():xs.max()+1].astype(np.uint8)*255
    return np.asarray(Image.fromarray(c).resize((24,24),Image.BILINEAR),float)/255
def render(ch,f,size=(16,16)):
    im=Image.new('L',(32,32));ImageDraw.Draw(im).text((4,2),ch,font=f,fill=255)
    return np.asarray(im)>100
def build_ref(cs,sz=16):
    f=ImageFont.truetype('C:/Windows/Fonts/msgothic.ttc',sz)
    R=[];C=[]
    for ch in cs:
        n=norm(render(ch,f))
        if n is not None: R.append(n.ravel());C.append(ch)
    R=np.array(R); R-=R.mean(1,keepdims=True); R/=np.linalg.norm(R,axis=1,keepdims=True)+1e-9
    return R,C
def match(gl,R,C,k=3):
    n=norm(gl)
    if n is None: return [(' ',1.0)]
    v=n.ravel()-n.mean(); v/=np.linalg.norm(v)+1e-9
    s=R@v; idx=np.argsort(-s)[:k]
    return [(C[i],float(s[i])) for i in idx]
def crop(g):
    ys,xs=np.nonzero(g)
    if len(ys)==0: return None
    z=np.zeros((18,18),bool); c=g[ys.min():ys.max()+1,xs.min():xs.max()+1][:18,:18]
    z[:c.shape[0],:c.shape[1]]=c; return z
def build_bm(cs,sizes=(12,)):
    R=[];C=[]
    for sz in sizes:
        f=ImageFont.truetype('C:/Windows/Fonts/msgothic.ttc',sz)
        for ch in cs:
            z=crop(render(ch,f))
            if z is not None: R.append(z.ravel());C.append(ch)
    return np.array(R,np.float32),C
def match_bm(gl,R,C,k=3):
    best=[]
    g0=crop(gl)
    if g0 is None: return [(' ',1.0)]
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            z=np.roll(np.roll(g0,dy,0),dx,1).ravel().astype(np.float32)
            inter=R@z; uni=R.sum(1)+z.sum()-inter
            best.append(inter/uni)
    s=np.max(best,0); idx=np.argsort(-s)[:k]
    return [(C[i],float(s[i])) for i in idx]
