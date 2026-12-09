"""scan.py file [min] : FF종료 문자열 후보 나열"""
import sys,os;sys.path.insert(0,os.path.dirname(__file__))
from tbl import dec,CH
def scan(d,mn=3):
    res=[];p=0;n=len(d)
    while p<n:
        # parse backwards-free: try parse from p until FF
        q=p;ok=0;bad=0;g=0
        while q<n and d[q]!=0xFF and q-p<600:
            c=d[q]
            if c>=0xF6:
                q+=1+{0xF6:0,0xF7:0,0xF8:1,0xF9:1,0xFA:0,0xFB:2,0xFC:2,0xFD:2,0xFE:1}[c];continue
            if c>=0xEB:
                if q+1>=n: bad+=9;break
                gi=((c-0xEB)<<8)|d[q+1];q+=2
            else: gi=c;q+=1
            if CH.get(gi) and gi!=0: g+=1
            elif gi!=0: bad+=1
        if q<n and d[q]==0xFF and g>=mn and bad==0:
            res.append((p,dec(d,p)[0]));p=q+1
        else: p+=1
    return res
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read()
    for p,s in scan(d,int(sys.argv[2]) if len(sys.argv)>2 else 3): print(hex(p),s)
