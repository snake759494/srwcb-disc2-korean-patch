"""원문 문자표"""
import os
H=os.path.dirname(os.path.abspath(__file__))+'/../work/tbl/'
ONE=(' ⅡⅢα▶Ⅴrmkbxt▼♥%/+ー－~?!ABCDEFGHIJ'
 'KLMNOPQRSTUVWXYZ0123456789、・()「」'
 'ぁあぃいぅうぇえぉおかがきぎくぐけげこごさざしじすずせぜそぞただ'
 'ちぢっつづてでとどなにぬねのはばぱひびぴふぶぷへべぺほぼぽまみむ'
 'めもゃやゅゆょよらりるれろわをんァアィイゥウェエォオカガキギクグ'
 'ケゲコゴサザシジスズセゼソゾタダチヂッツヅテデトドナニヌネノハバ'
 'パヒビピフブプヘベペホボポマミムメモャヤュユョヨラリルレロワヲン'
 'ヴヵヶ＝。：．±『』○×ⓂⓅⒷⓇ')
assert len(ONE)==240,len(ONE)
TWO=''.join(open(H+'k%d.txt'%i,encoding='utf8').read().replace('\n','') for i in range(6))
def dec(b,i=0,end=None):
    """제어코드는 {xx}로"""
    out=[];n=len(b) if end is None else end
    while i<n:
        c=b[i]
        if c<0xF0: out.append(ONE[c]);i+=1
        elif c<0xF6 and i+1<n: out.append(TWO[(c-0xF0)<<8|b[i+1]]);i+=2
        else: out.append('{%02X}'%c);i+=1
    return ''.join(out)
ARGS={0xF6:0,0xF7:2,0xF8:1,0xF9:1,0xFA:0,0xFB:2,0xFC:2,0xFD:2,0xFE:1}
def dect(b,i=0,end=None):
    """번역용 토큰화: F6=¶, 제어코드는 {FC:01 02} 형식"""
    out=[];n=len(b) if end is None else end
    while i<n:
        c=b[i]
        if c<0xF0: out.append(ONE[c]);i+=1
        elif c<0xF6 and i+1<n: out.append(TWO[(c-0xF0)<<8|b[i+1]]);i+=2
        elif c==0xF6: out.append('¶');i+=1
        elif c in ARGS:
            a=ARGS[c]; out.append('{%02X%s}'%(c,(':'+b[i+1:i+1+a].hex(' ')) if a else ''));i+=1+a
        else: out.append('{%02X}'%c);i+=1
    return ''.join(out)
def tend(b,i,f7=2):
    """토큰 단위로 걸어서 FF(끝) 위치"""
    while b[i]!=0xFF:
        c=b[i]
        if 0xF0<=c<0xF6: i+=2
        elif c in ARGS: i+=1+(f7 if c==0xF7 else ARGS[c])
        else: i+=1
    return i
def dect2(b,i,end,f7=2):
    A=dict(ARGS);A[0xF7]=f7
    out=[];n=end
    while i<n:
        c=b[i]
        if c<0xF0: out.append(ONE[c]);i+=1
        elif c<0xF6: out.append(TWO[(c-0xF0)<<8|b[i+1]]);i+=2
        elif c==0xF6: out.append('¶');i+=1
        else:
            a=A.get(c,0); out.append('{%02X%s}'%(c,(':'+b[i+1:i+1+a].hex(' ')) if a else ''));i+=1+a
    return ''.join(out)
