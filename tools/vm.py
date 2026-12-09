"""메뉴 VM 스크립트 토크나이저: 텍스트 모드의 글자 구간 추출"""
import os,sys,re;sys.path.insert(0,os.path.dirname(__file__))
from tbl import CH
TXT={0xF6:0,0xF7:2,0xF8:1,0xF9:1,0xFA:0,0xFB:2,0xFC:2,0xFD:2,0xFE:1}
CMD={0xF0:3,0xF1:2,0xF2:4,0xF3:2,0xF4:1,0xF5:3,0xF6:0,0xF7:2,0xF8:1,0xF9:1,0xFA:0,0xFB:2,0xFC:2,0xFD:2,0xFE:1}
def runs(b,p,end):
    """[(시작,끝,글리프목록)] 텍스트 모드 글자 구간"""
    out=[];mode='T';cur=None
    def close():
        nonlocal cur
        if cur: out.append(tuple(cur));cur=None
    while p<end:
        c=b[p]
        if c==0xFF: close();break
        if mode=='T':
            if c>=0xF6:
                close()
                if c==0xF7: mode='T' if b[p+2]&0x40 else 'C'
                p+=1+TXT[c];continue
            g=((c-0xEB)<<8)|b[p+1] if c>=0xEB else c
            n=2 if c>=0xEB else 1
            if cur is None: cur=[p,p,[]]
            cur[2].append(g);p+=n;cur[1]=p
        else:
            if c==0xF7:
                mode='T' if b[p+2]&0x40 else 'C';p+=3;continue
            p+=1+CMD.get(c,0)
    close()
    return out
def text(gs): return ''.join(CH.get(g) or '〓%03X'%g for g in gs)
