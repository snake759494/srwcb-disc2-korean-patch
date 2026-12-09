"""t.py 'cmds' : 에뮬 조작. 명령: r N(run) | b btn(tap) | s name(shot) | sv name(save st) | ld name"""
import sys;sys.path.insert(0,'tools')
from emu import Emu
from PIL import Image
import os;e=Emu(int(os.environ.get('EPORT','47311')));sh=[]
for c in sys.argv[1].split(';'):
    a=c.split()
    if not a: continue
    if a[0]=='r': e.run(int(a[1]))
    elif a[0]=='b': e.tap(a[1],4,int(a[2]) if len(a)>2 else 30)
    elif a[0]=='s': e.shot('work/%s%s.png'%(os.environ.get('EPRE',''),a[1]));sh.append(os.environ.get('EPRE','')+a[1])
    elif a[0]=='sv': e(cmd='save',path='D:/ps1/슈로대컴플리트박스디스크2/work/%s.st'%a[1])
    elif a[0]=='ld': e(cmd='load',path='D:/ps1/슈로대컴플리트박스디스크2/work/%s.st'%a[1])
if len(sh)>1:
    ims=[Image.open('work/%s.png'%n).convert('RGB').resize((320,240)) for n in sh]
    m=Image.new('RGB',(320*min(4,len(ims)),240*((len(ims)+3)//4)))
    for i,im in enumerate(ims): m.paste(im,((i%4)*320,(i//4)*240))
    m.save('work/%sgrid.png'%os.environ.get('EPRE',''))
