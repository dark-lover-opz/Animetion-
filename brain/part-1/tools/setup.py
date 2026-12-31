# puts everything back into the working folders:  python3 setup.py original.mp4
# needs ffmpeg. Afterwards: /home/claude/p2 (engine, places, lengths), /home/claude/p4 (shots), /home/claude/p3/bro (all frames of the film)
import sys,os,glob,shutil,subprocess
from PIL import Image
T=os.path.dirname(os.path.abspath(__file__)); A=os.path.join(T,'..','art'); P2,P3,P4='/home/claude/p2','/home/claude/p3/bro','/home/claude/p4'
for d in (P2+'/out',P2+'/font',P2+'/vo',P2+'/art/bg',P3,P4+'/net',P4+'/hi',P4+'/hc',P4+'/m',P4+'/out'): os.makedirs(d,exist_ok=True)
for f in glob.glob(T+'/*'):
    n=os.path.basename(f)
    if os.path.isdir(f) or n=='setup.py': continue
    shutil.copy(f,(P2 if n in ('eng.py','kit.py','film.py') else P4)+'/'+n)
for f in glob.glob(T+'/font/*'): shutil.copy(f,P2+'/font')
for f in glob.glob(A+'/bg/*.webp'):
    x=os.path.basename(f)[:-5]; o=P2+'/art/bg/'+(x if x.endswith('.jpg') else x+'.png'); im=Image.open(f); im.save(o,quality=95) if o.endswith('.jpg') else im.save(o,compress_level=1)
if not os.path.exists(P2+'/vo/env.json'): open(P2+'/vo/env.json','w').write('{%s}'%','.join('"%s":[]'%k for k in 'g1 f1a f1b g2 f3 g4 d1 g5 d2a d2b d3a d3b g6 d4 g7 f2 g8a g8b'.split()))   # without the voices the mouths stay closed
if len(sys.argv)>1: subprocess.run(['ffmpeg','-loglevel','error','-i',sys.argv[1],'-vf','crop=1519:734:201:63','-start_number','0','-q:v','1',P3+'/%04d.jpg'],check=True)
print('ready')
