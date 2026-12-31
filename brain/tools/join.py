# Puts the finished frames back into the original video: its black border, subtitles and sound stay.
#   python3 ../brain/tools/join.py original.mp4 OUT 1287 1947 "scene.mp4"
import subprocess as sp,cv2,numpy as np,sys
from shots import *
src,d,a,b,out=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; w=None
for n,f in enumerate(video(src)):
    if n>b: break
    if n<a: continue
    if w is None: w=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{f.shape[1]}x{f.shape[0]}','-r',str(FPS),'-i','-','-ss',f'{a/FPS:.4f}','-t',f'{(b-a+1)/FPS:.4f}','-i',src,'-map','0:v','-map','1:a','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',out],stdin=sp.PIPE)
    f[Y:Y+H,X:X+W]=cv2.imread(f'{d}/{n}.jpg'); w.stdin.write(f.tobytes())
w.stdin.close(); w.wait()
