"""글자를 원본에서 잰 상자(폭 w, 높이 h)에 잉크 기준으로 맞춰 그린다"""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
S=96
def fit(t,font,w,h,asp=1,lo=.8,hi=1.1,tmax=.25):
    """asp=화면 픽셀 가로 배율. 폭이 모자라면 장평(lo~hi), 그다음 자간(글자폭의 tmax까지)으로 채운다. (h,실제폭) 0~255"""
    f=ImageFont.truetype(font,S);adv=[f.getlength(c) for c in t]
    def draw(tr):
        W=int(sum(adv)+tr*len(t))+S;im=Image.new('L',(W,S*2));d=ImageDraw.Draw(im);x=S/4
        for c,a in zip(t,adv): d.text((x,S/4),c,255,font=f);x+=a+tr
        return im.crop(im.getbbox())
    im=draw(0);v=h/im.height*asp
    s=min(max(w/(im.width*v),lo),hi)
    tr=max(0,min((w/(v*s)-im.width)/max(1,len(t)-1),S*tmax))
    im=draw(tr);return np.array(im.resize((min(w,round(im.width*v*s)) if s<=lo else round(im.width*v*s),h),Image.BOX)).astype(int)
