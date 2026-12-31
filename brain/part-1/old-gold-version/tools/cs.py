# contact sheet of finished shots: cs.py out.jpg step shot[,shot]
import sys,subprocess,numpy as np,cv2
st=int(sys.argv[2]); L=[]; w,h=384,216
for s in sys.argv[3].split(','):
    b=subprocess.run(['ffmpeg','-loglevel','error','-i',f'/home/claude/p2/out/{s}.mp4','-vf',f"select='not(mod(n,{st}))',scale={w}:{h}",'-vsync','0','-pix_fmt','bgr24','-f','rawvideo','-'],capture_output=True).stdout; F=np.frombuffer(b,np.uint8).reshape(-1,h,w,3)
    for i,f in enumerate(F): f=f.copy(); cv2.putText(f,f'{s} {i*st/30:.1f}',(4,14),0,.45,(255,255,255),1); L.append(f)
c=5
while len(L)%c: L.append(np.zeros((h,w,3),np.uint8))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(L[i:i+c]) for i in range(0,len(L),c)]))
