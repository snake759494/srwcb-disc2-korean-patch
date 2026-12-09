"""EXE 안 자기상대 u32 오프셋 표 찾기 → 문자열 표"""
import sys,struct;sys.path.insert(0,'tools')
from scanexe import scan,dec_ok
E=open('work/ex/SLPS_007.87','rb').read()
B=0x8002f800
def find_tables(e=E,regions=None):
    if regions is None: regions=scan(e,0x50000)
    starts=set()
    for a,b,n,ts in regions:
        for s,_ in ts: starts.add(s)
    # also allow 'empty' strings: position right after FF
    tabs=[]
    i=0x50000
    n=len(e)//4*4
    while i<n:
        run=[]
        j=i
        while j<n:
            v=struct.unpack_from('<i',e,j)[0]
            t=j+v
            if v>0 and t<len(e) and (t in starts or (e[t-1]==0xff and e[t]!=0)):
                run.append(t); j+=4
            else: break
        if len(run)>=3:
            tabs.append((i,run)); i=j
        else: i+=4
    return tabs
if __name__=='__main__':
    for a,run in find_tables():
        u=sorted(set(run))
        print(hex(a),len(run),'uniq',len(u),hex(min(u)),hex(max(u)))
