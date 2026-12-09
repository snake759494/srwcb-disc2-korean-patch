"""C_SMAP 그림 편집 도구: 멤버(LZ) 안 TIM 목록 읽기/쓰기, RGB 편집 후 팔레트 양자화"""
import os,sys,struct;sys.path.insert(0,os.path.dirname(__file__))
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from srw_lz import decompress
H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
def members(path):
    d=open(path,'rb').read();n=struct.unpack_from('<I',d,0)[0]//4
    ab=[struct.unpack_from('<I',d,4*i)[0]+4*i for i in range(n)]
    return d,ab
def member(d,ab,m):
    s,e=ab[2*m],ab[2*m+1]
    try: return bytearray(decompress(d,s)[0]),True
    except Exception: return bytearray(d[s:e]),False
def c15(a):
    a=a.astype(int);return np.stack([(a&31)<<3,(a>>5&31)<<3,(a>>10&31)<<3],-1)
class Tim:
    def __init__(s,x,o):
        s.x=x;s.o=o;f=struct.unpack_from('<I',x,o+4)[0];s.bpp=[4,8,16,24][f&7];p=o+8;s.clut=None
        if f&8:
            l,cx,cy,cw,ch=struct.unpack_from('<IHHHH',x,p);s.clut=np.frombuffer(bytes(x[p+12:p+12+cw*ch*2]),'<u2').reshape(ch,cw).copy();s.cpos=p+12;p+=l
        l,X,Y,w,h=struct.unpack_from('<IHHHH',x,p);s.dpos=p+12;s.end=p+l;s.w=w;s.h=h
        raw=np.frombuffer(bytes(x[s.dpos:s.dpos+w*2*h]),np.uint8).reshape(h,w*2)
        if s.bpp==4: s.ix=np.stack([raw&15,raw>>4],2).reshape(h,w*4).astype(int)
        elif s.bpp==8: s.ix=raw.astype(int)
        else: s.ix=np.frombuffer(bytes(x[s.dpos:s.dpos+w*2*h]),'<u2').reshape(h,w).astype(int)
    def pal(s,row=0):
        if s.bpp==4: return s.clut.reshape(-1,16)[row]
        return s.clut.reshape(-1)[:256]
    def rgb(s,row=0):
        if s.bpp==16: return Image.fromarray(c15(s.ix).astype('uint8'))
        return Image.fromarray(c15(s.pal(row))[s.ix].astype('uint8'))
    def put_rgb(s,im,row=0,mask=None,zero_ok=False):
        """im(RGB) → 팔레트 최근접 색(투명 0x0000 제외). mask(bool)가 있으면 그 픽셀만"""
        a=np.asarray(im.convert('RGB')).astype(int)
        if s.bpp==16:
            v=(a[...,0]>>3)|((a[...,1]>>3)<<5)|((a[...,2]>>3)<<10)|0x8000
            new=v
        else:
            P=s.pal(row);pc=c15(P);ok=np.array([p!=0 or zero_ok for p in P])
            d=((a[:,:,None,:]-pc[None,None,:,:])**2).sum(-1);d[:,:,~ok]=1<<30
            new=d.argmin(-1)
        if mask is None: mask=np.ones(new.shape,bool)
        s.ix=np.where(mask,new,s.ix)
        w,h=s.w,s.h
        if s.bpp==4:
            q=s.ix.reshape(h,w*2,2);raw=(q[...,0]|(q[...,1]<<4)).astype(np.uint8).tobytes()
        elif s.bpp==8: raw=s.ix.astype(np.uint8).tobytes()
        else: raw=s.ix.astype('<u2').tobytes()
        s.x[s.dpos:s.dpos+len(raw)]=raw
def tims(x):
    o=0;out=[]
    while o+8<len(x) and struct.unpack_from('<I',x,o)[0]==0x10:
        t=Tim(x,o);out.append(t);o=t.end
    return out
def font(name,size): return ImageFont.truetype(os.path.join(H,name),size)
GAL='work/fonts/Galmuri11.ttf'
NSQ={'L':'NanumSquareNeo-aLt.ttf','R':'NanumSquareNeo-bRg.ttf','B':'NanumSquareNeo-cBd.ttf','EB':'NanumSquareNeo-dEb.ttf','H':'NanumSquareNeo-eHv.ttf'}
SHG={'L':'SeoulHangangL.ttf','M':'SeoulHangangM.ttf','B':'SeoulHangangB.ttf','EB':'SeoulHangangEB.ttf'}
def erase(im,box,mask_fn,rad=3):
    """box 안에서 mask_fn(rgb배열)이 참인 픽셀을 주변으로 메운다(cv2 inpaint)"""
    import cv2
    a=np.asarray(im.convert('RGB')).copy();x0,y0,x1,y1=box
    sub=a[y0:y1,x0:x1];m=mask_fn(sub).astype(np.uint8)*255
    m=cv2.dilate(m,np.ones((3,3),np.uint8),1)
    sub2=cv2.inpaint(sub[...,::-1].copy(),m,rad,cv2.INPAINT_TELEA)[...,::-1]
    a[y0:y1,x0:x1]=sub2;return Image.fromarray(a)
def text(im,xy,s,fnt,fill,stroke=0,sfill=None,shear=0.0,bitmap=False,spacing=2):
    """글자 그리기. shear>0 이면 기울임. bitmap=True면 안티에일리어스 없이"""
    W,H=im.size;lay=Image.new('RGBA',(W*2,H*2),(0,0,0,0));d=ImageDraw.Draw(lay)
    if bitmap: d.fontmode='1'
    d.multiline_text((xy[0]+W//2,xy[1]+H//2),s,font=fnt,fill=fill,stroke_width=stroke,stroke_fill=sfill,spacing=spacing)
    if shear:
        lay=lay.transform(lay.size,Image.AFFINE,(1,shear,-shear*(xy[1]+H//2+fnt.size/2),0,1,0),Image.BICUBIC)
    lay=lay.crop((W//2,H//2,W//2+W,H//2+H))
    out=im.convert('RGBA');out.alpha_composite(lay);return out.convert('RGB')
