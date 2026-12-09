"""메인 메뉴(C_SMAP 46·47) 한글화"""
import os,sys;sys.path.insert(0,os.path.dirname(__file__))
from gfx import *
TITLES=[('제2차 슈퍼로봇대전','버추얼 스타디움'),('제3차 슈퍼로봇대전','보이스 편집'),('슈퍼로봇대전 EX','옵션')]
DESC=[('■시나리오 플로차트와\n  무비 데모를 볼 수 있습니다.',
       '■직접 키운 데이터와 친구의\n  데이터로 대전할 수 있습니다.\n  물론 컴퓨터와도 대전할 수\n  있습니다.'),
      ('■시나리오 플로차트와\n  무비 데모를 볼 수 있습니다.',
       '■각 캐릭터의 목소리를\n  늘어놓고 재생할 수\n  있습니다.'),
      ('■시나리오 플로차트와\n  무비 데모를 볼 수 있습니다.',
       '■데모 선택·노래방·\n  캐릭터 사전 등을 볼 수\n  있습니다.')]
from fitx import ink_bbox,fitline
import cv2
def _inpaint(im,m):
    m=cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8))*255
    return Image.fromarray(cv2.inpaint(np.asarray(im)[...,::-1].copy(),m,3,cv2.INPAINT_TELEA)[...,::-1].copy())
def retitle(im,box,s,isfg,col):
    """box 안 제목 글자(isfg)를 측정·지우고 같은 왼쪽 아랫선·높이로 기울여 그림"""
    x0,y0,x1,y1=box;a=np.asarray(im).astype(int)
    m=np.zeros(a.shape[:2],bool);m[y0:y1,x0:x1]=isfg(a[y0:y1,x0:x1])
    bb=ink_bbox(m);im=_inpaint(im,m)
    # 원본 기울임 글자의 왼쪽 아래 기준(아랫줄의 최소 x)
    bx=bb[0]
    return fitline(im,bx,bb[1],bb[3]-bb[1],s,NSQ['EB'],col,maxw=x1-bx-2,ref='제2차',shear=0.22,stroke=1,sfill=(0,0,0))
def rebody(im,x0,y0,w,h,s):
    """본문 상자: 원본 줄별 잉크 위치를 재고 같은 위치·높이로 한 줄씩 그림"""
    a=np.asarray(im).astype(int);sub=a[y0:y0+h,x0:x0+w];dk=sub.sum(-1)<200
    dk[:2,:]=False                               # 상자 윗테두리 제외
    L=[];st=None
    for y in range(h):
        if dk[y].sum()>2:
            if st is None: st=y
        elif st is not None: L.append((st,y));st=None
    L=[l for l in L if l[1]-l[0]>=8]
    xs=np.where(dk.any(0))[0];lx=int(xs.min())
    m=np.zeros(a.shape[:2],bool);m[y0:y0+h,x0:x0+w]=dk
    col=tuple(int(v) for v in np.percentile(a[m],10,axis=0))
    im=_inpaint(im,m)
    lines=s.split(chr(10));pitch=(L[1][0]-L[0][0]) if len(L)>1 else 20;lh=L[0][1]-L[0][0]
    for i,t in enumerate(lines):
        ty=L[i][0] if i<len(L) else L[0][0]+i*pitch
        im=fitline(im,x0+lx,y0+ty,lh,t,NSQ['EB'],col,maxw=w-lx-6,ref='■한')
    return im
def build(C):
    """C: (d,ab) → {member:bytes}"""
    d,ab=C;out={}
    x46,_=member(d,ab,46);x47,_=member(d,ab,47)
    T46=tims(x46);T47=tims(x47)
    comp=Image.new('RGB',(512,480))
    comp.paste(T46[0].rgb(),(0,0));comp.paste(T47[0].rgb(),(256,0))
    comp.paste(T47[1].rgb(),(0,240));comp.paste(T47[2].rgb(),(128,240));comp.paste(T46[1].rgb(),(256,240))
    for r in range(3):
        dy=[0,131,264][r]
        for c in range(2):
            dx=[0,245][c]
            comp=retitle(comp,(20+dx,71+dy,18+dx+222,91+dy),TITLES[r][c],lambda a:(a[...,2]>90)&(a[...,2]>a[...,0]+30),(40,170,230))
            comp=rebody(comp,37+dx,97+dy,199,80,DESC[r][c])
    comp.save(os.path.join(H,'work/menu_ko.png'))
    T46[0].put_rgb(comp.crop((0,0,256,240)));T47[0].put_rgb(comp.crop((256,0,512,240)))
    T47[1].put_rgb(comp.crop((0,240,128,480)));T47[2].put_rgb(comp.crop((128,240,256,480)));T46[1].put_rgb(comp.crop((256,240,512,480)))
    # 강조 제목(224x32) 6장: 46_2..4 = 왼쪽 열, 47_3..5 = 오른쪽 열
    for k,t in enumerate(T46[2:5]+T47[3:6]):
        s=TITLES[k%3][k//3];im=t.rgb()
        im=retitle(im,(0,0,224,32),s,lambda a:(a[...,1]>120)&(a[...,1]>a[...,0]+20),(120,240,60))
        im.save(os.path.join(H,'work/menu_hl%d.png'%k));t.put_rgb(im)
    out[46]=bytes(x46);out[47]=bytes(x47)
    return out
if __name__=='__main__':
    build(members(os.path.join(H,'work/ex/C_SMAP.BIN')))
