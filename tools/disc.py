"""원본 BIN을 복사해 파일 교체. 원래 섹터 수 안이면 제자리, 크면 디스크 끝에 추가."""
import os,sys,struct,shutil;sys.path.insert(0,os.path.dirname(__file__))
from iso import Disc
import cdecc
SEC=2352
def msf(lba):
    a=lba+150;m,s,f=a//4500,(a//75)%60,a%75
    b=lambda x:(x//10<<4)|(x%10)
    return bytes([b(m),b(s),b(f)])
def mksec(lba,data,sub):
    s=bytearray(SEC);s[0]=0;s[1:11]=b'\xff'*10;s[11]=0
    s[12:15]=msf(lba);s[15]=2
    s[16:20]=s[20:24]=bytes([0,0,sub,0])
    s[24:24+len(data)]=data
    return cdecc.fix_sector_mode2form1(s)
def write(src,dst,files):
    """files: {'/NAME.BIN': bytes}"""
    shutil.copyfile(src,dst)
    d=Disc(src);ent={n:(l,sz,dl,dp) for n,l,sz,dl,dp in d.walk()}
    f=open(dst,'r+b');f.seek(0,2);end=f.tell()//SEC
    dirfix=[]
    for n,data in files.items():
        l,sz,dl,dp=ent[n];old=(sz+2047)//2048;new=(len(data)+2047)//2048
        if new>old: l=end;end+=new
        for i in range(new):
            chunk=data[i*2048:(i+1)*2048]
            sub=0x89 if i==new-1 else 0x08
            f.seek((l+i)*SEC);f.write(mksec(l+i,chunk.ljust(2048,b'\0'),sub))
        dirfix.append((dl,dp,l,len(data)))
    # 디렉터리 레코드 갱신
    secs={}
    for dl,dp,l,sz in dirfix:
        s=dl+dp//2048;o=dp%2048
        if s not in secs:
            f.seek(s*SEC);secs[s]=bytearray(f.read(SEC))
        b=secs[s];o+=24
        b[o+2:o+10]=struct.pack('<I',l)+struct.pack('>I',l)
        b[o+10:o+18]=struct.pack('<I',sz)+struct.pack('>I',sz)
    for s,b in secs.items():
        f.seek(s*SEC);f.write(cdecc.fix_sector_mode2form1(b))
    # PVD 볼륨 크기
    f.seek(16*SEC);p=bytearray(f.read(SEC))
    p[24+80:24+88]=struct.pack('<I',end)+struct.pack('>I',end)
    f.seek(16*SEC);f.write(cdecc.fix_sector_mode2form1(p))
    f.close()
