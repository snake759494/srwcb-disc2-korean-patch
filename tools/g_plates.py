"""이름표·직함판·맵 선택판·예고편 제목 배너 한글화 (C_SMAP)
원본 글자의 잉크 영역을 측정해 같은 높이·정렬로 다시 그린다."""
import os,sys;sys.path.insert(0,os.path.dirname(__file__))
from gfx import *
from fitx import ink_bbox,fit,render,place
import cv2

# ----- SD 로봇 도감 이름표 (멤버 60~75, TIM 4·5: 232x32, 흰 명조체) -----
ROBO={60:(None,'NT-1알렉스'),61:('건담','그레이트마징가'),62:('그렌다이저','스페이저'),63:('겟타1','겟타2'),
      64:('겟타3','겟타드래곤'),65:('겟타라이거','겟타포세이돈'),66:('고쇼군','콤배틀러V'),67:('사이바스터','사이버드'),
      68:(None,'GP-03덴드로비움'),69:('Z건담','웨이브라이더'),70:('ZZ건담','G-포트리스'),71:('다이탄3','댄바인'),
      72:('빌바인','윙캐리버'),73:('ν건담','마징가Z'),74:('마징가Z(JS)','라이딘'),75:('갓버드',None)}
# ----- 스태프롤 (273~290): TIM 5=이름(왼쪽 정렬), 6=직함(가운데), 12=둘째 이름 -----
STAFF={273:{5:'테라다 타카노부',6:'프로듀서'},274:{5:'타카미야 나리미츠',6:'총감독'},275:{5:'사카타 마사히코',6:'각본'},
       276:{5:'토쿠무라 요시노리',6:'연출'},277:{5:'쇼 마사히로',6:'메인 프로그래머',12:'쿠사카이 카즈야'},
       278:{5:'타나베 유지',6:'서브 프로그래머'},279:{5:'이와츠루 모토요시',6:'전투 애니메이션 데이터'},
       280:{5:'사무카와 마스미',6:'사운드 어시스턴트',12:'후지와라 타츠야'},281:{5:'이나다 요시히로',6:'사운드 어시스턴트'},
       282:{5:'마츠모토 켄이치로',6:'2D 그래픽스',12:'이토스 후미에'},283:{5:'미야시타 카요코',6:'2D 그래픽스',12:'후지사와 카요'},
       284:{5:'혼다 토오루',6:'2D 그래픽스',12:'요시오카 아키노리'},285:{5:'이와사키 요시조',6:'그래픽스 어시스턴트'},
       286:{5:'카마타 아츠시',6:'무비',12:'나카타 요시야스'},287:{5:'나카무라 마코토',6:'무비',12:'요시다 와타루'},
       288:{5:'나카시바 나오키',6:'무비',12:'나카데 히데지로'},289:{5:'키쿠치 코지',6:'무비'},290:{5:'모리즈미 소이치로',6:'프로듀서'}}
# ----- 버추얼 스타디움 맵 선택판 (247, TIM 17~22: 224x32) -----
MAPS={17:('지상','「산간의 격전」'),18:('지상','「포연의 외딴섬」'),19:('지상','「메마른 대지」'),
      20:('월면','「정적의 계곡」'),21:('그랜드캐니언','「황야의 대지」'),22:('콜로니 내부','「전화의 작은 정원」')}

def bright(a,th): return a.max(-1)>th

def plate(t,s,fnt,align,th=60,maxpad=2,track=0,bold=0,spread=0):
    """검은 바탕(투명) 위 흰 글자 판: 잉크 측정→지움→같은 상자에 다시 그림"""
    im=t.rgb();a=np.asarray(im).astype(int);m=bright(a,th);bb=ink_bbox(m)
    if bb is None: return
    col=tuple(int(v) for v in a[m][a[m].sum(-1).argmax()])
    b=a.copy();bgc=tuple(int(v) for v in np.median(a[~m],0));b[cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)]=bgc
    im=Image.fromarray(b.astype('uint8'))
    W=im.size[0];maxw=W-2*maxpad
    if align=='l': maxw=W-bb[0]-maxpad
    minw=round((bb[2]-bb[0])*spread) if spread else None
    im,_=fit(im,bb,s,fnt,col,align,maxw=maxw,track=track,bold=bold,minw=minw)
    t.put_rgb(im,zero_ok=True)

def robo(x,m):
    T=[t for t in tims(x) if t.ix.shape==(32,232)]   # 이름표 TIM
    for t,s in zip(T,ROBO[m]):
        if s: plate(t,s,SHG['EB'],'c',bold=5,spread=0.8)
    return bytes(x)

def staff(x,m):
    T=tims(x)
    for k,s in STAFF[m].items():
        plate(T[k],s,NSQ['EB'],'l' if k in (5,12) else 'c',th=70)
    return bytes(x)

def mapsel(x):
    T=tims(x)
    for k,(a1,a2) in MAPS.items():
        t=T[k];im=t.rgb();a=np.asarray(im).astype(int)
        # 글자: 바탕(청록 그라데이션)보다 확실히 밝은 픽셀
        lum=a.sum(-1);bgl=cv2.medianBlur(lum.astype(np.uint8)//3,7).astype(int)*3
        m=(lum-bgl)>90
        line1=m.copy();line1[16:]=False;line1[:,:70]=False        # 1줄: 'MAP 0n ' 뒤 한자
        line2=m.copy();line2[:16]=False                           # 2줄: 「…」
        b1=ink_bbox(line1);b2=ink_bbox(line2)
        col=tuple(int(v) for v in a[m][lum[m].argmax()])
        mm=cv2.dilate((line1|line2).astype(np.uint8),np.ones((3,3),np.uint8))
        arr=cv2.inpaint(np.asarray(im)[...,::-1].copy(),mm*255,3,cv2.INPAINT_TELEA)[...,::-1]
        im=Image.fromarray(arr.copy())
        im,_=fit(im,b1,a1,NSQ['B'],col,'l',maxw=im.size[0]-b1[0]-2)
        im,_=fit(im,b2,a2,NSQ['B'],col,'r',maxw=b2[2]-4)
        t.put_rgb(im)
    return bytes(x)

def banner(x,s):
    """예고편 제목 배너(TIM 0,1,2 = 가로 768x64, 흰 글자+푸른 빛무리)"""
    T=tims(x);im=Image.new('RGB',(768,64))
    for i in range(3): im.paste(T[i].rgb(),(256*i,0))
    a=np.asarray(im).astype(int);core=a.min(-1)>200;bb=ink_bbox(core)
    glow=a[(a[...,2]>80)&~core];gcol=tuple(int(v) for v in np.percentile(glow,90,axis=0)) if len(glow) else (90,110,255)
    bg=np.zeros_like(a);im=Image.fromarray(bg.astype('uint8'))
    im,_=fit(im,bb,s,SHG['M'],(250,250,255),'l',maxw=760-bb[0],glow=(gcol,(9,2),2.6),minw=bb[2]-bb[0],bold=1)
    for i in range(3): T[i].put_rgb(im.crop((256*i,0,256*i+256,64)))
    return bytes(x)

def strip_clear(x,ks):
    """예고편 본문 오른쪽 64px 띠에 남은 일본어 조각을 바탕색으로 지움"""
    T=tims(x)
    for k in ks:
        t=T[k];im=t.rgb();a=np.asarray(im).astype(int)
        bgc=tuple(int(v) for v in np.median(a.reshape(-1,3),0))
        t.put_rgb(Image.new('RGB',im.size,bgc),zero_ok=True)
    return bytes(x)

def build(C):
    d,ab=C;out={}
    for m in ROBO: out[m]=robo(member(d,ab,m)[0],m)
    for m in STAFF: out[m]=staff(member(d,ab,m)[0],m)
    out[247]=mapsel(member(d,ab,247)[0])
    x=member(d,ab,258)[0];x=bytearray(banner(x,'제3차 슈퍼로봇대전'));out[258]=strip_clear(x,(4,5))
    x=member(d,ab,261)[0];x=bytearray(banner(x,'슈퍼로봇대전 EX'));out[261]=strip_clear(x,(4,6))
    x=member(d,ab,272)[0];plate(tims(x)[0],'오리지널 메카 디자인',NSQ['EB'],'l',th=25);out[272]=bytes(x)
    out[262]=strip_clear(member(d,ab,262)[0],(1,3))
    return out
