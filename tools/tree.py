"""EXE 자기상대 표 트리 해석"""
import struct,os,sys;sys.path.insert(0,os.path.dirname(__file__))
from tbl import dec
def u32(b,a): return struct.unpack_from('<I',b,a)[0]
def is_table(b,T):
    if T+4>len(b): return 0
    v=u32(b,T)
    if v==0 or v%4 or v>0x4000: return 0
    n=v//4
    for i in range(n):
        t=T+4*i+u32(b,T+4*i)
        if not (T+v<=t<len(b)): return 0
    return n
def walk(b,T,path=(),out=None,seen=None):
    if out is None: out=[];seen=set()
    n=is_table(b,T)
    for i in range(n):
        e=T+4*i;t=e+u32(b,e)
        p=path+(i,)
        if is_table(b,t) and t not in seen:
            seen.add(t);walk(b,t,p,out,seen)
        else: out.append((p,e,t))
    return out
