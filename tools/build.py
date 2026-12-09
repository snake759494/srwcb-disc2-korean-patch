"""디스크2 한글판 빌드: python tools/build.py"""
import os,sys,json,re,glob,struct;sys.path.insert(0,os.path.dirname(__file__))
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import ko,font,disc
from ko import enc,KS
from tbl import dec
from srtab import parse,sections,Repl
from lzpack import pack
from srw_lz import decompress
from vm import runs,text
from exetext import sub_strings,terrain
from scan import scan

SRC="Super Robot Taisen - Complete Box (Japan) (Disc 2) (History of Super Robot Wars).bin"
DST="Super Robot Taisen - Complete Box (Korean) (Disc 2) (History of Super Robot Wars).bin"
FONT=0x10208
O=0x8000f800

# ---------- 번역 ----------
TR={}
for f in sorted(glob.glob('work/tr/*.json')):
    TR.update(json.load(open(f,encoding='utf8')))
for f in sorted(glob.glob('work/tr/extra/*.json')):
    TR.update(json.load(open(f,encoding='utf8')))
WID={}
for n in ['bio1','bio2','bio3','robo','lore']:
    for it in json.load(open('work/src/%s.json'%n,encoding='utf8')):
        WID[it['jp']]=it['maxline']
CATW={}
for n,w in [('bio',0),('robo',0),('lore',0)]:
    L=[it['maxline'] for f in glob.glob('work/src/%s*.json'%n) for it in json.load(open(f,encoding='utf8'))]
    CATW[n]=min(max(L),27)
def clean(s): return re.sub(r'\(?〓[0-9A-F]{3}\)?','',s) if False else s
def vlen(x): return len(re.sub(r'\{[^}]*\}','X',x))
def reflow(s,W):
    L=s.split('{F6}');o=[]
    for x in L:
        if o and o[-1] and x and vlen(o[-1])>=W-10 and not re.match(r'[\s　「『\[(・\-*0-9A-Z]',x) and not o[-1].endswith(('.','다.','!','?',':')):
            o[-1]=o[-1]+(' ' if not o[-1].endswith(' ') else '')+x
        else: o.append(x)
    return '{F6}'.join(o)
def wrap(s,W):
    s=reflow(s,W);out=[]
    for line in s.split('{F6}'):
        while len(re.sub(r'\{[^}]*\}','X',line))>W:
            cut=line.rfind(' ',0,W+1)
            if cut<=0: cut=W
            out.append(line[:cut].rstrip());line=line[cut:].lstrip()
        out.append(line)
    return '{F6}'.join(out)
def tr(jp,W=None):
    """원문 → 번역 바이트(FF 제외). 없으면 None"""
    if jp not in TR: return None
    s=TR[jp]
    if W: s=wrap(s,W)
    return enc(s)

# ---------- 한글 사용 집합 ----------
inv={v:k for k,v in KS.items()}
H=set()
for v in TR.values(): H|={KS[c] for c in v if c in KS}
BM={}
for f in ['BMESS2.BIN','BMESS3.BIN','BMESS4.BIN']:
    d=open('work/d1k/'+f,'rb').read();BM[f]=d;i=0
    while i<len(d)-1:
        c=d[i]
        if 0xEB<=c<0xF6:
            g=((c-0xEB)<<8)|d[i+1]
            if g in inv: H.add(g)
            i+=2
        else: i+=1
KARA=set(int(x) for x in open('work/kara_glyphs.txt').read().split())

exe0=open('work/ex/SLPS_020.71','rb').read()
F0=exe0[FONT:FONT+0xB00*32]
blank=lambda g: not any(F0[g*32:g*32+32])

from exetext import root_targets
_R=root_targets(exe0);_ts=sorted(set(t for _,_,t in _R))+[0xc2a4];TABOF={}
for _i,_e,_t in _R:
    for _a in range(_t,min(x for x in _ts if x>_t),4): TABOF[_a]=_i
NOTR=set(int(x) if x!='T' else 'T' for x in os.environ.get('NOTR','').split(',') if x)
LIMIT=set(int(x) for x in os.environ.get('LIMIT','4,5,6,7,8,9,11,12,13,14,21').split(',') if x)  # 전투 UI 고정 길이 필드: 원문 바이트 이하
VLIM=set(range(40,77))-{50,59}
GLIM={78}   # 열 위치가 가장 긴 줄의 글자 수로 정해지는 스크립트: 글자 수를 원문과 같게
VFIT=json.load(open('work/fit/vm_fit.json',encoding='utf8'))
FIT={k:enc(v) for k,v in json.load(open('work/fit/exe_fit.json',encoding='utf8')).items()} if os.path.exists('work/fit/exe_fit.json') else {}
def _glyphs(b):
    i=0
    while i<len(b):
        yield b[i];i+=2 if 0xEB<=b[i]<0xF6 else 1
def build_all():
    out={}
    exe=bytearray(exe0)
    # ----- EXE 목록 문자열 -----
    items=[]  # (참조 항목 목록, 새 바이트)
    S=sub_strings(exe0)+terrain(exe0);by={}
    for e,t in S: by.setdefault(t,[]).append(e)
    LT=[int(x) for x in os.environ.get('LT','0,99999').split(',')]
    for ii,(t,es) in enumerate(sorted(by.items())):
        if t==0xc6fe: continue  # 빈 항목(뒤가 데이터): 그대로 둔다
        s,q=dec(exe0,t)
        n=tr(s) if LT[0]<=ii<LT[1] else None
        if n is not None and TABOF.get(min(es)) in LIMIT:
            if len(n)>q-t-1: n=FIT.get(s)
            if n is not None and os.environ.get('PAD','1')=='1': n=n+bytes(q-t-1-len(n))   # 원문과 같은 바이트 수로 공백 채움
        if n is not None and TABOF.get(min(es),'T') in NOTR: n=None
        items.append((es,(n+b'\xff') if n is not None else bytes(exe0[t:q])))
    ROOTFIX={0:'무유',2:'이동공격발진탑재합체분리변형절단파츠지상공중수중지중정신수리보급설득능력대기',
        24:'전환　　　　고정',23:'모노입체',
        25:'없음{g8F8}　　{g8F9}　　{g8FA}　　{g8FB}　　L1　　R1　　L2　　R2　　시작선택',
        32:'선공후공',37:'범용형비행형지상형',40:'--1P2P',41:'{g8F4}{g8F5}CPU　'}
    for i,v in ROOTFIX.items():
        o=bytes(exe0[0x94a8+4*i+struct.unpack_from('<I',exe0,0x94a8+4*i)[0]:]).split(bytes([255]))[0]
        assert len(enc(v))==len(o),(i,len(enc(v)),len(o))
    for i,v in ROOTFIX.items(): items.append(([0x94a8+4*i],enc(v)+bytes([255])))
    # ----- 메뉴 VM 스크립트 -----
    P=parse(exe0,0xc704,0x30000);ts=sorted(set(t for _,t in P))+[0xf3aa];byv={}
    for e,t in P: byv.setdefault(t,[]).append(e)
    vitems=[];VMNO=set(range(999)) if os.environ.get('VMNO')=='all' else set(int(v) for v in os.environ.get('VMNO','').split(',') if v)
    for i,t in enumerate(ts[:-1]):
        new=bytearray();last=t
        for s,q,gs in runs(exe0,t,ts[i+1]):
            x=text(gs);new+=exe0[last:s]
            n=tr(x) if i not in VMNO else None
            if n is not None and i in VLIM:   # 전투 화면 스크립트: 원문과 같은 바이트 수(글자 위치가 바이트로 계산됨)
                if len(n)>q-s: n=enc(VFIT[x]) if x in VFIT else None
                if n is not None: n=n+bytes(q-s-len(n))
            if n is not None and i in GLIM:
                gn=lambda b:sum(1 for _ in _glyphs(b))
                if gn(n)>len(gs) and x in VFIT: n=enc(VFIT[x])
                n=n+bytes(max(0,len(gs)-gn(n)))
            new+=n if n is not None else exe0[s:q];last=q
        new+=exe0[last:ts[i+1]]
        vitems.append((byv[t],bytes(new)))
    return exe,items,vitems

# 1차: 원본 글리프 참조 수집
ko.USED_ORIG.clear()
build_all()
for v in TR.values(): enc(v)
need=(ko.USED_ORIG|KARA|{0x3FF})   # 0x3FF: 원본 빈칸 글리프(지형 조합 문자열이 사용)
conf=sorted(g for g in need if g in H or 0xA2F<=g<=0xA38)
freeslots=[g for g in range(0x101,0xB00) if blank(g) and g not in H and not 0xA2F<=g<=0xA38]
spare=[g for g in range(0xA2E,0x100,-1) if g not in H and not blank(g) and g not in need]
ko.REMAP={g:spare[i] for i,g in enumerate(conf)}
print('보존 글리프 재배치',len(conf))

# 2차
exe,items,vitems=build_all()
# 지형 조합 문자열(0x9410~0x94a8, 원문 그대로 쓰임): 빈칸 0x3FF는 재배치 칸으로, 한자는 한글로 같은 길이 치환
_TC={0x1f1:'육',0x1b6:'공',0x16f:'지',0x158:'중',0x309:'수',0x50d:'우',0x50e:'주'}
_p=0x941c
while _p<0x94a8:
    b0=exe[_p]
    if b0>=0xEB and b0<0xF6:
        g=((b0-0xEB)<<8)|exe[_p+1]
        if g==0x3FF: exe[_p:_p+2]=ko.g2b(ko.REMAP[0x3FF])
        elif g in _TC: exe[_p:_p+2]=enc(_TC[g])
        _p+=2
    else: _p+=1
# 원문 그대로 남는 EXE 문자열(코드가 직접 참조): 같은 자리, 같거나 짧은 길이로 치환
INPLACE={0x433a:'적 전멸',0x4345:'아군 전멸'}
for _a,_t in INPLACE.items():
    _q=exe0.index(bytes([255]),_a);_b=enc(_t);assert len(_b)<=_q-_a,(hex(_a),_t)
    exe[_a:_q]=_b+bytes(_q-_a-len(_b))
# 디스크1 한글판과 같은 패치: 전투 메시지(BMESS) 관련 값 0x8203 → 0x16b7d
if os.environ.get('BMP','1')=='1':
    assert exe0[0x401b:0x401e]==bytes.fromhex('038200');exe[0x401b:0x401e]=bytes.fromhex('7d6b01')
# 전투 메시지(BMESS) 오프셋 표: 디스크1 한글판 EXE의 수정값을 같은 표(디스크2 0xe4d08)에 이식
_d1=open('work/d1/SLPS_020.70','rb').read();_d1k=open('work/d1k/SLPS_020.70','rb').read()
_S,_E,_D=0x9b8cc,0x9cb87,0xe4d08-0x9b8cc
assert exe0[_S+_D:_E+_D]==_d1[_S:_E]
exe[_S+_D:_E+_D]=_d1k[_S:_E]
# 글꼴
d1k=open('work/d1k/SLPS_020.70','rb').read()[0x1EDB8:0x34DB8]
fnt=bytearray(F0)
for g in H: fnt[g*32:g*32+32]=font.glyph(inv[g])
fnt[0xA2F*32:0xA39*32]=d1k[0xA2F*32:0xA39*32]
for g,n in ko.REMAP.items(): fnt[n*32:n*32+32]=F0[g*32:g*32+32]
for c,g in ko.XIDX.items(): fnt[g*32:g*32+32]=font.glyph(c,dx=1 if c==',' else 0)
if 'font' not in os.environ.get('NO',''): exe[FONT:FONT+len(fnt)]=fnt

# 공간 배치
pools=[]
def addpool(a,b): pools.append([a,b])
def runs_of(sl):
    r=[]
    for g in sl:
        if r and r[-1][1]==g: r[-1][1]=g+1
        else: r.append([g,g+1])
    return [[FONT+a*32,FONT+b*32] for a,b in r]
def alloc(n,pl,mn=0):
    best=None
    for p in pl:
        if p[0]>mn and p[1]-p[0]>=n and (best is None or p[1]-p[0]<best[1]-best[0]): best=p
    if best is None: raise SystemExit('공간 부족 %d'%n)
    a=best[0];best[0]+=n;return a
def place(its,pl,cave):
    its=sorted(its,key=lambda x:-len(x[1]))
    for es,data in its:
        try: a=alloc(len(data),pl,max(es))
        except SystemExit: a=alloc(len(data),cave,max(es))
        exe[a:a+len(data)]=data
        for e in es: struct.pack_into('<I',exe,e,(a-e)&0xFFFFFFFF)
cave=runs_of(freeslots)
for a,b in cave*('font' not in os.environ.get('NO','')): exe[a:b]=b'\0'*(b-a)
LP=[[0xa1e1,0xbd39],[0xbd75,0xbdcf],[0xbddc,0xbdf5],[0xbe32,0xc2a3]]
NO=os.environ.get('NO','')
for a_,b_ in LP: exe[a_:b_]=bytes([255])*(b_-a_)
exe[0xc8b0:0xf3aa]=bytes([255])*(0xf3aa-0xc8b0)
def blocks_of(its):
    """같은 루트 표의 문자열들은 원래 순서대로 한 덩어리(게임이 FF를 세며 순차 탐색할 수 있으므로 끊지 않음)"""
    bl=[]
    for it in its:
        tb=TABOF.get(min(it[0]),'T')
        if bl and bl[-1][0]==tb: bl[-1][1].append(it)
        else: bl.append((tb,[it]))
    return [(b''.join(d for _,d in g),g) for _,g in bl]
PLOG=[]
def put(a,g):
    PLOG.append((TABOF.get(min(g[0][0]),'T') if len(g) and g[0][0] and g[0][0][0]<0xc704 else 'V',hex(a),sum(len(d) for _,d in g)))
    for es,data in g:
        exe[a:a+len(data)]=data
        for e in es: struct.pack_into('<I',exe,e,(a-e)&0xFFFFFFFF)
        a+=len(data)
# 원래 목록 문자열 영역: LP + 0xc2a4 표들 뒤의 문자열 꼬리
_tail=min(t for t in set(x for _,x in sub_strings(exe0)+terrain(exe0)) if t>=0xc2a4)
LP.append([_tail,0xc6fe]);exe[_tail:0xc6fe]=bytes([255])*(0xc6fe-_tail)
VP=[[0xc8b0,0xf3aa]]
# 1) 목록 덩어리: 큰 것부터 LP에 최적 맞춤
lb=sorted(blocks_of(items),key=lambda x:-len(x[0]));rest=[]
for data,g in lb:
    mx=max(max(es) for es,_ in g)
    c=[p for p in LP if p[1]-p[0]>=len(data) and p[0]>mx]
    if not c: rest.append((data,g));continue
    p=min(c,key=lambda p:p[1]-p[0]);put(p[0],g);p[0]+=len(data)
# 2) 남은 목록 덩어리 + 메뉴 스크립트: 큰 것부터 VP·동굴에 최적 맞춤
allx=[(data,g) for data,g in rest]+[(d,[(es,d)]) for es,d in vitems]
allx.sort(key=lambda x:-len(x[0]))
for data,g in allx:
    mx=max(max(es) for es,_ in g)
    # 목록 문자열은 표에서 가까운 곳(VP)만: 동굴(글꼴 영역)은 너무 멀어 전투에서 깨짐
    c=[p for p in (VP+cave if g[0][0][0]>=0xc704 else VP) if p[1]-p[0]>=len(data) and p[0]>mx]
    if not c: raise SystemExit('공간 부족 %d'%len(data))
    p=min(c,key=lambda p:p[1]-p[0]);put(p[0],g);p[0]+=len(data)
print('배치',[x for x in PLOG if x[0]!='V']);print('동굴 남음',sum(b-a for a,b in cave))

out={}
# ----- NAME_* -----
def lz_file(path): return decompress(open(path,'rb').read(),0)[0]
def name_rebuild(d,fn):
    Hs=sections(d,10)+[len(d)]
    Ts=[parse(d,Hs[k],Hs[k+1]) for k in range(10)]
    head=bytearray(40);tabs=bytearray();pool={};body=bytearray();fix=[]
    tpos=[]
    for k in range(10):
        tpos.append(40+len(tabs));tabs+=bytes(4*len(Ts[k]))
    base=40+len(tabs)
    for k in range(10):
        lore=(fn=='NAME_H' and k==9)
        for j,(e,t) in enumerate(Ts[k]):
            s,q=dec(d,t)
            n=tr(s,CATW['lore'] if lore else None)
            x=(n if n is not None else bytes(d[t:q-1]))+bytes([255])
            if x not in pool: pool[x]=base+len(body);body+=x
            fix.append((tpos[k]+4*j,pool[x]))
    out=head+tabs+body
    for k in range(10): struct.pack_into('<I',out,4*k,tpos[k]-4*k)
    for e,t in fix: struct.pack_into('<I',out,e,t-e)
    return bytes(out)
for fn in ['NAME_H','NAME_2','NAME_3','NAME_E']:
    d=open('work/hi/%s.BIN'%fn,'rb').read()
    nd=name_rebuild(d,fn);print(fn,len(nd))
    out['/HISTORY/%s.BIN'%fn]=pack(nd)

# ----- 순차 재구성(표가 맨 앞) -----
def reseq(d,W):
    T=parse(d,0,len(d));ts=sorted(set(t for _,t in T))+[len(d)]
    body=bytearray();mp={}
    head=bytearray(d[:ts[0]])
    for i,t in enumerate(ts[:-1]):
        mp[t]=ts[0]+len(body)
        blob=d[t:ts[i+1]]
        s,q=dec(d,t)
        n=tr(s,W) if s else None
        if n is not None and q<=ts[i+1]: body+=n+b'\xff'+d[q:ts[i+1]]
        else: body+=blob
    mp[len(d)]=ts[0]+len(body)
    for e,t in T: struct.pack_into('<I',head,e,mp[t]-e)
    return bytes(head+body)
out['/H_DEAD.BIN']=reseq(open('work/ex/H_DEAD.BIN','rb').read(),None)

D=open('work/ex/DIC.BIN','rb').read()
ab=[struct.unpack_from('<I',D,4*i)[0]+4*i for i in range(12)]
mem=[]
for i in range(6):
    raw=open('work/dic/%02d.bin'%i,'rb').read()
    if i<3: raw=reseq(raw,[None,CATW['bio'],CATW['robo']][i]);mem.append(pack(raw));print('DIC',i,len(raw))
    else: mem.append(D[ab[2*i]:ab[2*i+1]])
    if i==1: assert len(raw)<=0x19ee8
nd=bytearray(48);pos=48
for i,m in enumerate(mem):
    struct.pack_into('<I',nd,8*i,pos-8*i);pos+=len(m);struct.pack_into('<I',nd,8*i+4,pos-(8*i+4))
out['/DIC.BIN']=bytes(nd)+b''.join(mem)
# 사전 버퍼 0x801e0000 → 0x80120000
for ram in [int(x,16) for x in os.environ.get('DICP','80094fd8,80095170').split(',') if x]:
    o=ram-O;w=struct.unpack_from('<I',exe,o)[0]
    assert w&0xFFFF==0x801e,hex(w);struct.pack_into('<I',exe,o,(w&0xFFFF0000)|0x8012)

# ----- 노래방: 충돌 한자만 재매핑 -----
kd=bytearray(open('work/ex/KARAOKEH.BIN','rb').read())
for p,s in scan(bytes(kd),3):
    t=re.sub(r'\{[^}]*\}','',s)
    if not (len(re.findall(r'[ぁ-んァ-ヶ一-龥]',t))>=3 and len(t)<60): continue
    q=p
    while kd[q]!=0xFF:
        c=kd[q]
        if 0xEB<=c<0xF6:
            g=((c-0xEB)<<8)|kd[q+1]
            if g in ko.REMAP: n=ko.REMAP[g];kd[q]=0xEB+(n>>8);kd[q+1]=n&0xFF
            q+=2
        elif c>=0xF6: q+=1+{0xF6:0,0xF7:0,0xF8:1,0xF9:1,0xFA:0,0xFB:2,0xFC:2,0xFD:2,0xFE:1}[c]
        else: q+=1
out['/KARAOKEH.BIN']=bytes(kd)

# SCEDATA(버추얼 스타디움 맵 스크립트): 승리·패배 조건 문자열 제자리 치환
import enc_jp
_sd=bytearray(open('work/ex/SCEDATA.BIN','rb').read())
for _j,_k in [('敵の全滅','적 전멸'),('味方の全滅','아군 전멸'),('敵のせん滅','적 섬멸'),
    ('設定タ-ン数経過後,残りのユニット数が相手より多い','설정턴 후 잔존 유닛이 상대보다 많음'),
    ('設定タ-ン数経過後,残りのユニット数が相手より少ない','설정턴 후 잔존 유닛이 상대보다 적음')]:
    _a=enc_jp.enc(_j);_b=enc(_k);assert len(_b)<=len(_a),(_k,len(_b),len(_a));_b=_b+bytes(len(_a)-len(_b))
    _n=_sd.count(_a);_sd[:]=bytes(_sd).replace(_a,_b);print('SCEDATA',_k,_n)
out['/SCEDATA.BIN']=bytes(_sd)
import cs_build
out['/C_SMAP.BIN']=cs_build.build()
for f in ['BMESS2.BIN','BMESS3.BIN','BMESS4.BIN','EFFECT.BIN']:
    out['/'+f]=open('work/d1k/'+f,'rb').read()
for k,v in globals().get('EXTRA_FILES',{}).items(): out[k]=v
if os.path.exists('tools/build_extra.py'):
    exec(open('tools/build_extra.py',encoding='utf8').read())
out['/SLPS_020.71']=bytes(exe)
open('work/_kexe.bin','wb').write(bytes(exe))
json.dump({'%X'%k:'%X'%v for k,v in ko.REMAP.items()},open('work/remap.json','w'))
for k in os.environ.get('SKIPF','').split(','):
    out.pop(k,None)
disc.write(SRC,DST,out)
open(DST[:-4]+'.cue','w').write('FILE "%s" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n'%DST)
if os.environ.get('MOVSUB','1')=='1':
    import movsub;print('자막',len(movsub.process(DST)))
print('완료',DST)
