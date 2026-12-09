"""go.py : 현재 부팅된 에뮬을 메인 메뉴까지 진행 (참조 이미지 비교)"""
import sys,os;sys.path.insert(0,'tools')
from emu import Emu
from PIL import Image
import numpy as np
def sig(p):
    im=Image.open(p).convert('L').resize((64,48))
    return np.asarray(im,dtype=float)
def go(e,ref='work/ref_menu.png',tries=60):
    R=sig(ref)[0:12]
    for i in range(tries):
        e.run(60);e.shot('work/_g%d.png'%e.port)
        S=sig('work/_g%d.png'%e.port)[0:12]
        if np.abs(S-R).mean()<12: e.run(30);return True
        if i%2==1: e.tap('start',4,10)
    return False
if __name__=='__main__':
    e=Emu(int(os.environ.get('EPORT','47311')));print(go(e))
