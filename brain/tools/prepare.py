# Makes the three layers of every frame: BG (clean background), CH (the character in his new colours, cut out), SK (plain skin colour), and Mo3 (a mouth that must stay on top of a light).
#   python3 prepare.py 1310,1600     these frames
#   python3 prepare.py 0/2           every second frame; run 0/2 and 1/2 side by side to use two processor cores
import sys,os,time,json,re
from cutout import *; from colors import *
P={m[0]:json.loads(m[1]) for m in re.findall(r'(?m)^(\w+): (\{.*\}),?$',open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../characters/heads.js')).read())}; F=json.load(open('frames.json'))
def tp(q,A): return (np.array(q,float)@A[:,:2].T+A[:,2])
def poly(shape,qs,A):
    z=np.zeros(shape,np.uint8)
    for q in qs: cv2.fillPoly(z,[(tp(q,A)*8).round().astype(np.int32)],1,shift=3)
    return z
def erase(o,z): # rub out thin lines inside z
    if not z.any(): return o
    ys,xs=np.where(z>0); x0,x1,y0,y1=max(0,xs.min()-20),xs.max()+20,max(0,ys.min()-20),ys.max()+20; c=np.clip(o[y0:y1,x0:x1],0,255).astype(np.uint8); L=cv2.cvtColor(c,cv2.COLOR_RGB2GRAY); bh=cv2.morphologyEx(L,cv2.MORPH_CLOSE,el(17)).astype(int)-L; m=((bh>7)&(z[y0:y1,x0:x1]>0)).astype(np.uint8); m=cv2.dilate(m,el(5))&cv2.dilate(z[y0:y1,x0:x1],el(3)); r=cv2.inpaint(c,m,4,cv2.INPAINT_TELEA).astype(np.float32); o=o.copy(); w=cv2.GaussianBlur(m.astype(np.float32),(0,0),.7)[...,None]; w=np.maximum(w,m[...,None]); o[y0:y1,x0:x1]=o[y0:y1,x0:x1]*(1-w)+r*w; return o
def slit(f,o,boxes,A):
    b,g,r=[f[...,i].astype(int) for i in range(3)]; v=f.max(2).astype(int); gm=(((b-r<42)&(v<135))|((b-r<.12*np.maximum(b,1))&(v<236))).astype(np.uint8)
    for bx in boxes:
        x0,y0,x1,y1=bx; z=poly(gm.shape,[[[x0-6,y0-6],[x1+6,y0-6],[x1+6,y1+6],[x0-6,y1+6]]],A); m=cv2.morphologyEx(cv2.morphologyEx(gm&z,cv2.MORPH_CLOSE,el(9)),cv2.MORPH_OPEN,el(13)); n,l,st,c=cv2.connectedComponentsWithStats(m)
        if n<2: continue
        k=1+int(np.argmax(st[1:,4])); m=(l==k).astype(np.uint8); cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); m[:]=0; cv2.drawContours(m,cs,-1,1,-1); w,h=st[k,2],st[k,3]; cx,cy=c[k]
        if h<14: continue
        big=lambda q,s=.8:cv2.GaussianBlur(q.astype(np.float32),(0,0),s)[...,None]; ins=cv2.erode(m,el(11)); up=np.zeros_like(m); (ex,ey),_,an=cv2.fitEllipse(max(cs,key=len)); I=big(ins); o=o*(1-I)+np.array([57,55,68],np.float32)*I
        mid=np.zeros_like(m); cv2.ellipse(mid,(int(cx*8),int((cy+h*.05)*8)),(int(w*.34*8),int(h*.32*8)),an-90 if abs(an-90)>4 else 0,0,360,1,-1,shift=3); q=big(mid&ins,1.2); o=o*(1-q)+np.array([78,77,95],np.float32)*q
        sh=np.zeros_like(m); off=np.float32([[1,0,0],[0,1,h*.17]]); sh=(ins>0)&(cv2.warpAffine(ins,off,(m.shape[1],m.shape[0]))==0); q=big(sh); o=o*(1-q)+np.array([36,34,46],np.float32)*q # the lid throws a small shadow
        pu=np.zeros_like(m); pw,ph=max(3.,w*.040),h*.36; pts=[(cx+pw*np.sin(t)*abs(np.sin(t))**.4,cy-ph*np.cos(t)) for t in np.linspace(0,2*np.pi,40,endpoint=False)]; cv2.fillPoly(pu,[(np.array(pts)*8).astype(np.int32)],1,shift=3); q=big(pu&m); o=o*(1-q)+np.array([8,6,12],np.float32)*q
        gl=np.zeros_like(m); cv2.ellipse(gl,(int((cx+w*.11)*8),int((cy-h*.13)*8)),(int(max(3,w*.055)*8),int(max(2.4,h*.07)*8)),-14,0,360,1,-1,shift=3); q=big(gl); o=o*(1-q)+255*q
    return o
def untail(f,a): # take the three old tails away: every painted piece between ink lines belongs to a leg or to a tail
    h,s,v=cv2.split(cv2.cvtColor(f,cv2.COLOR_BGR2HSV)); L=f.max(2); ink_=((L<92)|(cv2.morphologyEx(L,cv2.MORPH_CLOSE,el(11)).astype(int)-L>44)); q=((a>.5)&~ink_).astype(np.uint8); q[:,:700]=0; q=cv2.erode(q,np.ones((2,2))); n,l,st,c=cv2.connectedComponentsWithStats(q,connectivity=4); T=[k for k in range(1,n) if c[k][0]>1238 and st[k,4]<60000]; G=[k for k in range(1,n) if k not in T and st[k,4]>30]
    t=np.isin(l,T).astype(np.uint8); g=np.isin(l,G).astype(np.uint8); dt=cv2.distanceTransform(1-t,cv2.DIST_L2,5); dg=cv2.distanceTransform(1-g,cv2.DIST_L2,5); w=np.clip(dt-dg+1.2,0,1); w[:,:700]=1; w[(dg>9)&(np.arange(f.shape[1])[None]>700)]=0; return a*w.astype(np.float32)
def smallbg(f,b,a): m=cv2.GaussianBlur(cv2.dilate((a>.05).astype(np.uint8),el(7)).astype(np.float32),(0,0),1.2); m[:,700:]=1; m=m[...,None]; return f*(1-m)+b*m
def Hmask(rgb,A,p,dd=None): # the old H light
    r,g,b=[rgb[...,i] for i in range(3)]; x,y,s=p['X']; w=480*s; yb=p.get('Hb',y+w*.95); box=poly(r.shape,[[[x-w*1.0,y-w*.95],[x+w*1.0,y-w*.95],[x+w*1.0,yb],[x-w*1.0,yb]]],A); wh=((np.minimum(g,b)>228)&(r>238)).astype(np.uint8)&box; n,l,st,c=cv2.connectedComponentsWithStats(cv2.morphologyEx(wh,cv2.MORPH_OPEN,el(3))); 
    if n<2: return np.zeros_like(box)
    cc=tp([[x,y]],A)[0]; keep=[k for k in range(1,n) if st[k,4]>120*s*s*4 and np.hypot(c[k][0]-cc[0],c[k][1]-cc[1])<w*.55]; q=np.isin(l,keep).astype(np.uint8); ex=r-np.maximum(g,.36*b); red=((ex>70)&(r>140)|(ex>14)&(r>195)&(b>90)).astype(np.uint8); red=(red if dd is None else red&(dd>34).astype(np.uint8))|q
    rest=red&(1-cv2.dilate(q,el(int(26*s)|1 if s>.5 else 9)))&(1-q); nn,ll,ss_,_c=cv2.connectedComponentsWithStats(rest); wide=[j for j in range(1,nn) if ss_[j,2]>(46 if s<.5 else 120*s) and ss_[j,1]>cc[1]]; red=red&(1-np.isin(ll,wide).astype(np.uint8))
    for _ in range(int(60*s)+26): q=cv2.dilate(q,np.ones((3,3),np.uint8))&red&box
    q=cv2.dilate(cv2.morphologyEx(q,cv2.MORPH_CLOSE,el(5)),el(7 if s>.5 else 5))
    if s<.5: # stop at the chest line: read its height on both sides of every tip
        yc=int(cc[1]+300*s); tip=q.copy(); tip[:yc]=0; nn,ll,st2,_c=cv2.connectedComponentsWithStats(tip); hotl=((r-np.maximum(g,.36*b))>70)&(r>130)
        for j in range(1,nn):
            x0,y0,w0,h0=st2[j][:4]; xm=x0+w0/2; ys_=[]
            for xx in list(range(int(xm)-26,int(xm)-13,2))+list(range(int(xm)+14,int(xm)+27,2)):
                col=np.where(hotl[yc:y0+h0+26,min(max(xx,0),hotl.shape[1]-1)])[0]
                if len(col): ys_.append((xx,yc+col[0]))
            if len(ys_)>4:
                Lf=[y for x,y in ys_ if x<xm]; Rt=[y for x,y in ys_ if x>xm]; yl=np.median(Lf or Rt); yr=np.median(Rt or Lf); xs_=np.arange(x0,x0+w0); lim=yl+(yr-yl)*(xs_-(xm-20))/40
                for x,l in zip(xs_,lim): q[int(max(l-2,yc)):,x]=0
    return q
def clean(rgb,o,a,pl,wide=0): # the soft pink rim of the light takes the colour of the light itself, and only its softness stays
    r,g,b=[rgb[...,i] for i in range(3)]; ins=(a>.02).astype(np.uint8); out=1-ins; band=(cv2.dilate(out,el(13))>0)&(ins>0); good=(ins>0)&(b>r+22)&(g>140)&(b>205); pk=band&~good&(r>b-26)&(r>105)&(r-g<(999 if wide else 120))&(cv2.dilate(good.astype(np.uint8),el(15))>0)
    if pk.sum()<20: return o,a
    pk=cv2.dilate(pk.astype(np.uint8),el(3)).astype(bool)&band&~good&(r>90)&(b>r-(160 if wide else 90)); _,lb=cv2.distanceTransformWithLabels(1-good.astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); ys,xs=np.where(good); ids=np.zeros(lb.max()+1,int); ids[lb[ys,xs]]=np.arange(len(ys)); q=ids[lb[pk]]; src=(ys[q],xs[q]); gl=g[src]; gp=pl[...,1][pk]; al=np.clip((g[pk]-gp)/np.maximum(gl-gp,25),0,1); o=o.copy(); a=a.copy(); o[pk]=o[src]; a[pk]=np.minimum(a[pk],al); return o,a
def tips(rgb,o,A,p): # rub out the ends of the old light that stand on the chest line
    cx,cy=tp([p['X'][:2]],A)[0]; x0,x1=int(cx-70),int(cx+80); y0,y1=int(cy+70),int(cy+215); q=np.clip(o[y0:y1,x0:x1],0,255); r,g,b=[q[...,i] for i in range(3)]; c=((g-r>62)&(g>105)|((r+g+b>480))).astype(np.uint8); ln=cv2.morphologyEx(c,cv2.MORPH_OPEN,np.ones((2,17),np.uint8)); top=np.where(ln.any(0),ln.argmax(0),999)
    d=c&(1-cv2.dilate(ln,np.ones((3,1),np.uint8))); nn,l,st,_=cv2.connectedComponentsWithStats(d); z=np.zeros_like(c)
    for j in range(1,nn):
        x,y,w,h,ar=st[j]
        if ar<12 or w>20 or abs(x+w/2-(cx-x0))>42: continue
        t=np.median(top[x:x+w])
        if t<999 and y+h<=t+5 and y+h>t-14: z|=(l==j).astype(np.uint8)
    if not z.any(): return o
    lim=np.arange(c.shape[0])[:,None]; cols=np.where(cv2.dilate(z,np.ones((1,15),np.uint8)).any(0))[0]; good=[x for x in range(c.shape[1]) if x not in set(cols) and top[x]<999]; t2=np.interp(np.arange(c.shape[1]),good,top[good]) if len(good)>10 else top; ab=(lim<np.minimum(t2,999)[None]-1).astype(np.uint8); z=cv2.dilate(z,el(13))&ab; keep=(1-ab)|(0*z); u=q.astype(np.uint8); fill=cv2.inpaint(u,z|(1-ab),4,cv2.INPAINT_TELEA); w=np.maximum(z,cv2.GaussianBlur(z.astype(np.float32),(0,0),1.)*ab)[...,None]; o=o.copy(); o[y0:y1,x0:x1]=o[y0:y1,x0:x1]*(1-w)+fill*w; return o
def one(n):
    k=K.get(n); f=rd(n); rgb=f[...,::-1].astype(np.float32); H_,W_=f.shape[:2]
    if k=='i': r,g,bl=[rgb[...,i] for i in range(3)]; kp=1-ss(20,60,bl-r)*ss(0,1,bl-r); o=purple(rgb,np.clip(kp,0,1)*ss(20,70,r)); return f,np.dstack([o,np.full((H_,W_),255.)]),np.zeros((184,380,3))
    m=rough(f,k); _q=P.get(F[str(n)][0],{}); m=np.maximum(m,cv2.dilate(poly(m.shape,_q.get('del',[]),np.array(F[str(n)][1],float)),el(9))) if F[str(n)][0]=='g3' else m; b,pl=bg(n,f,k,m); r,g,bl=[rgb[...,i] for i in range(3)]; pose,A=F[str(n)]; A=np.array(A,float); p=P.get(pose,{}); kp=None; so=poly(m.shape,[[[x0,y0],[x1,y0],[x1,y1],[x0,y1]] for x0,y0,x1,y1 in p.get('kb',[])]+(p['skin'][:1]+p.get('torso',[]) if p.get('H') else []),A)&m; a=matte(f,pl,m,k,so)
    if k=='c':
        o=gold(rgb,'e'); d=lines(purple(rgb),rgb,a); o[:,W_//2:]=d[:,W_//2:]; a=untail(f,a); hr=((r>195)&(g<66)&(r-bl>105)).astype(np.uint8); hr[70:]=0; hr[:,:1060]=0; hr[:,1200:]=0; a=np.maximum(a,cv2.GaussianBlur(cv2.dilate(cv2.morphologyEx(hr,cv2.MORPH_OPEN,el(3)),el(5)).astype(np.float32),(0,0),.7)); b=smallbg(f,b,a)
    elif k in 'abef':
        KB=lambda L:cv2.GaussianBlur(poly(a.shape,[[[x0,y0],[x1,y0],[x1,y1],[x0,y1]] for x0,y0,x1,y1 in L],A).astype(np.float32),(0,0),1.2) if L else 0*a; kb=KB(p.get('kb',[])); ke=KB(p.get('kb',[])[:2]); km=KB(p.get('kb',[])[2:]); V=f.max(2).astype(np.float32); sat=(bl-r)/np.maximum(bl,1); kp=np.maximum(ke*(1-ss(.26,.36,sat))*(1-ss(110,150,V)),km*(1-ss(.20,.34,sat))*(1-ss(200,218,V))); kp=np.maximum(kp,kb*(1-ss(-.02,.05,sat))*(1-ss(225,240,f.max(2).astype(np.float32)))) 
        if k in 'ae': dk=cv2.morphologyEx((V<74).astype(np.uint8),cv2.MORPH_OPEN,el(11)); kp=np.maximum(kp,cv2.GaussianBlur(cv2.dilate(dk,el(3)).astype(np.float32),(0,0),.8))
        o=gold(rgb,k,kp)
        if p.get('slit'): o=slit(f,o,p['kb'][:2],A)
    else:
        kp=ss(-26,-6,r-bl)*ss(95,125,g)*(1-ss(50,75,r-g)); Hm=None; src=rgb
        if p.get('H'):
            Hm=Hmask(rgb,A,p,np.abs(f.astype(np.float32)-pl).max(2)); s=p['X'][2]; near=cv2.GaussianBlur(cv2.dilate(Hm,el(int(70*s)|1)).astype(np.float32),(0,0),12*s); ex=np.clip(r-np.maximum(g+4,.36*bl),0,255); soft=near*(1-ss(80,120,ex)); src=rgb.copy(); src[...,0]=r-ex*soft; kp=kp*(1-(Hm>0)); src[Hm>0]=(4,40,90)
        ed2=(cv2.dilate((a<.5).astype(np.uint8),el(9))>0); ex_=np.clip(src[...,0]-np.maximum(g,.36*bl),0,255); src=src.copy(); src[...,0]-=ex_*ed2*(1-ss(70,110,ex_))
        if k in('d1','d2'): ed=(cv2.dilate((a<.5).astype(np.uint8),el(13))>0)&(g<95); src=src.copy(); src[...,0]=np.where(ed,np.minimum(src[...,0],np.maximum(g,.36*bl)+14),src[...,0])
        o=lines(purple(src,kp),src,a)
        if Hm is not None and Hm.any():
            low=Hm&poly(a.shape,[[[p['X'][0]-300,p['X'][1]+250*s],[p['X'][0]+300,p['X'][1]+250*s],[p['X'][0]+300,p['X'][1]+700*s],[p['X'][0]-300,p['X'][1]+700*s]]],A)
            if low.any(): ys,xs=np.where(low>0); x0,x1,y0,y1=max(0,xs.min()-25),xs.max()+25,max(0,ys.min()-25),ys.max()+25; o=np.clip(o,0,255); o[y0:y1,x0:x1]=cv2.inpaint(o[y0:y1,x0:x1].astype(np.uint8),cv2.dilate(low,el(5))[y0:y1,x0:x1],5,cv2.INPAINT_TELEA)
    if k=='a': mt=cv2.dilate((a>.05).astype(np.uint8),el(15)); b=cv2.GaussianBlur(mt.astype(np.float32),(0,0),1.6)[...,None]; b=f*(1-b)+pl*b
    if k=='j1': mt=cv2.dilate(((a>.05)|(Hm>0)).astype(np.uint8),el(13)); b=cv2.GaussianBlur(mt.astype(np.float32),(0,0),1.6)[...,None]; b=f*(1-b)+pl*b
    if k in('d1','d2','g','h','j1','j2'): o,a=clean(rgb,o,a,pl[...,::-1].astype(np.float32),k=='d2')
    if k=='j1': o=tips(rgb,o,A,p)
    # plain skin colour everywhere, taken from the clean shadow side of the skin
    hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV); L=cv2.cvtColor(np.clip(o,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY); cl=cv2.morphologyEx(L,cv2.MORPH_CLOSE,el(15)); ok=(a>.98)&(hsv[...,1]>(112 if k in 'abef' else 175))&(hsv[...,2]>40)&(cl.astype(int)-L<5)&((r-np.maximum(g,.36*bl))<14)
    if k in 'abef': ok&=(bl-r>40)
    if k not in 'abcef' and p.get('H'): ok&=(cv2.dilate(Hm,el(9))==0)
    ok=cv2.erode(ok.astype(np.uint8),el(5)).astype(np.float32); sm=cv2.resize(o*ok[...,None],(380,184),interpolation=cv2.INTER_AREA); sw=cv2.resize(ok,(380,184),interpolation=cv2.INTER_AREA); S=None; den=None
    for sg,wt in ((6,1.),(22,.05),(80,.002)): x=cv2.GaussianBlur(sm,(0,0),sg); y=cv2.GaussianBlur(sw,(0,0),sg); S=x*wt if S is None else S+x*wt; den=y*wt if den is None else den+y*wt
    S=S/(den[...,None]+1e-9)
    if k not in 'abcef' and p.get('H') and Hm.any():
        Sf=cv2.resize(S.astype(np.float32),(W_,H_)); hm=cv2.GaussianBlur(Hm.astype(np.float32),(0,0),1.)[...,None]; hm=hm*(1-cv2.GaussianBlur(low.astype(np.float32),(0,0),1.)[...,None]); o=o*(1-hm)+Sf*hm; w0=a*(Hm==0); den=cv2.GaussianBlur((Hm==0).astype(np.float32),(0,0),14*max(.4,s)); frac=cv2.GaussianBlur(w0,(0,0),14*max(.4,s))/(den+1e-3); a=np.where((Hm>0)&(so==0),np.where(low>0,ss(.4,.6,frac),ss(.6,.8,frac)),a)
    if p.get('er'): o=erase(o,poly(a.shape,p['er'],A))
    if p.get('mouth'): # his mouth, cut out along its own line
        x,y=tp([[787,597]],A)[0].astype(int); G=f[...,1]; q=np.zeros(a.shape,np.uint8); q[y-44:y+44,x-66:x+66]=(G[y-44:y+44,x-66:x+66]>150)&(r[y-44:y+44,x-66:x+66]-G[y-44:y+44,x-66:x+66]<70); q=cv2.morphologyEx(q,cv2.MORPH_CLOSE,np.ones((9,9))); nn,l,st,c=cv2.connectedComponentsWithStats(q)
        if nn>1:
            j=min(range(1,nn),key=lambda j:(st[j,4]<700)*999+np.hypot(c[j][0]-x,c[j][1]-y)); q=(l==j).astype(np.uint8); cs,_=cv2.findContours(q,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); q[:]=0; cv2.drawContours(q,cs,-1,1,-1); q=cv2.morphologyEx(q,cv2.MORPH_OPEN,el(9)); inn=cv2.GaussianBlur(q.astype(np.float32),(0,0),.7); out=cv2.GaussianBlur(cv2.dilate(q,el(7)).astype(np.float32),(0,0),.7); C=rgb*inn[...,None]+np.array([12,6,26])*(1-inn[...,None]); os.makedirs('Mo3',exist_ok=True); cv2.imwrite(f'Mo3/{n}.png',np.dstack([C[...,::-1],out*255]).clip(0,255).astype(np.uint8))
    return b,np.dstack([o,a*255]),S
def save(n):
    b,ch,S=one(n); cv2.imwrite(f'BG/{n}.jpg',np.clip(b,0,255).astype(np.uint8),[1,97]); c=np.clip(ch,0,255).astype(np.uint8); cv2.imwrite(f'CH/{n}.png',c[...,[2,1,0,3]],[cv2.IMWRITE_PNG_COMPRESSION,2]); cv2.imwrite(f'SK/{n}.png',np.clip(S,0,255).astype(np.uint8)[...,::-1])
if __name__=='__main__':
    for d in('BG','CH','SK'): os.makedirs(d,exist_ok=True)
    L=[int(q) for q in sys.argv[1].split(',')] if ',' in sys.argv[1] or sys.argv[1].isdigit() else [n for n in sorted(K)][int(sys.argv[1].split('/')[0])::int(sys.argv[1].split('/')[1])]; t=time.time()
    for n in L:
        if n not in K: continue # a flash: draw.html draws it alone
        try: save(n)
        except Exception as e: print(n,'FAIL',repr(e)[:200],flush=True)
    print('done',len(L),round(time.time()-t),'s')
