# The shots that are worked on: name -> first and last frame. For a new part, write its shots here first (tools/check.py cuts finds them).
W,H=1519,734      # size of the picture inside the video
X,Y=201,63        # its top left corner in the 1920 x 860 video
FPS,PAD=30,220    # PAD: extra room around every background, for camera moves
S={'a':(1287,1316),'b':(1317,1349),'c':(1350,1402),'d1':(1403,1438),'d2':(1439,1503),'e':(1504,1560),'f':(1561,1628),'g':(1629,1647),'h':(1654,1682),'i':(1683,1733),'j1':(1734,1840),'j2':(1841,1947)}
# a b e f: gold fighter.  d1 d2 g h i j1 j2: D21.  c: both (legs of D21, tiny gold fighter).  1648-1653: the drawn flash
import subprocess as _sp,numpy as _np
def video(src): # every frame of a video in order. format=gbrp gives the exact colours; without it, and in OpenCV's own reader, they shift a little
    w,h=[int(v) for v in _sp.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0:s=x',src],capture_output=True,text=True).stdout.strip().split('x')[:2]]
    p=_sp.Popen(['ffmpeg','-v','fatal','-i',src,'-vf','format=gbrp','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=_sp.PIPE,bufsize=w*h*3)
    try:
        while True:
            b=p.stdout.read(w*h*3)
            if len(b)<w*h*3: break
            yield _np.frombuffer(b,_np.uint8).reshape(h,w,3).copy()
    finally: p.kill(); p.wait()
