"""2D 갤러리 설정화(C_SMAP 77~198, 291~295) 이름표 한글화"""
import os,sys,json;sys.path.insert(0,os.path.dirname(__file__))
from gfx import *
import cv2
NM={'マサキ':'마사키','リューネ':'류네','ヤンロン':'양롱','テュッティ':'튜티','ミオ':'미오','シュウ':'슈우','フェイルロード':'페일로드',
'テリウス':'테리우스','セニア':'세니아','モニカ':'모니카','プレシア':'프레시아','アハマド':'아흐마드','ゲンナジー':'겐나지','カークス':'카크스',
'ザッシュ':'자슈','サフィーネ':'사피네','ルオゾール':'루오졸','ロドニー':'로드니','エリス':'엘리스','ジョグ':'조그','サイバスター':'사이바스터',
'グランヴェール':'그란벨','ガッデス':'갓데스','ザムジード':'잠지드','ジャオーム':'자옴','ソルガディ／ガディフォール':'솔가디／가디폴',
'／ガディフォール':'／가디폴','ガルガード':'갈가드','ディアブロ':'디아블로','ブローウェル':'블로웰','ノルス':'노르스','ノルス・レイ':'노르스·레이',
'ヴァルシオーネR':'발시오네R','グランゾン':'그란존','ネオ・グランゾン':'네오·그란존','ウィーゾル':'위졸','ウィーゾル改':'위졸 개',
'ナグツァート':'나그차트','ギルドーラ':'길도라','ゴリアテ':'골리아테','バフォーム':'바폼','機装兵':'기장병','グラフドローン':'그라프드론',
'デモンゴーレム':'데몬골렘','ルジャノール改':'루자놀 개','レンファ':'렌파','ナグロッド':'나그로드','ヴァルシオン':'발시온',
'ヴォルクルス（合体）':'볼크루스(합체)','エウリード':'에우리드','デュラクシール':'듀라크실','シロ':'시로','クロ':'쿠로',
'フレキ&ゲリ':'프레키&게리','ランシャオ':'란샤오','チカ':'치카'}
SEQ=[(77,81,'マサキ'),(82,86,'リューネ'),(87,88,'ヤンロン'),(89,92,'テュッティ'),(93,96,'ミオ'),(97,99,'シュウ'),(100,101,'フェイルロード'),
(102,102,'フェイルロード'),(103,104,'テリウス'),(105,107,'セニア'),(108,110,'モニカ'),(111,113,'プレシア'),(114,115,'アハマド'),(116,117,'ゲンナジー'),
(118,118,'カークス'),(119,120,'ザッシュ'),(121,122,'サフィーネ'),(123,124,'ルオゾール'),(125,125,'ロドニー'),(126,127,'エリス'),(128,129,'ジョグ'),
(131,136,'サイバスター'),(137,138,'グランヴェール'),(139,140,'ガッデス'),(141,142,'ザムジード'),(143,144,'ジャオーム'),(145,145,'ソルガディ／ガディフォール'),
(146,146,'／ガディフォール'),(147,148,'ガルガード'),(149,150,'ディアブロ'),(151,151,'ブローウェル'),(152,152,'ノルス'),(153,153,'ノルス・レイ'),
(154,155,'ヴァルシオーネR'),(156,158,'グランゾン'),(159,161,'ネオ・グランゾン'),(162,163,'ウィーゾル'),(164,164,'ウィーゾル改'),(165,166,'ナグツァート'),
(167,168,'ギルドーラ'),(169,170,'ゴリアテ'),(171,172,'バフォーム'),(173,174,'機装兵'),(175,176,'グラフドローン'),(177,177,'デモンゴーレム'),
(178,178,'ルジャノール改'),(179,179,'レンファ'),(180,180,'ナグロッド'),(181,181,'ヴァルシオン'),(182,182,'ヴォルクルス（合体）'),(183,184,'エウリード'),
(185,186,'デュラクシール'),(291,291,'シロ'),(292,292,'クロ'),(293,293,'フレキ&ゲリ'),(294,294,'ランシャオ'),(295,295,'チカ')]
def comp(T):
    im=Image.new('RGB',(640,480));xs=0;pos=[]
    for t in T: im.paste(t.rgb(),(xs,0));pos.append(xs);xs+=t.ix.shape[1]
    return im,pos
def findbox(im,small=False):
    a=np.asarray(im).astype(int);dk=(a.sum(-1)<150).astype(np.uint8)
    er=cv2.erode(dk,np.ones((2,2) if small else (3,3),np.uint8));di=cv2.dilate(er,np.ones((9,25),np.uint8))
    n,l,st,_=cv2.connectedComponentsWithStats(di)
    S=[list(int(v) for v in s) for s in st[1:]]
    c=[s for s in S if (14 if small else 26)<=s[3]<=42 and s[2]>=55]
    if not c: return None
    c.sort(key=lambda s:-s[4]);X,Y,W,Hh,_=c[0]
    for s in S:   # 같은 줄에서 바로 오른쪽에 붙은 조각(예: （合体）)도 포함
        if s is not c[0] and abs(s[1]-Y)<6 and abs(s[3]-Hh)<8 and 0<=s[0]-(X+W)<20: W=s[0]+s[2]-X
    return (X,Y,W,Hh,0)
def relabel(im,box,s):
    X,Y,W,Hh,_=box;x0,y0,x1,y1=X+8,Y+2,X+W-8,Y+Hh-2
    a=np.asarray(im).astype(int)
    dk=(a.sum(-1)<330).astype(np.uint8)
    thick=cv2.dilate(cv2.erode((a.sum(-1)<150).astype(np.uint8),np.ones((3,3),np.uint8)),np.ones((5,5),np.uint8))
    m=np.zeros_like(dk);m[y0:y1,x0:x1]=1
    tm=(dk&m&cv2.dilate(thick,np.ones((7,7),np.uint8))).astype(bool)   # 글자 픽셀
    ys,xs=np.where(tm&thick.astype(bool));ty0,ty1,tx0,tx1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    bg=tuple(int(v) for v in np.median(a[y0:y1,x0:x1][~tm[y0:y1,x0:x1]],0))
    b=a.copy();b[cv2.dilate(tm.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)]=bg
    im=Image.fromarray(b.astype('uint8'))
    rx=tx1
    while rx<639 and abs(a[ty0-2,rx]-np.array(bg)).sum()<30: rx+=1
    from fitx import fit
    cx=(tx0+tx1)/2;half=min(cx-2,639-cx-2,max((tx1-tx0)/2,(rx-tx0-4)/2))
    im,_=fit(im,(tx0,ty0,tx1,ty1),s,NSQ['H'],(0,0,0),'c',maxw=int(2*half),bold=3)
    return im
def build(C):
    d,ab=C;out={}
    for a,b,jp in SEQ:
        for m in range(a,b+1):
            x,_=member(d,ab,m);T=tims(x)
            if not T: continue
            im,pos=comp(T);bx=findbox(im) or findbox(im,True)
            if bx is None: print('이름표 없음',m);continue
            im=relabel(im,bx,NM[jp])
            if m in (77,145,182,293): im.save(os.path.join(H,'work/gal_ko%d.png'%m))
            for t,p in zip(T,pos): t.put_rgb(im.crop((p,0,p+t.ix.shape[1],480)))
            out[m]=bytes(x)
    return out
if __name__=='__main__':
    build(members(os.path.join(H,'work/ex/C_SMAP.BIN')))
