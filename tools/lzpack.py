import os,sys;sys.path.insert(0,os.path.dirname(__file__))
from srw_lz_enc import compress
from srw_lz import decompress
def pack(b):
    c=compress(b);o,_=decompress(c,0)
    assert o==b,'LZ 왕복 불일치'
    return c
