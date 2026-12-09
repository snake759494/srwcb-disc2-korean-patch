"""vram.py 상태이름 [x y w h bpp 출력 [clutx cluty]] : VRAM 보기"""
import sys,numpy as np
from PIL import Image
def vram(path):
    d=open(path,'rb').read();j=d.find(b'GPURAM[0][0]')+16
    return np.frombuffer(d[j:j+1048576],'<u2').reshape(512,1024)
def rgb(a): 
    a=a.astype(int);return np.stack([(a&31)<<3,(a>>5&31)<<3,(a>>10&31)<<3],-1).astype('uint8')
def idx4(v,x,y,w,h):
    s=v[y:y+h,x:x+w];return np.stack([s>>k&15 for k in(0,4,8,12)],-1).reshape(h,w*4)
if __name__=='__main__':
    v=vram('work/%s.st'%sys.argv[1]);x,y,w,h,b=map(int,sys.argv[2:7]);o=sys.argv[7]
    if b==16: im=Image.fromarray(rgb(v[y:y+h,x:x+w]))
    else:
        i=idx4(v,x,y,w,h)
        if len(sys.argv)>8: cx,cy=int(sys.argv[8]),int(sys.argv[9]);im=Image.fromarray(rgb(v[cy,cx:cx+16])[i])
        else: im=Image.fromarray((i*17).astype('uint8'))
    im.save('work/%s.png'%o)
