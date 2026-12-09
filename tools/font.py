"""EXE 내장 글꼴(0xB00자 x 32B, 16x16 1bpp) 한글화."""
import os,sys;sys.path.insert(0,os.path.dirname(__file__))
from PIL import Image,ImageDraw,ImageFont
from ko import KS,XIDX
H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
FONT_OFF=0x10208;SIZE=0x16000
_F=ImageFont.truetype(os.path.join(H,'work/fonts/Galmuri11.ttf'),12)
def glyph(ch,dx=0,dy=1):
    im=Image.new('1',(16,16),0);d=ImageDraw.Draw(im);d.fontmode='1'
    d.text((dx,dy),ch,font=_F,fill=1)
    out=bytearray()
    for y in range(16):
        w=0
        for x in range(16):
            if im.getpixel((x,y)): w|=0x8000>>x
        out+=bytes([w>>8,w&0xFF])
    return bytes(out)
def build(orig_font,d1k_font):
    f=bytearray(orig_font)
    for c,g in KS.items(): f[g*32:g*32+32]=glyph(c)
    f[0xA2F*32:0xA39*32]=d1k_font[0xA2F*32:0xA39*32]   # ×…↑→↓□△○릭읍 (디스크1 한글판 BMESS 호환)
    for c,g in XIDX.items():
        if c==',': f[g*32:g*32+32]=glyph(c,dx=1)
        else: f[g*32:g*32+32]=glyph(c)
    return bytes(f)
