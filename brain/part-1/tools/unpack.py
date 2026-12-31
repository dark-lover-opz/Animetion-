# puts the programs and the drawings of Part 1 back into a working folder:  python3 unpack.py /home/claude/p2
import sys,os,glob,shutil
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); T=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else '/home/claude/p2'); A=os.path.join(H,'..','art')
for d in ('out','font','vo','lock'): os.makedirs(os.path.join(T,d),exist_ok=True)
for f in glob.glob(H+'/*'):
    if f.endswith('unpack.py') or os.path.isdir(f): continue
    o=os.path.join(T,os.path.basename(f)); open(o,'w').write(open(f).read().replace('/home/claude/p2',T)); shutil.copymode(f,o)
for f in glob.glob(H+'/font/*'): shutil.copy(f,os.path.join(T,'font'))
for f in glob.glob(A+'/**/*.webp',recursive=True):
    x=os.path.relpath(f,A)[:-5]; o=os.path.join(T,'art',x if x.endswith('.jpg') else x+'.png'); os.makedirs(os.path.dirname(o),exist_ok=True); im=Image.open(f); im.save(o,quality=95) if o.endswith('.jpg') else im.save(o,compress_level=1)
e=os.path.join(T,'vo','env.json')
if not os.path.exists(e): open(e,'w').write('{}')   # without the voices the mouths stay closed
print('ready in',T)
