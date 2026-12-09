"""0x800DDF00 압축 해제/압축"""
def decomp(src,p=0):
    out=bytearray();fl=0;cnt=0
    def bit():
        nonlocal fl,cnt,p
        if cnt==0:
            fl=src[p];p+=1;cnt=8
        cnt-=1;b=(fl>>7)&1;fl=(fl<<1)&0xff;return b
    while True:
        if bit():
            out.append(src[p]);p+=1;continue
        if bit():
            v=src[p]<<8|src[p+1];p+=2
            dist=0x2000-(v>>3);n=v&7
            if n: n+=2
            else:
                n=src[p];p+=1
                if n==0: return bytes(out),p
                n+=1
        else:
            n=(bit()<<1|bit())+2
            dist=0x100-src[p];p+=1
        s=len(out)-dist
        for i in range(n): out.append(out[s+i])
def comp(data):
    """탐욕적 해시 체인 압축"""
    out=bytearray();bits=[];payload=bytearray()
    res=bytearray()
    # 비트와 바이트를 순서대로 기록: 플래그 바이트는 처음 비트가 필요할 때 자리 잡음
    stream=res;flagpos=[-1];nb=[8]
    def putbit(b):
        if nb[0]==8:
            flagpos[0]=len(stream);stream.append(0);nb[0]=0
        if b: stream[flagpos[0]]|=0x80>>nb[0]
        nb[0]+=1
    def putbyte(x): stream.append(x)
    n=len(data);i=0
    from collections import defaultdict
    H=defaultdict(list)
    def add(j):
        if j+3<=n: H[data[j:j+3]].append(j)
    while i<n:
        bl=0;bd=0
        if i+3<=n:
            cands=H.get(data[i:i+3],[])
            for j in reversed(cands[-256:]):
                d=i-j
                if d>0x1fff: break
                l=0;mx=min(256,n-i)
                while l<mx and data[j+l]==data[i+l]: l+=1
                if l>bl: bl,bd=l,d
                if l==mx: break
        if i+2<=n and bl<2:
            for d in range(1,min(256,i)+1):
                if data[i-d:i-d+2]==data[i:i+2]: bl,bd=2,d;break
        if bl>=2 and bd<=256 and bl<=5:
            putbit(0);putbit(0);l=bl-2;putbit(l>>1);putbit(l&1);putbyte(0x100-bd)
        elif bl>=3:
            putbit(0);putbit(1)
            if bl<=9: v=((0x2000-bd)<<3)|(bl-2);putbyte(v>>8);putbyte(v&255)
            else: v=((0x2000-bd)<<3);putbyte(v>>8);putbyte(v&255);putbyte(bl-1)
        elif bl==2 and bd<=256:
            putbit(0);putbit(0);putbit(0);putbit(0);putbyte(0x100-bd)
        else:
            bl=1;putbit(1);putbyte(data[i])
        for k in range(bl): add(i+k)
        i+=bl
    putbit(0);putbit(1);putbyte(0);putbyte(0);putbyte(0)
    return bytes(res)
