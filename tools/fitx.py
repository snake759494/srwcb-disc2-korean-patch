"""원본 글자 잉크 영역을 측정해 한글을 같은 높이·정렬로 정확히 맞춰 그리는 공용 도구"""
import os,sys;sys.path.insert(0,os.path.dirname(__file__))
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from gfx import H

def ink_bbox(mask):
    ys,xs=np.where(mask)
    if len(ys)==0: return None
    return int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1

def render(s,fontpath,h,maxw=None,track=0,big=160,bold=0,minw=None):
    """s를 큰 크기로 그린 뒤 잉크 높이가 정확히 h가 되도록 축소한 알파 마스크(L)를 돌려준다.
    폭이 maxw를 넘으면 가로만 압축. track: 글자 사이 추가 간격(최종 픽셀 단위)."""
    f=ImageFont.truetype(os.path.join(H,fontpath),big)
    # 글자별로 그려 자간 조절
    d=ImageDraw.Draw(Image.new('L',(1,1)))
    asc,desc=f.getmetrics()
    W=int(sum(d.textlength(c,font=f) for c in s))+big*2
    lay=Image.new('L',(W,asc+desc+big),0);dl=ImageDraw.Draw(lay)
    def draw(gap):
        lay=Image.new('L',(W+int(gap*len(s)),asc+desc+big),0);dl=ImageDraw.Draw(lay);x=big//2
        for c in s:
            dl.text((x,big//2),c,font=f,fill=255,stroke_width=bold,stroke_fill=255);x+=d.textlength(c,font=f)+gap
        a=np.asarray(lay);return lay.crop(ink_bbox(a>0))
    lay=draw(0);sc=h/lay.size[1]
    gap=track/sc if track else 0
    if minw and lay.size[0]*sc<minw and len(s)>1:   # 원본 폭에 가깝도록 자간을 늘림
        gap=min((minw/sc-lay.size[0])/(len(s)-1),0.3*big)
    if gap: lay=draw(gap)
    w=max(1,round(lay.size[0]*sc))
    if maxw and w>maxw: w=maxw
    return lay.resize((w,h),Image.LANCZOS)

def place(im,mask,x,y,color,glow=None):
    """mask(L)를 im(RGB)의 (x,y)에 color로 합성"""
    im=im.copy()
    if glow:
        gcol,grad,gamp=glow
        g=Image.new('L',im.size,0);g.paste(mask,(x,y))
        import cv2
        sx,sy=grad if isinstance(grad,tuple) else (grad,grad)
        ga=cv2.GaussianBlur(np.asarray(g).astype(float),(0,0),sigmaX=sx,sigmaY=sy)
        ga=np.clip(ga*gamp,0,255).astype('uint8')
        im=Image.composite(Image.new('RGB',im.size,gcol),im,Image.fromarray(ga))
    im.paste(Image.new('RGB',mask.size,color),(x,y),mask)
    return im

def fit(im,box,s,fontpath,color,align='c',maxw=None,glow=None,track=0,hscale=1.0,bold=0,minw=None):
    """box=(x0,y0,x1,y1) 원본 잉크 영역. 같은 높이로, align(c/l/r) 기준을 맞춰 그린다."""
    x0,y0,x1,y1=box;h=round((y1-y0)*hscale)
    m=render(s,fontpath,h,maxw,track,bold=bold,minw=minw)
    w=m.size[0]
    if align=='l': x=x0
    elif align=='r': x=x1-w
    else: x=round((x0+x1)/2-w/2)
    y=round((y0+y1)/2-h/2)
    return place(im,m,x,y,color,glow),(x,y,x+w,y+h)

def fitline(im,x0,y0,h,s,fontpath,color,maxw=None,ref='한글■',shear=0.0,stroke=0,sfill=None,bitmap=False):
    """한 줄을 원본 줄의 잉크 위치(x0,y0)·높이 h에 맞춰 그린다.
    글꼴 크기는 ref 글자의 잉크 높이가 h가 되도록 정하고, ref 잉크 윗선을 y0에 맞춘다.
    폭이 maxw를 넘으면 가로 압축. shear>0이면 아랫선 기준 기울임."""
    fp=os.path.join(H,fontpath);sz=6
    while True:
        f=ImageFont.truetype(fp,sz);b=f.getbbox(ref)
        if b[3]-b[1]>=h or sz>120: break
        sz+=1
    top=b[1];bb=f.getbbox(s)
    pad=stroke+2;Wd=bb[2]-bb[0]+2*pad+int(abs(shear)*h)+4;Hd=sz*2+2*pad
    lay=Image.new('RGBA',(Wd,Hd),(0,0,0,0));d=ImageDraw.Draw(lay)
    if bitmap: d.fontmode='1'
    d.text((pad-bb[0],pad-top),s,font=f,fill=color,stroke_width=stroke,stroke_fill=sfill)
    if shear:
        base=pad+h
        lay=lay.transform(lay.size,Image.AFFINE,(1,shear,-shear*base,0,1,0),Image.BICUBIC)
    a=np.asarray(lay)[...,3];ib=ink_bbox(a>0)
    lay=lay.crop((0,0,ib[2],Hd))
    w=lay.size[0]-pad
    if maxw and w>maxw:
        lay=lay.resize((maxw+pad,lay.size[1]),Image.LANCZOS)
    out=im.convert('RGBA');out.alpha_composite(lay,(x0-pad,y0-pad))
    return out.convert('RGB')
