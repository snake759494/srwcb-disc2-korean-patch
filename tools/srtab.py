import struct
def parse(d,s,end):
    """자기상대 u32 표: 항목 i 목표 = s+4i+v. 목표 최솟값 전까지가 표. [(항목주소,목표)]"""
    T=[];mn=end;i=0
    while s+4*i<mn:
        v=struct.unpack_from('<I',d,s+4*i)[0];t=s+4*i+v
        if not (s<t<=end): break
        T.append((s+4*i,t));mn=min(mn,t);i+=1
    return T
def sections(d,n):
    return [struct.unpack_from('<I',d,4*i)[0]+4*i for i in range(n)]
class Repl:
    """문자열 교체: 같은 원문 위치를 가리키는 모든 항목을 새 위치로. 들어가면 제자리, 아니면 끝에 추가."""
    def __init__(s,d): s.d=bytearray(d);s.tail=bytearray();s.base=len(d);s.pend=[]
    def set(s,entries,old_t,old_len,new):
        if len(new)+1<=old_len:
            s.d[old_t:old_t+old_len]=new+b'\xff'+b'\xff'*(old_len-len(new)-1)
            return
        pos=s.base+len(s.tail);s.tail+=new+b'\xff'
        for e in entries: struct.pack_into('<I',s.d,e,pos-e)
    def out(s): return bytes(s.d+s.tail)
