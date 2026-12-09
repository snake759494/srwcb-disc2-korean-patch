"""H_MOV0 무비 프레임 읽기"""
import sys,os,struct;sys.path.insert(0,os.path.dirname(__file__))
import strinfo as S,mdec as M,mdecimg as MI,numpy as np
B=os.path.join(os.path.dirname(__file__),'..','Super Robot Taisen - Complete Box (Japan) (Disc 2) (History of Super Robot Wars).bin')
L0=23679
MOV=[(1,10131),(10153,13523),(13537,19647),(19665,23205),(23225,26925),(26945,30185),(30201,35381),(35401,38351),(38369,42729),
     (42745,45775),(45793,49653),(49673,53963),(53985,59125),(59145,64335),(64353,71343)]
def frames(k,binp=B):
    a,b=MOV[k];f=open(binp,'rb');cur=[];buf=bytearray();info=None
    for i in range(a,b+12):
        f.seek((L0+i)*2352);s=f.read(2352)
        if not S.is_video(s): continue
        h=S.vhdr(s)
        if h['cur']==0:
            if info is not None: yield cur,info,bytes(buf[:info['nbytes']])
            cur=[];buf=bytearray();info=h
        if info is None: continue
        cur.append(L0+i);buf+=s[56:56+2016]
        if h['cur']==h['cnt']-1:
            yield cur,info,bytes(buf[:info['nbytes']]);info=None
        if i>b and info is None: break
def image(info,bs):
    w,hh=info['w'],info['h'];mw,mh=MI.mb_grid(w,hh)
    h,bl=M.decode_frame(bs,mw*mh*6)
    return MI.decode_image(bl,w,hh,h['qscale'])
