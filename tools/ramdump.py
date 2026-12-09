import sys;sys.path.insert(0,'tools')
from emu import Emu
e=Emu(int(sys.argv[2]) if len(sys.argv)>2 else 47311);open(sys.argv[1],'wb').write(b''.join(e.read(0x80000000+i,65536) for i in range(0,2097152,65536)))
