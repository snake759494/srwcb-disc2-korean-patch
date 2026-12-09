"""한국어 → 게임 바이트 인코더. 한글=KS X 1001 순서로 0x101부터(디스크1 한글판과 동일)."""
import os,sys,re;sys.path.insert(0,os.path.dirname(__file__))
from tbl import CH
KS={}
_i=0
for hi in range(0xB0,0xC9):
    for lo in range(0xA1,0xFF):
        KS[bytes([hi,lo]).decode('euc-kr')]=0x101+_i;_i+=1
ONE={}
for g in range(0x100):
    c=CH.get(g)
    if c and g not in ONE.values(): ONE.setdefault(c,g)
ONE.update({' ':0,'　':0,'-':0x11,'ー':0x12,'~':0x13,'〜':0x13,'?':0x14,'!':0x15,'、':0x3a,'・':0x3b,
    '(':0x3c,')':0x3d,'「':0x3e,'」':0x3f,'=':0xe3,'。':0xe4,':':0xe5,'.':0xe6,'『':0xe8,'』':0xe9,'○':0xeb,'×':0xec,'‥':0xf2,'%':0xe,'/':0xf,'+':0x10,"'":0x4,'♥':0xd,'ν':0x05,'·':0x3b,'[':0x3e,']':0x3f,'α':0x03})
# 추가 글리프(0xA68~): 글꼴 빌더가 같은 목록으로 그린다
EXTRA_BASE=0xA68
EXTRA=[',','…','→','←','↑','↓','"','쟈','쟝','챠','훗','윽','줘','뷁','똠','쌰','펭','봬','갸','덴','셰','쳇','퓨','렁','캇']
XIDX={c:EXTRA_BASE+i for i,c in enumerate(EXTRA)}
for c in list(XIDX):
    if c in KS: del XIDX[c]
REV={}
for g,c in sorted(CH.items()):
    if c and len(c)==1: REV.setdefault(c,g)
USED_ORIG=set()
REMAP={}
def oref(g):
    USED_ORIG.add(g);return REMAP.get(g,g)  # 원본 글리프를 참조한 코드(빌더가 보존 처리)
def g2b(g):
    if g<0xEB: return bytes([g])
    return bytes([0xEB+(g>>8),g&0xFF])
class EncErr(Exception): pass
def enc(s):
    o=bytearray();i=0
    while i<len(s):
        if s[i]=='{':
            j=s.index('}',i);t=s[i+1:j];i=j+1
            if t=='n': o.append(0xF6);continue
            if t.startswith('g'): o+=g2b(oref(int(t[1:],16)));continue
            h,_,a=t.partition(':');o.append(int(h,16));o+=bytes.fromhex(a);continue
        if s[i]=='〓' and re.match(r'[0-9A-F]{3}',s[i+1:i+4]):
            g=int(s[i+1:i+4],16);o+=g2b(oref(g) if g>=0x100 else g);i+=4;continue
        c=s[i];i+=1
        if c.islower() and c.isascii() and c not in ONE: c=c.upper()
        if c=='\n': o.append(0xF6)
        elif c in KS: o+=g2b(KS[c])
        elif c in XIDX: o+=g2b(XIDX[c])
        elif c in ONE: o+=g2b(ONE[c])
        elif c in REV: o+=g2b(oref(REV[c]) if REV[c]>=0x100 else REV[c])
        else: raise EncErr('인코딩 불가 %r in %r'%(c,s))
    return bytes(o)
