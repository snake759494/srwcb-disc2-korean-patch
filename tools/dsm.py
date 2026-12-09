"""dis.py 주소 길이 | ref 주소 : SCPS 역어셈블 / lui+addiu 참조 찾기"""
import sys,struct
from capstone import *
b=open('work/ex/SLPS_020.71','rb').read();md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS32);md.skipdata=True
O=0x8000f800
def dis(a,n):
    for i in md.disasm(b[a-O:a-O+n],a): print(hex(i.address),i.mnemonic,i.op_str)
def refs(t):
    r=[]
    for o in range(0x800,len(b)-4,4):
        w=struct.unpack_from('<I',b,o)[0];op=w>>26
        if op in(9,0x20,0x21,0x23,0x24,0x25,0x28,0x29,0x2b):
            im=w&0xffff;im=im-65536 if im>32767 else im;rs=w>>21&31
            for k in range(1,12):
                x=struct.unpack_from('<I',b,o-4*k)[0]
                if x>>26==15 and (x>>16&31)==rs:
                    if ((x&0xffff)<<16)+im==t: r.append((o+O,md.disasm(b[o:o+4],o+O).__next__().mnemonic))
                    break
    return r
def jal(t): return [hex(o+O) for o in range(0x800,len(b)-4,4) if struct.unpack_from('<I',b,o)[0]in(0x0c000000|(t&0xfffffff)>>2,0x08000000|(t&0xfffffff)>>2)]
if __name__=='__main__':
    if sys.argv[1]=='ref': print([(hex(a),m) for a,m in refs(int(sys.argv[2],16))])
    elif sys.argv[1]=='jal': print(jal(int(sys.argv[2],16)))
    else: dis(int(sys.argv[1],16),int(sys.argv[2],16))
