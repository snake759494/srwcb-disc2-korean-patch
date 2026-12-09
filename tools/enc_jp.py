import sys,os;sys.path.insert(0,os.path.dirname(__file__))
from tbl import CH
R={}
for g,c in sorted(CH.items(),reverse=True):
    if c: R[c]=g
def enc(s):
    o=bytearray()
    for ch in s:
        g=R[ch]
        if g<0xEB: o.append(g)
        else: o+=bytes([0xEB+(g>>8),g&0xFF])
    return bytes(o)
