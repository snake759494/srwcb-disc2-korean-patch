"""EXE 텍스트 위치 수집"""
import os,sys,struct,re;sys.path.insert(0,os.path.dirname(__file__))
from tbl import dec
from srtab import parse
ROOT=0x94a8
SUBS=list(range(4,22))+list(range(26,32))+[35,36,38,39]
def u32(b,a): return struct.unpack_from('<I',b,a)[0]
def root_targets(b):
    return [(i,e,t) for i,(e,t) in enumerate(parse(b,ROOT,0x30000))]
def sub_strings(b):
    """하위 표 항목 → 문자열. [(항목주소, 목표)]"""
    R=root_targets(b);ts=sorted(set(t for _,_,t in R))+[0xc2a4]
    out=[]
    for i,e,t in R:
        if i not in SUBS: continue
        end=min(x for x in ts if x>t);n=(end-t)//4
        for k in range(n):
            a=t+4*k;out.append((a,a+u32(b,a)))
    return out
def terrain(b):
    return parse(b,0xc2a8,0x30000)
JP=re.compile(r'[ぁ-んァ-ヶ一-龥]')
