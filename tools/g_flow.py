"""시나리오 플로차트(C_SMAP 242~246) 한글화: 흰 제목 상자를 지우고 한글 제목을 그린다"""
import os,sys;sys.path.insert(0,os.path.dirname(__file__))
from gfx import *
from lzpack import pack
from fitx import ink_bbox
import cv2
def layout(T):
    """큰 TIM(256폭)은 세로로, 64폭 띠는 바로 앞 큰 TIM의 오른쪽에 붙인다"""
    pos=[];y=-256
    for t in T:
        if t.ix.shape[1]==256: y+=256;pos.append((0,y))
        else: pos.append((256,y))
    return pos
def comp(T):
    pos=layout(T);h=max(p[1] for p in pos)+256
    im=Image.new('RGB',(320,h))
    for t,p in zip(T,pos): im.paste(t.rgb(),p)
    return im,pos
def boxes(im):
    a=np.asarray(im).astype(int);w=(a.sum(-1)>600).astype(np.uint8)
    n,l,st,_=cv2.connectedComponentsWithStats(w,8)
    bx=[tuple(int(v) for v in s[:4]) for s in st[1:] if s[4]>60 and s[3]>=10]
    bx.sort(key=lambda b:(b[1]//6,b[0]));return bx
TR={
242:['구출!! Z건담','모략의 도시','다카르 제압','스트라이크 백','배신의 황야','적 요새를 파괴하라','결투!! 라인X1','마 쿠베의 덫','복수의 바람',
     '마리오네트 포우','경이!! 궁극 로보 발시온','라사 공방','시로코의 그림자','우주로…','격투! 주피트리스','탈출','솔라 레이 발동','잠입! 콘페이토',
     '월면의 사투','결전!! 그라나다 요새','시간아, 멈춰라','대기권 돌입','역습의 시로코','길길간의 망령','라스트 바탈리온 재림','새벽의 결전'],
243:['암운','장미의 기사','G-3','G-3','암초 공역','폰 브라운','대기권 돌입','대기권 돌입','대기권 돌입','건담 강탈','솔로몬 해역 해전',
     '열사의 대지','가토 습격','시사이드 패닉','초전자로보 콤배틀러V','사오토메 연구소 위기일발!','진홍의 날개','용자 라이딘',
     '소문의 하란 반조','우주로','정적 속에서'],
244:['랑그랑 동란','소환','이모탈의 요격','오라 배틀러','오라 십','성소녀','소라티스 신전','소라티스 신전','데몬 하크','코랄 캐니언',
     '코랄 캐니언, 다시','왕도 잠입','대의를 위하여','사로잡힌 왕녀','왕도로의 귀환','카크스의 야망','거짓 대관식','테리우스 출분',
     '왕도 결전','음모의 그림자'],
245:['지저세계','재회','단크 시 공방전','각자의 정의','포자 계곡','서프라이즈드 어택','반격','볼크루스의 그림자','테리우스 왕자',
     '포로 구출','슈우=시라카와','검은 삼연성','루오졸, 암약','부자','카크스의 눈','추격의 자슈포드','세브 신전을 지켜라!',
     '해후','슈테드니아스, 추격'],
246:['슈우, 눈뜨다','전국마신 고쇼군','바고니아의 용병','누에트 해','류네=졸다크','복수의 기사','모니카, 그 사랑','조우, 사이버스터',
     '노르스 탈취','어둠의 속삭임','테리우스의 결의','특훈','지하드','봉인','사신 해방','반역'],
}
NOTE=(246,'테리우스 레벨이\n25 미만이면\n「특훈」으로\n돌아갑니다')
def fit(s,w):
    for sz in (13,12,11,10):
        f=font(SHG['B'],sz)
        if ImageDraw.Draw(Image.new('L',(1,1))).textlength(s,font=f)<=w-4: return f
    return font(GAL,10) if False else font(SHG['M'],9)
def label(im,b,s):
    x,y,w,h=b;d=ImageDraw.Draw(im)
    d.rectangle((x,y,x+w-1,y+h-1),fill=(248,248,248))
    f=fit(s,w);bb=d.textbbox((0,0),s,font=f)
    d.text((x+2-bb[0],y+(h-(bb[3]-bb[1]))//2-bb[1]),s,font=f,fill=(8,8,8))
    return im
# 둘째·셋째 스트림(같은 멤버 안 2048 정렬 위치)의 이어지는 플로차트 조각
TR2={(243,1):['루나츠 공방전','의혹','별에서 온 자','추격전','사이드1의 격투','사이드1의 격투','샹그릴라','샹그릴라','콘스콘 강습',
              '솔로몬의 악몽','마장기신','격전의 프렐류드','공포! 기동 비그잠','류네, 그리고 발시오네','자브로의 폭풍','양동 작전',
              '적도 직하','데저트 스톰','버뮤다 트라이앵글','여스파이 잠입','브로켄의 그림자','오데사 데이','마틸다 구출 작전'],
     (243,2):['동생아!','슬픔의 끝에','카운트다운','블과 블 투와','라피안로즈','라피안로즈','문라이트','우주 와류','문라이트',
              '루나틱 드림','제단의 문','루나틱 드림','액시즈는 불타고','액시즈는 불타고','라스트 배틀','라스트 배틀','라스트 배틀','라그나로크'],
     (244,1):['지저의 사투','사신 부활','페일의 어둠','결별','결전','들끓는 야망','결전, 듀라크실'],
     (245,1):['저주받은 자','패장','초마장기 에우리드','초마장기 에우리드','결전']}
HEAD={50:('제3차 슈퍼로봇대전',None),242:('제2차 슈퍼로봇대전',None),244:('슈퍼로봇대전 EX','마사키의 장'),245:('슈퍼로봇대전 EX','류네의 장'),246:('슈퍼로봇대전 EX','슈우의 장')}
HELP=[((0,17),'상하 스크롤',144),((17,34),'표시',64),((34,50),'돌아가기',144)]
from srw_lz import decompress
from srw_lz_enc import compress
def tims_any(o):
    R=[];i=0
    while i<len(o)-8:
        if o[i:i+4]==b'\x10\0\0\0' and o[i+4] in (8,9,2,3) and o[i+5:i+8]==b'\0\0\0':
            try: t=Tim(o,i);R.append(t);i=t.end;continue
            except Exception: pass
        i+=4
    return R
def streams(d,s,e):
    R=[];p=s
    while p<e:
        o,c=decompress(d,p);R.append([p-s,bytearray(o)])
        t=d[c:e];nz=next((k for k,b in enumerate(t) if b),None)
        if nz is None: break
        q=c-s+nz
        if q%2048: q=(c-s+2047)//2048*2048
        p=s+q
    return R
def comp2(T):
    T=[t for t in T if t.bpp==4 and t.ix.shape[1] in (256,64)];pos=[];y=0;h=0
    for t in T:
        if t.ix.shape[1]==256: y+=h;h=t.ix.shape[0];pos.append((0,y))
        else: pos.append((256,y))
    im=Image.new('RGB',(320,y+h))
    for t,p in zip(T,pos): im.paste(t.rgb(),p)
    return T,im,pos
def _measure(s,h,col):
    from fitx import fitline
    b=fitline(Image.new('RGB',(900,200)),10,40,h,s,NSQ['EB'],col,ref='제2차',shear=0.22,stroke=1,sfill=(30,10,40))
    return ink_bbox(np.asarray(b).sum(-1)>0)
def header(t,l1,l2):
    from fitx import fitline
    im=t.rgb();a=np.asarray(im).astype(int);lum=a.sum(-1)
    m=lum>430;m[:, :2]=False
    rows=np.where(m.any(1))[0];lines=[];st=rows[0];pv=rows[0]
    for r in rows[1:]:
        if r>pv+2: lines.append((st,pv+1));st=r
        pv=r
    lines.append((st,pv+1));lines=[l for l in lines if l[1]-l[0]>=8]
    if l2 is not None and len(lines)==1:                  # 두 줄이 기울임으로 붙어 있으면 잉크가 가장 적은 행에서 나눔
        y0,y1=lines[0];cnt=m.sum(1);mid=y0+8+int(np.argmin(cnt[y0+8:y1-8]))
        lines=[(y0,mid),(mid+1,y1)]
    col=tuple(int(v) for v in np.percentile(a[m],70,axis=0))
    from g_menu import _inpaint
    bbs=[]
    for (y0,y1) in lines[:2]:
        mm=np.zeros_like(m);mm[y0:y1]=m[y0:y1];bbs.append(ink_bbox(mm))
    full=np.zeros_like(m)
    for bb in bbs: full[bb[1]:bb[3],bb[0]:bb[2]]|=m[bb[1]:bb[3],bb[0]:bb[2]]
    im=_inpaint(im,full)
    for k,(s,bb) in enumerate(zip((l1,l2),bbs)):
        if s is None: continue
        h=bb[3]-bb[1];x=bb[0]
        if k==1:
            mb=_measure(s,h,col);x=bb[2]-(mb[2]-mb[0])
        im=fitline(im,x,bb[1],h,s,NSQ['EB'],col,maxw=t.ix.shape[1]-x-2,ref='제2차',shear=0.22,stroke=1,sfill=(30,10,40))
    t.put_rgb(im)
def helpimg(t):
    from g_help import draw
    P=c15(t.pal()).astype(int);ix=t.ix.copy()
    u,c=np.unique(ix,return_counts=True);bg=int(u[c.argmax()])
    ix=draw(ix,P,HELP,BG=bg,SH=0x4c,WH=1)
    t.ix=ix;t.put_ix() if hasattr(t,'put_ix') else _put_ix(t)
def _put_ix(t):
    raw=t.ix.astype(np.uint8).reshape(t.h,t.w*2)
    t.x[t.dpos:t.dpos+t.w*2*t.h]=raw.tobytes()
def build(C):
    d,ab=C;out={}
    for m in range(242,247):
        s,e=ab[2*m],ab[2*m+1];S=streams(d,s,e)
        # 0번 스트림: 기존 처리
        x=S[0][1];T=tims(x);im,pos=comp(T);bx=boxes(im);tr=TR[m]
        assert len(bx)==len(tr),(m,len(bx),len(tr))
        for b,t_ in zip(bx,tr): im=label(im,b,t_)
        if m==NOTE[0]:
            a=np.asarray(im).astype(int)
            yy,xx=np.where((a[...,2]>100)&(a[...,0]<80)&(a[...,1]<80))
            sel=(yy>520)&(yy<590);x0,x1,y0,y1=xx[sel].min(),xx[sel].max(),yy[sel].min(),yy[sel].max()
            c=tuple(int(v) for v in np.median(a[y0+2:y1-2,x0+2:x1-2].reshape(-1,3),0))
            ImageDraw.Draw(im).rectangle((x0+2,y0+2,x1-2,y1-2),fill=c)
            im=text(im,(x0+4,y0+3),NOTE[1],font(GAL,11),(255,255,255),bitmap=True,spacing=1)
        im.save(os.path.join(H,'work/flow_ko%d.png'%m))
        for t,p in zip(T,pos):
            c=im.crop((p[0],p[1],p[0]+t.ix.shape[1],p[1]+t.ix.shape[0]));t.put_rgb(c,mask=(np.asarray(c).astype(int)!=np.asarray(t.rgb()).astype(int)).any(-1))
        # 나머지 스트림
        for k in range(1,len(S)):
            o=S[k][1];TT=tims_any(o)
            if (m,k) in TR2:
                T2,im,pos=comp2(TT);bx=boxes(im);tr=TR2[(m,k)]
                assert len(bx)==len(tr),(m,k,len(bx),len(tr))
                for b,t_ in zip(bx,tr): im=label(im,b,t_)
                im.save(os.path.join(H,'work/flow_ko%d_%d.png'%(m,k)))
                for t,p in zip(T2,pos):
                    c=im.crop((p[0],p[1],p[0]+t.ix.shape[1],p[1]+t.ix.shape[0]));t.put_rgb(c,mask=(np.asarray(c).astype(int)!=np.asarray(t.rgb()).astype(int)).any(-1))
            for t in TT:
                if t.bpp==8 and t.ix.shape in ((40,256),(64,256)) and m in HEAD: header(t,*HEAD[m])
                if t.bpp==8 and t.ix.shape==(50,144): helpimg(t)
        # 멤버 재조립: 각 스트림을 원래 오프셋에
        blob=bytearray()
        for k,(off,o) in enumerate(S):
            if k==0: o=x
            c=pack(bytes(o));cap=(S[k+1][0]-off) if k+1<len(S) else None
            if cap and len(c)>cap: c=compress(bytes(o),20)
            assert cap is None or len(c)<=cap,(m,k,len(c),cap)
            blob+=bytes(off-len(blob))+c
        out[m]=('raw',bytes(blob))
    # 멤버 50: 제3차 플로차트 바탕·제목·조작 안내
    x,_=member(d,ab,50)
    for t in tims_any(x):
        if t.bpp==8 and t.ix.shape==(40,256): header(t,*HEAD[50])
        if t.bpp==8 and t.ix.shape==(50,144): helpimg(t)
    out[50]=bytes(x)
    return out
if __name__=='__main__':
    build(members(os.path.join(H,'work/ex/C_SMAP.BIN')))
