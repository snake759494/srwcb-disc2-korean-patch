"""2D 갤러리 조작 안내(멤버 58·59, 8bpp 120x50 @VRAM 576,114, CLUT 0,497) 한글화
원본 글자 줄의 잉크 위치·높이를 재서 같은 자리에 흰 글자+어두운 그림자로 다시 그린다."""
import os,sys;sys.path.insert(0,os.path.dirname(__file__))
import numpy as np
from gfx import *
from PIL import Image,ImageDraw,ImageFont
PAL=np.load(os.path.join(H,'tools/help_pal.npy')).astype(int)   # 게임 VRAM에서 읽은 256색 CLUT
OFF=0x1e20;W,HH=120,50;BG=0x44;SH=0x43
# (줄 y범위, 새 글, 지울 x범위 끝) — 'ON/OFF'는 원본 그대로 둔다
LINES=[((0,17),'페이지 넘기기',120),((17,34),'표시',64),((34,50),'돌아가기',120)]
def draw(ix,PAL=PAL,LINES=LINES,BG=BG,SH=SH,WH=0):
    HH,W=ix.shape
    used=sorted(set(np.unique(ix).tolist())-{BG})
    for (y0,y1),s,xe in LINES:
        seg=ix[y0:y1,30:xe];m=(seg!=BG)
        ys,xs=np.where(m);tx0=30+xs.min();ty0=y0+ys.min();ty1=y0+ys.max()+1
        # 흰 글자 잉크(그림자 제외) 높이 기준
        w=(PAL[seg].sum(-1)>600);wy=np.where(w)[0];h=wy.max()-wy.min()+1;gy=y0+wy.min()
        ix[ty0:ty1,tx0:xe]=BG
        f=None
        for sz in range(8,40):
            f2=ImageFont.truetype(os.path.join(H,NSQ['EB']),sz);b=f2.getbbox('한')
            if b[3]-b[1]>h: break
            f=f2
        b=f.getbbox(s);lw=b[2]-b[0]
        big=Image.new('L',(lw+4,h+6),0);ImageDraw.Draw(big).text((1-b[0],1-f.getbbox('한')[1]),s,font=f,fill=255)
        a=np.asarray(big).astype(int)
        maxw=xe-tx0-2
        if a.shape[1]>maxw:
            a=np.asarray(Image.fromarray(a.astype('uint8')).resize((maxw,a.shape[0]),Image.LANCZOS)).astype(int)
        hh,ww=a.shape;ox,oy=tx0-1,gy-1
        img=PAL[ix].copy();alpha=np.zeros(ix.shape)
        # 그림자(+1,+1)
        for dy in range(hh):
            for dx in range(ww):
                yy,xx=oy+dy+1,ox+dx+1
                if 0<=yy<HH and xx<xe and a[dy,dx]>90 and ix[yy,xx]==BG: ix[yy,xx]=SH
        for dy in range(hh):
            for dx in range(ww):
                yy,xx=oy+dy,ox+dx;v=a[dy,dx]
                if 0<=yy<HH and xx<xe and v>40:
                    base=PAL[ix[yy,xx]] if ix[yy,xx]!=BG else PAL[SH]
                    c=(np.array([255,255,255])*v+base*(255-v))/255
                    ix[yy,xx]=min(used,key=lambda k:((PAL[k]-c)**2).sum())
    return ix
def build(C):
    d,ab=C;out={}
    for m in (58,59):
        x,_=member(d,ab,m)
        ix=np.frombuffer(bytes(x[OFF:OFF+W*HH]),np.uint8).reshape(HH,W).copy()
        x[OFF:OFF+W*HH]=draw(ix).astype(np.uint8).tobytes();out[m]=bytes(x)
    return out
if __name__=='__main__':
    d,ab=members(os.path.join(H,'work/ex/C_SMAP.BIN'));x,_=member(d,ab,58)
    ix=np.frombuffer(bytes(x[OFF:OFF+W*HH]),np.uint8).reshape(HH,W).copy()
    a=PAL[ix];b=PAL[draw(ix)]
    Image.fromarray(np.concatenate([a,b],1).astype('uint8')).resize((960,200),0).save(os.path.join(H,'work/_c.png'))
