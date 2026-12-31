# Makes a work folder for the talking scene from the original video and the saved scene.
#   python3 brain/tools/start.py original.mp4 work          then: cd work
import cv2,sys,os,json,shutil
from shots import *
src,out=sys.argv[1:3]; scene=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../scenes/talking'); a,b=min(v[0] for v in S.values()),max(v[1] for v in S.values())
for d in('g','pl'): os.makedirs(f'{out}/{d}',exist_ok=True)
for n,f in enumerate(video(src)):
    if n>b: break
    if n>=a: cv2.imwrite(f'{out}/g/{n}.png',f[Y:Y+H,X:X+W],[cv2.IMWRITE_PNG_COMPRESSION,2])
for k,v in json.load(open(f'{scene}/camera.json')).items():
    json.dump(v,open(f'{out}/pl/{k}.json','w')); p=f'{scene}/{k}.webp'
    if os.path.exists(p): cv2.imwrite(f'{out}/pl/{k}.png',cv2.imread(p))
for f in('frames.json','legs.json'): shutil.copy(f'{scene}/{f}',out)
print('frames',a,'to',b,'are in',out)
