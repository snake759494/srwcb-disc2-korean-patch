"""원문 추출 → work/tr/*.jp.txt  (형식: 키<TAB>원문, 줄바꿈 F6=¶, 기타 제어 {XX:인자})"""
import sys,struct,re;sys.path.insert(0,'tools')
from jtab import *
from reltab import find_tables
def txt(b,i,f7=2):
    j=tend(b,i,f7); return dect2(b,i,j,f7),j
out={}
from scanexe import OK
import re as _r
def good(t):
    u=_r.sub(r'\{[^}]*\}|¶','',t)
    return len(u)>=2 and sum(ch in OK or ch in ' ' for ch in u)>=len(u)-1 and not any(ch in u for ch in 'ⅡⅢα')
# EXE
E=open('work/ex/SLPS_007.87','rb').read()
tabs=find_tables(E)
seen={}
for a,run in tabs:
    for t in run:
        if t not in seen: seen[t]=txt(E,t)[0]
out['exe']=[('%05x'%k,v) for k,v in sorted(seen.items())]
# DIC
for f,nm in (('PILOTDIC','pilot'),('ROBOTDIC','robot')):
    b=open('work/ex/%s.BIN'%f,'rb').read()
    first=min(i+struct.unpack_from('<I',b,i)[0] for i in range(0,64,4) if struct.unpack_from('<I',b,i)[0])
    L=[]
    for i in range(0,first,4):
        v=struct.unpack_from('<I',b,i)[0]
        if v: L.append(('%03d'%(i//4),txt(b,i+v)[0]))
    out[nm]=L
# BTTMES: 블록 안 "FC 08 id16" 메시지
b=open('work/ex/BTT/BTTMES.BIN','rb').read()
L={}
for m in re.finditer(rb'\xfc\x08(..)',b,re.S):
    p=m.end(); t,_=txt(b,p)
    L.setdefault(t,[]).append(p)
out['btl']=[('%05x'%v[0],k) for k,v in L.items()]
# SCE 문자열 풀 (F7은 인자 1바이트)
L={}
for c in [68,69,70,71,72,73,96]:
    s=open('work/dec/sce%03d.bin'%c,'rb').read()
    scr=min(struct.unpack_from('<16I',s,0))
    i=0x40
    while i<scr:
        j=tend(s,i,0)
        if j>scr: break
        t=dect2(s,i,j,0)
        if j>i and good(t) and not _r.search("{F[A-E]",t): L.setdefault(t,'%d_%04x'%(c,i))
        i=j+1
out['sce']=[(v,k) for k,v in L.items()]
for k,v in out.items():
    with open('work/tr/%s.jp.txt'%k,'w',encoding='utf8') as f:
        for a,t in v: f.write('%s\t%s\n'%(a,t))
    print(k,len(v),sum(len(t) for _,t in v))
