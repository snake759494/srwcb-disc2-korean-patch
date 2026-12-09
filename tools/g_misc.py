"""종료 확인창(048)·타이틀 로고(054/055) 한글화"""
import os,sys;sys.path.insert(0,os.path.dirname(__file__))
from gfx import *
def exitbox(x):
    from fitx import ink_bbox,fit
    T=tims(x)
    im=Image.new('RGB',(416,96));im.paste(T[0].rgb(),(0,0));im.paste(T[1].rgb(),(256,0));im.paste(T[2].rgb(),(384,0))
    a=np.asarray(im).astype(int);dark=a.sum(-1)<180
    m1=np.zeros_like(dark);m1[15:47,371:408]=dark[15:47,371:408]     # を (오른쪽 테두리 제외)
    m2=np.zeros_like(dark);m2[48:80,20:330]=dark[48:80,20:330]       # 終了しますか？
    b1=ink_bbox(m1);b2=ink_bbox(m2)
    col=tuple(int(v) for v in np.median(a[dark&(m1|m2)],0))
    im=erase(im,(0,0,416,96),lambda s:np.zeros(s.shape[:2],bool))
    import cv2
    mm=cv2.dilate((m1|m2).astype(np.uint8),np.ones((5,5),np.uint8))*255
    im=Image.fromarray(cv2.inpaint(np.asarray(im)[...,::-1].copy(),mm,4,cv2.INPAINT_TELEA)[...,::-1].copy())
    im,_=fit(im,b1,'를',NSQ['EB'],col,'l')
    im,_=fit(im,b2,'종료하시겠습니까?',NSQ['EB'],col,'l',maxw=360-b2[0])
    im.save(os.path.join(H,'work/exit_ko.png'))
    T[0].put_rgb(im.crop((0,0,256,96)));T[1].put_rgb(im.crop((256,0,384,96)));T[2].put_rgb(im.crop((384,0,416,96)))
    return bytes(x)
def logo(x54,x55):
    A=tims(x54);B=tims(x55)
    im=Image.new('RGB',(640,240));im.paste(A[0].rgb(),(0,0));im.paste(A[1].rgb(),(256,0));im.paste(B[0].rgb(),(512,0))
    f=font(NSQ['EB'],17);s='슈퍼로봇대전의 역사'
    w=ImageDraw.Draw(im).textlength(s,font=f)
    im=text(im,(int(320-w/2),5),s,f,(255,240,200),stroke=2,sfill=(30,10,50))
    im.save(os.path.join(H,'work/logo_ko.png'))
    A[0].put_rgb(im.crop((0,0,256,240)));A[1].put_rgb(im.crop((256,0,512,240)));B[0].put_rgb(im.crop((512,0,640,240)))
    return bytes(x54),bytes(x55)
def build(C):
    d,ab=C;out={}
    x,_=member(d,ab,48);out[48]=exitbox(x)
    a,_=member(d,ab,54);b,_=member(d,ab,55);out[54],out[55]=logo(a,b)
    return out
if __name__=='__main__':
    build(members(os.path.join(H,'work/ex/C_SMAP.BIN')))
