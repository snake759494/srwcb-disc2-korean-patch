"""scanexe.py 파일 [시작] : FF 구분 문자열 표 영역 찾기"""
import sys;sys.path.insert(0,'tools')
from jtab import *
OK=set(ONE[0x11:0xEA])|set(TWO)
KANA=set(ONE[0x40:0xE3])|set(TWO)
def dec_ok(s):
    out=[];i=0
    while i<len(s):
        c=s[i]
        if c<0xF0: out.append(ONE[c]);i+=1
        elif c<0xF6 and i+1<len(s): out.append(TWO[(c-0xF0)<<8|s[i+1]]);i+=2
        elif c==0xF6: out.append('/');i+=1
        else: return None
    return ''.join(out)
def scan(e,start=0,minn=3):
    i=start;segs=[]
    while i<len(e):
        j=e.find(b'\xff',i)
        if j<0: break
        s=e[i:j]; t=dec_ok(s)
        ok=t is not None and 0<len(s)<200 and sum(c in KANA for c in t)>=1 and all((c in OK) or c in ' /' for c in t)
        segs.append((i,j,ok,t))
        i=j+1
    reg=[]
    for a,b,ok,t in segs:
        if ok:
            if reg and a-reg[-1][1]<=8: reg[-1][1]=b; reg[-1][2]+=1; reg[-1][3].append((a,t))
            else: reg.append([a,b,1,[(a,t)]])
    return [r for r in reg if r[2]>=minn]
if __name__=='__main__':
    e=open(sys.argv[1],'rb').read()
    for a,b,n,ts in scan(e,int(sys.argv[2],16) if len(sys.argv)>2 else 0):
        print(hex(a),hex(b),n,'|'.join(t for _,t in ts[:8])[:160])
