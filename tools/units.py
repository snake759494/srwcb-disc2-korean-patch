"""번역 단위 생성: work/tr/u/<이름>.txt  (키<TAB>원문<TAB>최대폭px)
EXE 창 템플릿({FD:..}로 시작)은 {F7:40 00} 뒤 텍스트 조각만 단위로 뽑는다(키 = 주소#조각번호)."""
import sys,re,os;sys.path.insert(0,'tools')
from jtab import ONE
from scanexe import OK
S1=set(ONE)
TOK=re.compile(r'(\{[^}]*\}|¶)')
def w(line):
    line=re.sub(r'\{[^}]*\}','',line)
    return sum(8 if c in S1 else 12 for c in line)
def maxw(t): return max(w(x) for x in t.split('¶'))
def good(t):
    u=re.sub(r'\{[^}]*\}|¶','',t)
    if not u.strip(): return False
    bad=sum(not(ch in OK or ch in ' Ⅴ') for ch in u)
    return bad<=len(u)*0.2 and not any(ch in u for ch in 'αⅢ')
def runs(t):
    """템플릿 텍스트 조각: (조각번호, 원문)"""
    k=t.find('{F7:40 00}')
    if k<0: return []
    parts=TOK.split(t[k+10:])
    out=[]
    for n,p in enumerate(parts):
        if p and not TOK.fullmatch(p) and good(p) and re.search('[^ 0-9A-Z/()+－ー~?!]',p):
            out.append((n,p))
    return out
def load(f): return [l.rstrip('\n').split('\t',1) for l in open('work/tr/%s.jp.txt'%f,encoding='utf8')]
if __name__=='__main__':
    os.makedirs('work/tr/u',exist_ok=True)
    U={}
    ex=[];tp=[]
    for k,t in load('exe_u'):
        if t.startswith('{FD:'):
            for n,p in runs(t): tp.append(('%s#%d'%(k,n),p,w(p)))
        elif good(t): ex.append((k,t,maxw(t)))
    U['exe_names']=[x for x in ex if int(x[0],16)<0x82000]
    U['exe_sys']=[x for x in ex if int(x[0],16)>=0x82000]+tp
    for f in ['sce','btl','pilot','robot']:
        U[f]=[(k,t,maxw(t)) for k,t in load(f)]
    for f,L in U.items():
        with open('work/tr/u/%s.txt'%f,'w',encoding='utf8') as o:
            for k,t,px in L: o.write('%s\t%s\t%d\n'%(k,t,px))
        print(f,len(L),sum(len(t) for _,t,_ in L))
