# joins the shots, writes the white subtitles, adds the sound
import sys,os; sys.path.insert(0,'/home/claude/p2')
import subprocess,numpy as np,sys,json
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from film import SH,FR,AT,VO,TOTAL
OUT=sys.argv[1] if len(sys.argv)>1 else '/home/claude/The Promise part 1.mp4'
D=json.load(open('/home/claude/p2/vo/dur.json')); v={(k,s):AT[s]+a for k,s,a in VO}
C=[(v['g1','s02'],1.75,"before the sky turned red"),(v['g1','s02']+2.5,1.35,"there were two of us"),(v['f1a','s03'],1.55,"if I ever get lost..."),(v['f1b','s03b'],1.75,"will you come and find me?"),(v['g2','s04'],.76,"always"),(v['g2','s04']+.8,1.4,"that's a promise"),(v['f3','s08'],.86,"look out!"),(v['g4','s13'],2.0,"hey! where are you?"),(v['d1','s15'],1.5,"he can't hear you"),(v['g5','s16'],1.6,"what did you do to him?"),(v['d2a','s17'],1.9,"I gave him what you never could"),(v['d2b','s18'],1.05,"power"),(v['d3a','s19'],1.75,"he always stood in your shadow"),(v['d3b','s20'],1.7,"now, you will stand in mine"),(v['g6','s22'],1.5,"I'm not going to fight you"),(v['d4','s23'],1.4,"then you will fall"),(v['g7','s32'],1.33,"I made you a promise!"),(v['f2','s34'],.95,"run"),(v['f1b','s37'],1.75,"will you come and find me?"),(v['g8a','s39'],1.15,"wait for me"),(v['g8b','s39'],1.9,"I'm coming to find you")]
F=ImageFont.truetype('/home/claude/p2/font/m.ttf',33); W,H=1920,1080
def cap(t):   # white letters, same font and size as the brother's film, with a soft dark shadow so they can be read on bright pictures
    m=Image.new('L',(W,120),0); ImageDraw.Draw(m).text((W/2+.5,74),t,font=F,fill=255,anchor='ms'); a=np.asarray(m,np.float32)/255; s=Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)); s1=np.asarray(s.filter(ImageFilter.GaussianBlur(1.6)),np.float32)/255; s2=np.asarray(s.filter(ImageFilter.GaussianBlur(9)),np.float32)/255; return a[...,None],np.clip(s1*.75+s2*.85,0,.85)[...,None]
CP=[(round(a*30),round((a+d)*30),*cap(t),t) for a,d,t in C]
if __name__=='__main__':
    for (_,s,_),n in zip(SH,FR):
        k=int(subprocess.run(['ffprobe','-v','error','-count_frames','-select_streams','v','-show_entries','stream=nb_read_frames','-of','csv=p=0',f'out/{s}.mp4'],capture_output=True,text=True).stdout.strip().strip(',')); 
        if k!=n: print('WRONG LENGTH',s,k,n)
    open('list.txt','w').write(''.join(f"file 'out/{s}.mp4'\n" for _,s,_ in SH))
    r=subprocess.Popen(['ffmpeg','-loglevel','error','-f','concat','-safe','0','-i','list.txt','-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=pc','-pix_fmt','bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE)
    w=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-i','/home/claude/p4/mix.wav','-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','17','-maxrate','24M','-bufsize','48M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart','-shortest',OUT],stdin=subprocess.PIPE)
    n=0; y0=H-70-74
    while True:
        b=r.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        for a,z,A_,S_,t in CP:
            if a<=n<z:
                f=np.frombuffer(b,np.uint8).reshape(H,W,3).copy(); q=f[y0:y0+120].astype(np.float32); o=min(1,(n-a+1)/3,(z-n)/3); q=q*(1-S_*o); q=q*(1-A_*o)+255*A_*o; f[y0:y0+120]=q.clip(0,255).astype(np.uint8); b=f.tobytes()
        w.stdin.write(b); n+=1
    w.stdin.close(); w.wait(); print('frames',n,'of',sum(FR),OUT)
