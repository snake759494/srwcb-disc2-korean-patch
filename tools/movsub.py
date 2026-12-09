"""H_MOV0 12~14편(게임 화면 무비) 대사에 한글 자막 덧입히기. 한글판 bin을 제자리 수정."""
import sys,os,struct,io;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,movs,mdec as M,mdecimg as MI
from cdecc import fix_sector_mode2form1
from PIL import Image,ImageDraw,ImageFont
H=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
FONT=os.path.join(H,'NanumSquareNeo-dEb.ttf')
# (시작프레임, 끝프레임, 자막 중심 y, 문장)
SUB={12:[(62,157,140,'료「체인지 겟타-1!! 스위치 온!!」'),
         (158,192,140,'잭「OH! 에브리바디!! 시티의 피플은 미가 구했데스.\nOK 노 프로블럼 네!!」'),
         (203,217,140,'코우지「잭!! 잘했다!!」'),
         (218,224,140,'사야카「너 지금까지 어디서 놀다 온 거야!?」'),
         (225,256,112,'텍사스 맥의 공격  잭「파이어!!」'),
         (257,268,112,'마징가Z의 공격  코우지「광자력 빔!!」'),
         (313,333,140,'미라이「어머, 브라이트! 다행이야, 건강해 보이네」'),
         (338,366,140,'카미유「제타, 갑니다!」'),
         (367,389,112,'Z건담의 반격  카미유「해냈다!」'),
         (422,449,112,'건담의 공격  아무로「그렇게 둘 것 같으냐!!」'),
         (463,484,140,'도즐「디바인 크루세이더즈에…\n영광 있으라──!!!」')],
     13:[(50,79,118,'브라이트「여기 피프스 루나에서 수개월 전부터\n빈발하는 수수께끼의 실종 사건 조사가 이번 목적이다」'),
         (125,138,60,'아무로「가라! 핀 판넬!!」'),
         (139,152,60,'카미유「놔둘까 보냐!!」'),
         (153,168,60,'쥬도「그렇게 쉽게 당할까 보냐!」'),
         (184,199,60,'시브루크「해낼 수 있을까!?」'),
         (204,214,60,'코우「먹어라!!」'),
         (215,222,60,'엘리트병「맞을까 보냐!」'),
         (266,380,135,'료「체인지 겟타-1!! 스위치 온!!」'),
         (381,398,60,'료「겟타아아 빔!!」'),
         (399,415,60,'코우지「브레스트 파이어!!」'),
         (416,429,60,'효마「초전자 요요!!」'),
         (430,449,60,'히로시「고드 바드 체인지!!」'),
         (450,454,60,'히로시「조준 세트!!」'),
         (455,492,60,'「구오오오오옹!!」')],
     14:[(54,88,100,'마사키「…마침 잘 왔다. 손님이다」\n쿠로「응? 아, 동북동, 거리 10킬로!」'),
         (89,130,60,'마사키「가라!! 아카식 버스터!!」'),
         (141,159,60,'튜티「프레키, 게리, 부탁해!!」'),
         (160,183,60,'미오「놔두지 않을 거야!!」'),
         (184,206,100,'류네「무슨 소리야! 지난번 데이트 약속 바람맞혔잖아!」\n마사키「누가 약속했다고!? 네가 멋대로 정해 놓고\n온 거잖아! 난 대답도 안 했다고!」'),
         (207,228,100,'류네「앗!! 시치미 뗄 셈이야!」 류네「어라…그랬나?」'),
         (237,265,60,'류네「받아랏! 크로스 매셔!!」'),
         (266,287,60,'얀롱「간다!!」'),
         (292,321,84,'코우지「재밌군!! 요컨대 저 녀석들은 악당이라 이거지!!\n박살 내 주마!!」'),
         (364,383,60,'코우지「브레스트 파이어!!」'),
         (411,416,60,'벨크루스「가오오오옹!!」'),
         (417,440,80,'료「겟타 드래곤 발진!!」'),
         (441,512,135,'료「체인지 드래곤!! 스위치 온!!」'),
         (513,543,60,'료「샤인 스파아아크!!」'),
         (544,585,60,'마사키「가라앗!! 사이 플래시!!」')]}
SEC=2352;DATA=24;PAY=2016
def layer(text,cy,w=320,h=240):
    f=ImageFont.truetype(FONT,11)
    m=Image.new('L',(w,h));o=Image.new('L',(w,h))
    d=ImageDraw.Draw(m);bb=d.multiline_textbbox((0,0),text,font=f,spacing=2,align='center')
    tw,th=bb[2]-bb[0],bb[3]-bb[1];x=(w-tw)//2-bb[0];y=cy-th//2-bb[1]
    d.multiline_text((x,y),text,font=f,fill=255,spacing=2,align='center')
    ImageDraw.Draw(o).multiline_text((x,y),text,font=f,fill=255,spacing=2,align='center',stroke_width=2,stroke_fill=255)
    return np.array(m)/255.,np.array(o)/255.
def process(binp,log=print):
    fh=open(binp,'r+b');res=[]
    for k,subs in SUB.items():
        L=[(a,b,)+layer(t,y) for a,b,y,t in subs]
        for fi,(secs,info,bs) in enumerate(movs.frames(k,binp)):
            hit=[l for l in L if l[0]<=fi<=l[1]]
            if not hit: continue
            _,_,fill,outl=hit[0];w,hh=info['w'],info['h'];mw,mh=MI.mb_grid(w,hh)
            a=min(1.0,(fi-hit[0][0]+1)/4.0,(hit[0][1]-fi+1)/4.0)
            h,bl=M.decode_frame(bs,mw*mh*6);q=h['qscale']
            img=MI.decode_image(bl,w,hh,q).astype(float)
            comp=img*(1-outl[...,None]*a*0.85);comp=comp*(1-fill[...,None]*a)+255*fill[...,None]*a
            comp=np.clip(comp,0,255).astype(np.uint8)
            ys,xs=np.where(outl>0);tset=set();base=list(bl)
            for mx in range(xs.min()//16,xs.max()//16+1):
                for my in range(ys.min()//16,ys.max()//16+1):
                    i=(mx*mh+my)*6;tset.update(range(i,i+6))
                    base[i:i+6]=MI.encode_macroblock(comp[my*16:my*16+16,mx*16:mx*16+16],q,0,64)
            budget=len(secs)*PAY;nb=None
            for kmax in (999,40,30,24,20,16,13,10,8,6,4,2,1,0):
                nbl=[b if (j in tset or len(b['ac'])<=kmax) else dict(dc=b['dc'],ac=b['ac'][:kmax]) for j,b in enumerate(base)]
                bs2=M.encode_blocks(nbl,q,h['ver'])
                if len(bs2)<=budget: nb=bs2;break
            if nb is None: log('over',k,fi);continue
            for j,lba in enumerate(secs):
                fh.seek(lba*SEC);s=bytearray(fh.read(SEC))
                ch=nb[j*PAY:(j+1)*PAY];s[DATA+32:DATA+32+PAY]=ch+bytes(PAY-len(ch))
                struct.pack_into('<I',s,DATA+12,len(nb))
                fix_sector_mode2form1(s);fh.seek(lba*SEC);fh.write(s)
            res.append((k,fi,kmax))
    fh.close();return res
if __name__=='__main__':
    r=process(sys.argv[1]);print(len(r),[x for x in r if x[2]!=999][:20])
