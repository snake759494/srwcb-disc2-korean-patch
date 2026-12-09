"""C_SMAP 재구성: 디스크1 한글판 C_SMAP을 바탕으로 디스크2 그림 멤버 교체"""
import os,sys,struct,glob,importlib;sys.path.insert(0,os.path.dirname(__file__))
from gfx import members,H
from lzpack import pack
from srw_lz import decompress
def build():
    d,ab=members(os.path.join(H,'work/d1k/C_SMAP.BIN'))
    edits={}
    for mod in ['g_menu','g_misc','g_gallery','g_flow','g_plates','g_help']:
        if os.path.exists(os.path.join(H,'tools/%s.py'%mod)) and mod not in os.environ.get('CSSKIP','').split(','):
            m=importlib.import_module(mod);e=m.build((d,ab));edits.update(e);print(mod,sorted(e))
    n=len(ab);head=bytearray(4*n);body=bytearray()
    for i in range(n//2):
        s,e=ab[2*i],ab[2*i+1]
        blob=d[s:e]
        if i in edits and isinstance(edits[i],tuple): blob=edits[i][1]
        elif i in edits:
            new=pack(edits[i]);_,c=decompress(d,s);t=d[c:e]
            nz=next((k for k,b in enumerate(t) if b),len(t))      # 뒤쪽 데이터(둘째 스트림 등) 시작
            if ((c-s)+nz)%2048: t=b''                              # 2048 정렬이 아니면 압축 찌꺼기
            lim=(c-s)+nz if nz<len(t) and nz>0 else (c-s if t else None)
            if t and len(new)>((c-s)+nz if nz>0 else c-s):
                from srw_lz_enc import compress
                new=compress(edits[i],20)
                assert len(new)<=((c-s)+nz if nz>0 else c-s),('멤버 %d 압축이 원래 자리보다 큼'%i,len(new),c-s,nz)
            blob=new+d[s+len(new):e] if t else new
        st=4*n+len(body);body+=blob;en=4*n+len(body)
        struct.pack_into('<I',head,8*i,st-8*i);struct.pack_into('<I',head,8*i+4,en-(8*i+4))
    return bytes(head+body)
if __name__=='__main__':
    open(os.path.join(H,'work/C_SMAP_k.BIN'),'wb').write(build())
