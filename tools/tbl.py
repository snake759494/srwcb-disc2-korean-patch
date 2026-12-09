import json,os
H=os.path.dirname(os.path.abspath(__file__))
_m=json.load(open(os.path.join(H,'..','work','fontmap.json'),encoding='utf8'))
CH={int(k):v for k,v in _m.items()}
CTL={0xF6:0,0xF7:0,0xF8:1,0xF9:1,0xFA:0,0xFB:2,0xFC:2,0xFD:2,0xFE:1}
def dec(b,p=0,end=None,stop_ff=True):
    out=[];n=len(b) if end is None else end
    while p<n:
        c=b[p]
        if c==0xFF:
            if stop_ff: return ''.join(out),p+1
            out.append('{FF}');p+=1;continue
        if c>=0xF6:
            k=CTL[c];out.append('{%02X%s}'%(c,(':'+b[p+1:p+1+k].hex()) if k else ''));p+=1+k;continue
        if c>=0xEB:
            g=((c-0xEB)<<8)|b[p+1];p+=2
        else: g=c;p+=1
        ch=CH.get(g)
        out.append(ch if ch else '〓%03X'%g)
    return ''.join(out),p
