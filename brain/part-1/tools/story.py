from shots import *
P1='#fff3d6'
def bgp(n,kind,cx,cy,z,r=0,flip=False,blur=0):   # his painted place: point (cx,cy) of the 2560 wide picture in the middle, z: size
    a=place(n,kind); im=warp(a[:,::-1] if flip else a,A3(z,W/2,H/2,r,cx,cy)).astype(np.float32); return cv2.GaussianBlur(im,(0,0),blur) if blur else im
_fl={}
def bgf(n,kind,cx,cy,z,r=0):   # mirrored
    k=(n,kind); 
    if k not in _fl: _fl[k]=place(n,kind)[:,::-1].copy()
    return warp(_fl[k],A3(z,W/2,H/2,r,cx,cy)).astype(np.float32)
def breath(t,a=5,s=0): return a*math.sin(t*2.0+s)
def mist(im,t,col_,k,y0=0.,sp=30,seed=3,thr=.45,scale=1.):   # soft moving mist
    z=_mist(seed); h,w=z.shape; x=(t*sp)%w; M=np.float32([[1.6*scale,0,-x*1.6*scale],[0,1.2*scale,y0]]); q=cv2.warpAffine(np.hstack([z,z]),M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101); q=np.clip((q-thr)/(1-thr),0,1)[...,None]*k; return im*(1-q)+hx(col_)[::-1].astype(np.float32)*q
@functools.lru_cache(6)
def _mist(seed):
    r=np.random.default_rng(seed); w,h=2048,900; kx=np.fft.fftfreq(w)*w; ky=np.fft.fftfreq(h)*h; kx,ky=np.meshgrid(kx,ky); d=np.hypot(kx/6,ky/4); z=np.fft.ifft2(np.fft.fft2(r.normal(0,1,(h,w)))*np.exp(-(np.log(np.maximum(d,.05)))**2/1.6)/np.maximum(d,.6)).real; z=(z-z.min())/(z.max()-z.min()); return z.astype(np.float32)
def words(c,s,f,size,y,sp,k,a,wt=600,x=W/2):
    sys.path.insert(0,'/home/claude/p2'); from kit import tpath,font; p=tpath(s,font(f,size,wt),sp); c.save(); c.translate(x,y); c.drawPath(p,P(k,a)); c.restore()
def s01(t,n):   # his cloud sky in the first morning light
    u_=t/5; z=1.02-.16*u_; im=bgp('cloud-sky','dawn',1230+90*u_,560+140*u_,z+.12); im=mist(im,t,'#fff1cf',.35,260,34,3); im=mist(im,t,'#8fb4dc',.30,430,-22,5,.5,1.2)
    def f(c): rays(c,t*.5,1180,900,16,1500,'#ffe9b8',.20,3); a=sm(1.0,1.9,t)*(1-sm(3.7,4.4,t)); words(c,'Nimquo','Cinzel.ttf',92,473,16,'#10244c',a*.85,600) if False else None; [words2(c,'Nimquo',92,470,16,a),words2(c,'presents',34,530,9,a)]; words(c,'Nimquo','Cinzel.ttf',92,470,16,'#ffffff',a); words(c,'presents','Cinzel.ttf',34,530,9,'#fff4dc',a*.9); embers(c,t,34,11,k=('#fff6d8','#ffffff'),up=26,drift=70,size=(1.5,4),a=.7)
    return fin(sk(im,f),bloom=.4,fade=max(0,1-t/.9))
def words2(c,s,size,y,sp,a):   # soft shadow behind letters
    from kit import tpath,font; p=tpath(s,font('Cinzel.ttf',size,600),sp); c.save(); c.translate(W/2,y); c.drawPath(p,P('#0e2148',.75*a,w=size*.16,blur=size*.16)); c.drawPath(p,P('#0e2148',.5*a,w=size*.4,blur=size*.35)); c.restore()
def fig(im,c,x,y,s,flip=False,dark=0.,r=0,a=1.,tint=None):   # a cut-out stands with its lowest middle point on (x,y); s: size of the original picture
    al=c[...,3]>128; ys,xs=np.nonzero(al); y1=ys.max(); q=ys>y1-(y1-ys.min())*.08; x1=(xs.min()+xs.max())/2 if y1>=c.shape[0]-6 else (xs[q].min()+xs[q].max())/2; M=A3(s*.5,x,y,r,x1,y1); 
    if flip: M=np.array([[-1,0,2*x],[0,1,0],[0,0,1.]])@M
    def fn(z):
        if dark or tint: z=z.astype(np.float32); al_=z[...,3:]/255; z[...,:3]=z[...,:3]*(1-dark)+al_*hx(tint or '#0b1530')[::-1]*dark
        return z
    return put(im,c,M,a,fn)
def s02(t,n):   # two friends on the high cliff
    u_=t/6; z=1.95-.42*eo(u_,1.5); cx,cy=1150+30*u_,312+62*u_; im=bgp('high-cliff','dawn',cx,cy,z); S=lambda x,y:((x-cx)*z+W/2,(y-cy)*z+H/2)
    def b(c): x,y=S(900,560); glow(c,x-300,y+60,900,'#ffe2a0',.55); rays(c,t*.5,x-300,y+60,18,1700,'#ffedc0',.20,5)
    im=sk(im,b); bx,by=S(*CLIFF); im,_=fig(im,noline(1140,'d'),bx+66*z,by+9*z,.27*z,dark=.5,tint='#0a2350'); im,_=fig(im,ch(1116,'b'),bx-16*z,by+6*z,.262*z,dark=.10,tint='#123058',flip=True)
    im=mist(im,t,'#e9f1fb',.34,520,26,4); return fin(sk(im,lambda c:embers(c,t,40,21,k=('#fff6d8','#ffffff'),up=20,drift=90,size=(1.5,4),a=.8)),bloom=.4)
CLIFF=(1128,303)
def s03(t,n):   # both from behind, the wind is warm
    u_=t/2.5; im=bgp('cloud-sky','dawn',1330+20*u_,760,1.02+.03*u_,blur=3.5); im=sk(im,lambda c:(glow(c,1010,520,900,'#ffe4a6',.6),rays(c,t*.6,1010,520,18,1700,'#ffedc0',.22,5))); im=mist(im,t,'#dfeaf8',.30,500,30,4)
    im,_=fig(im,noline(1033 if n//10%2 else 1032,'d'),392+4*u_,H+40+breath(t,4,1),1.80+.02*u_); im,_=fig(im,ch(1116,'b'),1290-4*u_,H+470+breath(t,5),2.85+.03*u_,flip=True); return fin(sk(im,lambda c:embers(c,t,40,31,k=('#fff6d8','#ffffff'),up=20,drift=120,size=(1.5,5),a=.8)),bloom=.42)
def keepmouth(im,src,box,ox,z=1.,cx=.5,cy=.5,dy=0):   # the red of the mouth stays red
    m=np.zeros((734,1519),np.float32); cv2.ellipse(m,((box[0]+box[2])//2,(box[1]+box[3])//2),((box[2]-box[0])//2,(box[3]-box[1])//2),0,0,360,1.,-1); M=A3(z,W*cx,H*cy+dy,0,W*cx,H*cy)@OR(ox); m=cv2.GaussianBlur(cv2.warpAffine(m,M[:2],(W,H)),(0,0),4)[...,None]; return im*(1-m)+src*m
def s03b(t,n):   # the friend, from behind: "will you come and find me?"
    u_=t/3.5; i=1083+(n//12)%3; im=dawn(F(i,30-20*u_,1.0+.06*u_,.5,.5,dy=breath(t,3))); im=np.clip(im*1.10,0,255); im=sk(im,lambda c:(glow(c,1500,250,900,'#ffe4a6',.42),embers(c,t,40,33,k=('#fff6d8','#ffffff'),up=20,drift=120,size=(1.5,5),a=.8))); return fin(im,bloom=.42)
def s04(t,n):   # "always... that's a promise"
    o=talk('g2',t-.6); d=(1571 if n//5%2 else 1572) if o else pick([1566,1567],n//10); z=1.0+.05*t/3.5; dy=breath(t,3); src=F(d,60,z,.5,.45,dy=dy); im=dawn(src); im=np.clip(im*1.10,0,255); im=sk(im,lambda c:(glow(c,1620,160,900,'#ffe4a6',.45),embers(c,t,40,41,k=('#fff6d8','#ffffff'),up=20,drift=120,size=(1.5,5),a=.8))); return fin(im,bloom=.42)
def s05(t,n):   # two hands meet in front of the light: the promise
    H0=1.2; u_=eo(min(1,t/H0),2.6); k=(1-u_); im=bgp('cloud-sky','dawn',1230,820,1.12+.05*t/3,blur=5); g=1+.35*math.exp(-max(0,t-H0)*3)*(t>H0); im=sk(im,lambda c:(glow(c,960,330,900*g,'#ffe6ac',.75),rays(c,t*.7,960,330,20,1700,'#fff0c8',.26*g,7)))
    a=ch(163); s=1.72; j=(8*math.exp(-(t-H0)*9)*math.sin((t-H0)*60) if t>H0 else 0)
    ys,xs=np.nonzero(a[...,3]>128); i=np.argmin(ys+.25*xs); tx,ty=xs[i],ys[i]   # finger tip
    M=A3(s*.5,962+520*k+j,330+430*k+breath(t,3),4+10*k,tx,ty); im,_=put(im,a,M); b=navy(a); Mf=np.array([[-1,0,W-0.],[0,1,0],[0,0,1.]])@A3(s*.5,962+520*k+j,336+470*k+breath(t,3,1),4+8*k,tx,ty); im,_=put(im,b,Mf)
    def f(c):
        if t>H0: q=t-H0; bstar(c,960,322,150*math.exp(-q*3.2)+26,n,min(1,1.6*math.exp(-q*1.5)),'#ffd98a',1.4)
        embers(c,t,50,51,k=('#fff6d8','#ffffff'),up=30,drift=110,size=(1.5,5),a=.9)
    return fin(sk(im,f),bloom=.45)
def s06(t,n):   # a red star wakes up in the morning sky
    g=sm(.3,1.9,t); im=bgp('cloud-sky','dawn',1230-14*t,640-60*g,1.05+.022*t+.17*g*g); r_=bgp('cloud-sky','red',1230-14*t,640-60*g,1.05+.022*t+.17*g*g); y,x=np.mgrid[0:H,0:W].astype(np.float32); d=np.hypot(x-1010,(y-330)*1.25); m=np.clip(1.15-d/(1100*g+1),0,1)[...,None]*g; im=im*(1-m)+r_*m
    return fin(sk(im,lambda c:(glow(c,1010,330,260+900*g*g,'#ff3a63',.55*g),rays(c,t*1.2,1010,330,16,1800*g,'#ffb3c4',.26*g,9),bstar(c,1010,330,18+300*g**2.2,n,sm(.25,.5,t)))),bloom=.5)
def s07(t,n):   # the star in his eye
    i=seqf(t,[(0,2107),(1.7,2114)]); im=F(i,0,1.0+.10*t/1.7,.52,.5); g=sm(.1,1.6,t); return fin(sk(im,lambda c:(bstar(c,760+20*t,430,26+46*g,n),glow(c,760,430,300,'#ff3a63',.35*g))),bloom=.4,vig=.9)
def s08(t,n):   # "look out!": he only sees the light
    i=seqf(t,[(0,280),(1.,309)]); im=F(i,0,1.0+.10*t,.45,.5); w=sm(.0,.55,t); b=dawn(im); m=np.zeros((734,1519),np.float32); 
    im=b*(1-w)+im*w; im=keepmouth(im,F(i,0,1.0+.10*t,.45,.5),(690,330,900,470),0,1.0+.10*t,.45,.5); dx,dy=jit(t,[(.0,8,1.5)],2); return fin(sk(move(im,dx,dy),lambda c:white(c,ei((t-.74)/.26,2)*.9)),bloom=.5)
def s09(t,n):   # he pushes him away and is hit: rough ink, like in his film
    if n<6: 
        M=CO.mask(1062); m=cv2.warpAffine(M.astype(np.float32),OR(0)[:2],(W,H)); f=CO.fr(1062); l,a,b=CO.lab(f); de=((l>84)|(np.abs(a)>40)).astype(np.float32)*M; de=cv2.warpAffine(cv2.GaussianBlur(de,(0,0),1.),OR(0)[:2],(W,H)); return ink(m,(1000,470),seed=n//2+3,amp=120+60*(n//2),inv=False,lines=90,r0=520,dry=.5,detail=de)[...,::-1][16:-16,28:-28].copy().astype(np.uint8) if False else cv2.resize(ink(m,(1000,470),seed=n//2+3,amp=120+60*(n//2),inv=False,lines=90,r0=520,dry=.5,detail=de)[18:-18,32:-32,::-1].astype(np.uint8),(W,H),interpolation=cv2.INTER_CUBIC)
    L=[2604,2604,2605,2605,2606,2606,2607,2607,2608,2608,2609,2609,2610,2610,2611,2611,2612,2612,2613,2613]; return F(L[min(len(L)-1,n-6)],0).clip(0,255).astype(np.uint8)
def s10(t,n):   # the light hits the ground, and the red runs over the world
    dx,dy=jit(t,[(0,40,1.3)],6); z=1.04; cx,cy=1300,700; b=bgp('open-plain','dawn',cx-dx,cy-dy,z); r_=bgp('open-plain','red',cx-dx,cy-dy,z); X,Y=980+dx,560+dy; y,x=np.mgrid[0:H,0:W].astype(np.float32); an=np.arctan2(y-Y,x-X); rad=2600*eo(max(0,t-.12)/1.9,1.7); jag=60*np.sin(an*9+t*3)+34*np.sin(an*23-t*5); d=np.hypot(x-X,(y-Y)*1.6)+jag; m=np.clip((rad-d)/10,0,1)[...,None]; im=b*(1-m)+r_*m; e=(np.exp(-((d-rad)/26)**2)[...,None])*(t>.12); im=im*(1-e)+np.array([250,240,255],np.float32)*e; e=(np.exp(-((d-rad+44)/46)**2)[...,None])*(t>.12)*.8; im=im*(1-e)+np.array([90,20,235],np.float32)*e
    k=1-sm(1.2,2.6,t)
    def f(c):
        beam(c,X,-60,X,Y,170*k+14,150*k+12,n); star(c,X,Y,(300*math.exp(-t*1.4)+60)*k+10,n//2,'#fffafd','#3a0618',15,.4,'#ff1f5c'); spark(c,t,10,60)
        for i in range(4): s_=(i-1.5); dust(c,FL,(X+s_*230,-(Y+40+abs(s_)*14),0),t-.04*abs(s_),300-40*abs(s_),100+i,1.35,(s_*330,20,0),9)
        stones(c,FL,(X,-Y,0),t,34,1150,77,34,(0,0,0),1.5,1900,y0=-1200); white(c,(1-sm(0,.32,t)))
    return fin(sk(im,f),bloom=.42)
def s11(t,n):   # title
    dx,dy=jit(t,[(0,26,4)],8); im=bgp('cloud-sky','red',1330+40*t/4,600,1.10+.05*t/4); im=mist(im,t,'#5a1230',.55,300,24,6); im=im*.86
    def f(c):
        hs=1+.03*t; a=min(1,.30+1.3*math.exp(-t*2.2)); c.save(); c.translate(960+dx,500+dy); c.scale(hs,hs); hmark(c,0,-20,330,n,a); c.restore(); g=skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([(0,-110),(0,20)],[col('#ffffff'),col('#ffd2dd')])); 
        from kit import tpath,font; p=tpath('The Promise',font('Cinzel.ttf',150,700),14); c.save(); c.translate(960+dx*.4,560+dy*.4); c.scale(1+.012*t,1+.012*t); c.drawPath(p,P('#2a0212',.9,w=16,blur=9)); c.drawPath(p,g); c.restore(); words(c,'Part I','Cinzel.ttf',46,650,12,'#ffe3ea',sm(.7,1.4,t)); spark(c,t,111,70); white(c,(1-sm(0,.35,t)))
    return fin(sk(im,f),bloom=.4,fade=sm(3.6,4.0,t))
def hmark(c,x,y,r,n,a=1.):   # the H light of the dark one as a sign
    j=lambda q:1+.05*(h1(q,n//2)-.5)*2; b=skia.OpBuilder()
    def sp(x0,y0,dx,dy,L,w): d=np.array([dx,dy]); q=np.array([-dy,dx]); o=np.array([x0,y0]); b.add(path([tuple(o+q*w),tuple(o+d*L),tuple(o-q*w)]),skia.PathOp.kUnion_PathOp)
    sp(x,y,1,-.16,r*1.75*j(1),r*.16); sp(x,y,-1,-.16,r*1.75*j(2),r*.16)
    for k in (1,-1): sp(x+k*r*.36,y,.02*k,-1,r*1.35*j(3+k),r*.15); sp(x+k*r*.36,y,.03*k,1,r*1.15*j(6+k),r*.15)
    p=b.resolve(); c.drawPath(p,P(RED,.7*a,w=r*.18,blur=r*.12,mode=BM.kPlus)); c.drawPath(p,P(RED,a,w=r*.055)); c.drawPath(p,P('#fffafd',a))
def s12(t,n):   # he wakes up in the ash
    i=seqf(t,[(0,1287),(1.35,1316),(1.40,1508),(2.8,1541)]); im=F(i,0,1.0+.03*t); return fin(sk(im,lambda c:spark(c,t,12,40)),fade=max(0,1-t/.8))
def s14(t,n):   # a shape in the red mist; the lines wake up from the feet, then the light
    T0=2.5; i=1735+int(two(t)*30*.8)%106; im=F(i,0,1.0+.06*t/4.2,.5,.6); L=cv2.cvtColor((im/255).astype(np.float32),cv2.COLOR_BGR2LAB); a,l=L[...,1],L[...,0]
    if t<T0: 
        b_=L[...,2]; y=np.mgrid[0:H,0:W][0].astype(np.float32); x=np.mgrid[0:H,0:W][1].astype(np.float32); red=np.clip((a-40)/10,0,1)*(l<70)*(y>486)*~((y<545)&(np.abs(x-975)<70)); hl=cv2.dilate((((l>78)|(a>50)|((l>62)&(L[...,2]<-7)))&(np.abs(x-975)<300)&(y<520)&(y>120)).astype(np.uint8),CO.EL(9)); q_=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA); k_=1-cv2.resize(hl,(W//4,H//4),interpolation=cv2.INTER_NEAREST).astype(np.float32); g_=cv2.GaussianBlur(q_*k_[...,None],(0,0),16)/np.maximum(cv2.GaussianBlur(k_,(0,0),16),.02)[...,None]; hw=cv2.GaussianBlur(hl.astype(np.float32),(0,0),3)[...,None]; im=im*(1-hw)+cv2.resize(g_,(W,H))*hw; bod=cv2.GaussianBlur(cv2.warpAffine(shape(i),(A3(1.0+.06*t/4.2,W*.5,H*.6,0,W*.5,H*.6)@OR(0))[:2],(W,H)),(0,0),2.2)[...,None]; ex=((cv2.dilate((bod[...,0]>.5).astype(np.uint8),CO.EL(41))>0)&((a>29)|((l>48)&(b_<4))|(b_<-9))&(y>700)&(np.abs(x-975)<290)).astype(np.uint8); ex=cv2.morphologyEx(ex,cv2.MORPH_CLOSE,CO.EL(25)); bod=np.maximum(bod,cv2.GaussianBlur(ex.astype(np.float32),(0,0),2)[...,None]); b8=CO.fillholes((bod[...,0]>.5).astype(np.uint8),9000); bod=np.maximum(bod,cv2.GaussianBlur(b8.astype(np.float32),(0,0),2)[...,None]); th=H*1.02-(H*.80)*sm(.7,2.3,t); w=(np.clip((y-th)/30,0,1)*red)[...,None]; mid=(np.abs(x-960)<330)[...,None]; w=w*mid; dk=im*.62+np.array([52,30,70],np.float32); dk=dk*(1-bod*.93)+np.array([34,12,26],np.float32)*bod*.93; im=dk*(1-w)+im*w; im=mist(im,t,'#a8506e',.55*(1-.4*sm(.5,2.4,t)),60,30,3,.34,1.1); im=mist(im,t,'#c06a86',.62*(1-.4*sm(.5,2.4,t)),420,-26,5,.40,1.3)
    else:
        q=t-T0; m_=mist(im,t,'#b04a6a',.55*math.exp(-q*1.2),380,-26,5,.42,1.3); im=m_
    dx,dy=jit(t,[(T0,22,3)],14); im=move(im,dx,dy)
    def f(c):
        spark(c,t,14,40)
        if t>=T0-.05: q=t-T0; x,y=970,300; star(c,x,y,1100*math.exp(-max(0,q)*7),n//2,'#fffafd','#3a0618',16,.3,'#ff1f5c') if q<.35 else None; white(c,(1-sm(0,.25,q))*.75)
    return fin(sk(im,f),bloom=.42)
def s17(t,n):   # he walks, and every step is heavy
    i=1745+int(two(t)*30*.95); st=[0,.571,1.143,1.714,2.286]; dx,dy=jit(t,[(a+.02,9,7) for a in st],17); return fin(sk(move(F(i,0,1.32+.16*t/2.8,.5,.42),dx,dy+6),lambda c:spark(c,t,17,40)),bloom=.4)
def s19(t,n):   # seen from below
    o=talk('d3a',t-.5); d=1424 if o else pick([1434,1438],n//9); return fin(sk(F(d,0,1.06+.06*t/2.3,.5,.62),lambda c:spark(c,t,19,40)),bloom=.36)
def s21(t,n):   # the shadow falls on him
    i=seqf(t,[(0,31),(1.0,44),(2.0,54)]); im=F(i,0,1.0); y,x=np.mgrid[0:H,0:W].astype(np.float32); th=-500+3100*sm(.05,1.15,t); m=np.clip((th-(x+y*.45+60*np.sin(y/90)))/70,0,1)[...,None]*.62; return fin(im*(1-m/.62)+(im*np.array([.60,.46,.52],np.float32)+np.array([14,2,8],np.float32))*(m/.62),vig=.8)
def s25(t,n):   # out of the sky, both fists first; the ground breaks
    if t<.75: i=seqf(t,[(0,918),(.45,932),(.74,942)]); return fin(sk(F(i,0,1.0),lambda c:(spark(c,t,25,30),streaks(c,rng(n//2,25),10,'#ffd7e2',.35,(2,6),(300,900),78))),bloom=.4)
    a=t-.75; j=n-round(.75*30)
    if j<5: return F([402,402,2183,2183,403][j],0,1.0+.04*j).clip(0,255).astype(np.uint8)
    i=seqf(a,[(.16,511),(.20,513),(.62,523),(1.5,535)]); dx,dy=jit(a,[(0,46,2.4)],5); im=move(F(i,0,1.0,.5,.5),dx,dy)
    def f(c): 
        x,y=1330+dx,820+dy; stones(c,FL,(x,-y,0),a-.05,24,1050,31,30,(0,0,0),1.4,1900,y0=-1300); spark(c,t,26,40)
        R=rng(n//2,26); 
        for k in range(5):
            an=k*1.25+.4; l=(260+260*h1(k,4))*sm(0,.12,a); bolt(c,(x,y+20),(x+math.cos(an)*l*1.3,y+20+math.sin(an)*l*.34),R,8*(1-.7*sm(.3,1.4,a)),.22,k=RED,core='#fffafd',br=2)
        white(c,(1-sm(.10,.30,a))*.7)
    return fin(sk(im,f),bloom=.4)
def bolts(c,B,t,n,xy,seed):   # his red lightning strikes where the sounds are
    R=rng(n//2,seed)
    for i,b in enumerate(B):
        q=t-b
        if 0<=q<.9:
            x,y=xy(i); 
            if q<.17: bolt(c,(x+300*(h1(i)-.5),-80),(x,y),R,22*(1-q*3),.16,k=RED,core='#fffafd',br=5); star(c,x,y,230*(1-q*3),n//2+i,'#fffafd','#3a0618',13,.32,RED)
            dust(c,FL,(x,-y,0),q-.02,130,60+i,.75,(-60,10,0)); stones(c,FL,(x,-y,0),q,14,900,70+i,26,(0,0,0),1.2,1900,y0=-1300)
def s26(t,n):   # he runs, lightning behind him; he jumps and lands
    B=[.15+.42*i for i in range(7)]
    if t<1.12:
        i=seqf(t,[(0,101),(1.12,128)]); T=TT(i); z=1.0; O=OR(0); base=A3(.66,760,367,0,1280,640)   # painted place -> his picture
        im=warp(place('boulder-slope','red') if False else place('mountain-slope','red'),O@T@base@np.eye(3)).astype(np.float32); c=ch(i,'t' if i<=106 else ''); f0=feet(c); 
        if f0 and f0[2]<1440: x=(f0[0]+f0[1])/4; y=f0[2]/2; X,Y=(O@np.array([x,y,1]))[:2]; w=(f0[1]-f0[0])/4*S0; im=cshadow(im,[(X-10,Y+4,w*1.1+26,w*.18+9)])
        xs=[(O@np.array([q,1,1]))[:2] for q in (0,)]; p=(O@np.array([(f0[0]+f0[1])/4 if f0 else 700,f0[2]/2 if f0 else 600,1]))[:2]
        im=sk(im,lambda c_:bolts(c_,B[:2],t,n,lambda i_:[(330,300),(520,470)][i_],261)); im,_=put(im,c,O@HF); im=sk(im,lambda c_:bolts(c_,B[2:3],t,n,lambda i_:(1060,900),263)); dx,dy=jit(t,[(b,16,6) for b in B],9); return fin(sk(move(im,dx,dy,1.01),lambda c_:spark(c_,t,26)),bloom=.36)
    a=t-1.12; i=seqf(a,[(0,1031),(.55,1036),(.92,1043),(1.06,1046),(1.88,1056)]); O=OR(-330); T=TT(i); im=warp(place('storm-hill','red'),O@T@A3(.95,860,300,0,1280,500)).astype(np.float32)
    def bb(c_): bolts(c_,[b for b in B if b>1.12],t,n,lambda i_:[(260,820),(1480,700),(520,900),(1700,860)][i_%4],262)
    im=sk(im,bb); im,_=put(im,ch(i,'t' if i>=1041 else 'b'),O@HF); L=1.02
    def f(c_):
        if a>L: q=a-L; [dust(c_,FL,(640+k*210,-1040,0),q-.03*k,170,90+k,.85,((k-1.5)*150,14,0)) for k in range(5)]; stones(c_,FL,(800,-1000,0),q,16,900,93,26,(0,0,0),1.3,1900,y0=-1400)
        spark(c_,t,265)
    dx,dy=jit(t,[(b,16,6) for b in B]+[(1.12+L,26,5)],9); return fin(sk(move(im,dx,dy,1.02),f),bloom=.36)
def s27(t,n):   # the blast throws him over and over; he comes down on one hand
    if n<4: return F([2179,2179,2181,2181][n],0).clip(0,255).astype(np.uint8)
    i=seqf(t,[(.13,957),(.42,966),(.72,974)]) if t<.72 else seqf(t,[(.72,986),(.98,996),(1.06,999),(1.5,1010)]); dx,dy=jit(t,[(0,30,3),(1.0,18,6)],3); im=move(F(i,0,1.02),dx,dy); return fin(sk(im,lambda c:(spark(c,t,27,50),white(c,(1-sm(.12,.30,t))*.7,'#fff0f4'))),bloom=.4)
def s31(t,n):   # blow after blow; he only holds against it
    K=[(0,597),(.75,617),(.76,629),(1.5,652),(1.51,664),(2.22,688)]
    if t<2.23: i=seqf(t,K); im=F(i,0,1.0); dx,dy=jit(t,[(0,12,6),(.75,14,6),(1.5,14,6)],31); return fin(sk(move(im,dx,dy,1.01),lambda c:spark(c,t,31)),bloom=.36)
    i=seqf(t,[(2.23,2424),(3.0,2446)]); dx,dy=jit(t,[(2.25,26,4)],32); return fin(move(F(i,0,1.0),dx,dy,1.02),bloom=.42)
def freed(im,k=1.):   # the dark power is gone: the same face, his eyes are clear again
    L=cv2.cvtColor((im/255).clip(0,1).astype(np.float32),cv2.COLOR_BGR2LAB); l,a,b=L[...,0],L[...,1],L[...,2]; y,x=np.mgrid[0:H,0:W].astype(np.float32); near=((((np.abs(x-W/2)-236)/160)**2+((y-376)/86)**2)<1); m=np.clip((a-36)/14,0,1)*near; m=cv2.GaussianBlur(m,(0,0),.8)[...,None]*k; g=np.clip(150+l*1.6,0,250)[...,None]*np.array([1.,.965,.95],np.float32); return im*(1-m)+g*m
def face0(t,o,n,z): d=pick([1445,1459],n//5) if o else pick([1480,1482],n//10); return F(d,0,z,.5,.42)
def s33(t,n):   # the light on his face breaks like glass
    T0=.75; im=None
    if t<T0: i=1654+int(two(t)*30)%28; im=F(i,0,1.03)
    else: im=freed(face0(t,False,n,1.02))
    dx,dy=jit(t,[(.14,8,6),(.42,10,6),(T0,40,3.5)],33); im=move(im,dx,dy)
    def f(c):
        if t<T0:
            for k,b in enumerate((.14,.3,.42,.52,.6,.67)):
                if t>=b: R=rng(k,330); x,y=[(805,470),(1118,520),(960,640),(812,760),(1108,730),(880,632)][k]; an=R.random()*6.28; Q=[(x,y)]; [Q.append((Q[-1][0]+math.cos(an+R.normal(0,.6))*46,Q[-1][1]+math.sin(an+R.normal(0,.6))*46)) for _ in range(5)]; c.drawPath(path(Q,False),P('#4a0820',1,w=7)); c.drawPath(path([Q[2],(Q[2][0]+60*math.cos(an+1.3),Q[2][1]+60*math.sin(an+1.3))],False),P('#4a0820',1,w=5))
        else:
            q=t-T0; R=rng(5,331)
            for k in range(46):
                a_=R.random()*6.28; v=300+1500*R.random(); x=960+math.cos(a_)*(60+v*q)+R.normal(0,150); y=600+math.sin(a_)*(40+v*q*.8)+700*q*q; s_=(16+52*R.random())*(1-.5*q); r_=R.random()*360+500*q*(R.random()-.5); c.save(); c.translate(float(x),float(y)); c.rotate(r_); p=path([(-s_,-.3*s_),(.2*s_,-.8*s_),(s_,.1*s_),(-.1*s_,.7*s_)]); c.drawPath(p,P(RED,1,w=9)); c.drawPath(p,P('#fffafd')); c.restore()
            white(c,(1-sm(0,.28,q))*.9)
        spark(c,t,33)
    return fin(sk(im,f),bloom=.45)
def s34(t,n):   # "run..."
    T1=1.42; o=talk('f2',t-.7); dx,dy=jit(t,[(T1,20,1.5)],34)
    if t<2.02 or n%2: im=freed(face0(t,o,n,1.03+.05*t/2.25),1-sm(T1,1.95,t)); 
    else: im=F(1654+n%20,0,1.05)
    tr=max(0,(t-.35)/1.3)
    def f(c):
        if 0<tr<1.2 and t<1.9: x,y=1196,(432+330*tr**1.6); c.drawPath(curve([(x,y-26),(x+11,y+4),(x,y+17),(x-11,y+4)],True),P('#eefaff')); c.drawPath(curve([(x,y-26),(x+11,y+4),(x,y+17),(x-11,y+4)],True),P('#0b1026',.8,w=3)); c.drawPath(curve([(x,432),(x+3,(432+y)/2),(x,y-20)]),P('#cfe8ff',.55,w=5))
        if t>T1: R=rng(n//2,34); q=t-T1; [bolt(c,(960+200*(R.random()-.5),380),(960+1700*(R.random()-.5),1100*(R.random()-.1)),R,7+8*q,.2,k=RED,core='#fffafd',br=3) for _ in range(3)]; hmark(c,960+dx,395+dy,300*sm(0,.75,q),n,min(1,q*2.2)) if t<2.02 else None; white(c,ei((t-2.12)/.13,2))
        spark(c,t,34)
    return fin(sk(move(im,dx,dy),f),bloom=.42)
def s35(t,n):   # the top of the cliff bursts
    if n<5: return F([2182,2182,1093,1093,1091][n],0).clip(0,255).astype(np.uint8)
    dx,dy=jit(t,[(0,50,1.6)],35); z=1.12-.05*t/2; cx,cy=1130,545; im=bgp('high-cliff','red',cx-dx,cy-dy,z); X,Y=(1150-cx)*z+W/2+dx,(300-cy)*z+H/2+dy; q=t-.16
    def f(c):
        star(c,X,Y,820*math.exp(-q*2.2),n//3,'#fffafd','#5a0a26',19,.42,RED); glow(c,X,Y,900,'#ff3a63',.6*math.exp(-q*1.3))
        for k in range(10): an=k*.63; dust(c,FL,(X+math.cos(an)*70,-(Y+30+math.sin(an)*40),0),q-.02*k,150+30*(k%3),350+k,1.5,(math.cos(an)*520,math.sin(an)*260-120*q,0))
        stones(c,FL,(X,-Y,0),q,46,1250,351,46,(0,0,0),1.3,1250,y0=-1500); spark(c,t,35,60); white(c,(1-sm(.16,.42,t))*.8)
    im=sk(im,f); u_=q/1.84; im=turn(im,int(u_*9.5),X-120-520*u_,Y+20-420*u_+900*u_*u_,.26+.42*u_,-20+30*u_); return fin(im,bloom=.42)
TUM=[(960,1.0),(963,1.12),(966,1.22),(968,1.20),(970,1.62),(973,1.82),(975,1.30)]
@functools.lru_cache(16)
def mid(i,k):   # middle of a cut-out
    ys,xs=np.nonzero(ch(i,k)[...,3]>128); return float(xs.mean()),float(ys.mean())
def turn(im,k,x,y,s,r=0):
    i,z=TUM[k%len(TUM)]; key='b' if i==975 else 't'; mx,my=mid(i,key); im,_=put(im,ch(i,key),A3(s*z*.5,x,y,r,mx,my)); return im
def s36(t,n):   # he falls, over and over
    u_=t/2.9; im=bgp('cloud-sky','red',1300,1060-420*u_,1.25+.1*u_); im=pull(im,0,26,5); k=int(eo(min(1,u_*1.02),1.35)*13.99)
    def b(c): R=rng(n//2,36); [stone(c,(h1(k_,1)*2300-190),((h1(k_,2)*1900-2300*t*(.5+.6*h1(k_,3)))%1900)-300,18+60*h1(k_,4)**2,t*200*(h1(k_,5)-.5),k_+400,('#a77b90','#6e4258','#3f2033'),'#1c0a16') for k_ in range(16)]
    im=sk(im,b); im=turn(im,k,930+70*u_+24*math.sin(t*1.7),470+110*u_+16*math.sin(t*2.3),1.45,-14+20*u_); return fin(sk(im,lambda c:(streaks(c,rng(n//2,361),14,'#ffd7e2',.40,(2,6),(300,900),90),spark(c,t,36,40),white(c,1-sm(0,.45,t)))),bloom=.36)
def s37(t,n):   # his hand reaches up; the other one stands far above
    u_=t/3.1; z=1.55-.75*eo(u_,1.6); cx,cy=1150,300+90*u_; im=bgp('high-cliff','red',cx,cy+150/z,z); X,Y=W/2,H/2-150; im=sk(im,lambda c:glow(c,X,Y-60*z,380*z,'#ff2a55',.5)); im,_=fig(im,ch(1140,'d2'),X+10*z,Y+6*z,.60*z); im=mist(im,t,'#c0607a',.35+.4*u_,300,30,4); hk=157 if t<.10 else 160 if t<.20 else 163 if t<1.05 else 199 if t<1.95 else 201; sc,x_,y_={157:(1.72,900,H+20),160:(1.72,900,H+20),163:(1.72,900,H+20),199:(1.72,900,H+20),201:(1.72,900,H+20)}[hk]; ox=-660 if hk<170 else -560; O=A3(sc*.5,ox+14*math.sin(t*1.6),H+24+10*math.sin(t*2.1)+70*max(0,u_-.62)*2.6-(46*sm(.2,1.0,t) if hk<170 else 0)+30,0,0,1468); im,_=put(im,ch(hk,'t'),O); return fin(sk(im,lambda c:(streaks(c,rng(n//2,371),9,'#ffd7e2',.35,(2,5),(260,800),90),spark(c,t,37,40))),fade=sm(2.35,3.0,t))
def s38(t,n):   # dark; his eyes
    i=seqf(t,[(0,1317),(3.3,1348)]); im=F(i,0,1.0+.05*t/3.3); return fin(sk(im,lambda c:spark(c,t,38)),fade=1-sm(.75,1.7,t),vig=.8)
@functools.lru_cache(2)
def plate():   # his empty plain after the dash (frame 1029 without the last smear), and the smear alone
    f=full(1029); l,a,b=CO.lab(f); y,x=np.mgrid[0:f.shape[0],0:f.shape[1]]; q=(x>1720)&(x<2290)&(y>500)&(y<790); m=(q&((b<-6)|(l>88)&(a<9)|(l<24))).astype(np.uint8); m=cv2.dilate(m,CO.EL(15)); m[:, :]=m*q; g=cv2.inpaint(cv2.resize(f,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),cv2.resize(m,None,fx=.5,fy=.5,interpolation=cv2.INTER_NEAREST),7,cv2.INPAINT_TELEA); g=cv2.resize(g,(f.shape[1],f.shape[0]),interpolation=cv2.INTER_CUBIC); w=cv2.GaussianBlur(m.astype(np.float32),(0,0),3)[...,None]; return (f*(1-w)+g*w).astype(np.uint8),np.dstack([f,(cv2.GaussianBlur(cv2.erode(m,CO.EL(11)).astype(np.float32),(0,0),1.2)*255).astype(np.uint8)])
def s39(t,n):   # "wait for me. I'm coming to find you."
    if t<1.22: i=seqf(t,[(0,1003),(1.22,1012)]); return fin(sk(F(i,0,1.0+.03*t),lambda c:spark(c,t,39)),fade=1-sm(0,.8,t))
    if t<4.42:
        o=talk('g8a',t-1.3) or talk('g8b',t-2.7); d=pick([2013,2016],n//5) if o else pick([2004,2007],n//10); return fin(sk(F(d,40,1.0+.07*(t-1.22)/3.2,.5,.45,dy=breath(t,2)),lambda c:spark(c,t,391)),bloom=.36)
    a=t-4.42; i=seqf(a,[(0,1006),(.55,1012),(.80,1017),(1.15,1028)]); im=F(min(i,1029),0,1.0); sx,sy=1530,170
    M=A3(1.0+.13*sm(1.15,3.7,a),W*.60,H*.30,0,W*.60,H*.30); V=(M@OR(0)@np.array([1140,258,1.]))[:2]; HX=(M@np.array([1500,190,1.]))[:2]
    if a>1.15:
        g_,c_=plate(); im=warp(g_,M@OR(0)@HF).astype(np.float32); k=1-ei(min(1,(a-1.15)/.30),1.4)
        if k>.03: im,_=put(im,c_,A3(k,V[0],V[1],0,V[0],V[1])@M@OR(0)@HF)
    dx,dy=jit(a,[(.62,24,4)],39); im=move(im,dx,dy)
    def f(c):
        if a>.60: q=a-.60; [dust(c,FL,(760+k*170,-930,0),q-.03*k,190,190+k,1.0,((k-2)*150,18,0)) for k in range(5)]; stones(c,FL,(900,-900,0),q,14,800,191,24,(0,0,0),1.2,1900,y0=-1300)
        spark(c,t,392,50)
        if a>1.15:
            q=a-1.42
            if q>0: bstar(c,V[0],V[1],110*math.exp(-q*4)+7*math.exp(-q),n,min(1,1.5*math.exp(-q*1.6)),'#9fe4ff',1.2)
            g=sm(1.35,1.9,a)*(.72+.28*math.sin(a*5.5)); glow(c,HX[0],HX[1],330,'#ff3a63',.35*g); hmark(c,HX[0],HX[1],82+8*math.sin(a*5.5),n,g)
    return fin(sk(im,f),fade=sm(7.1,7.95,t),bloom=.4)
def s40(t,n):
    a=sm(.3,1.2,t)*(1-sm(4.6,5.4,t)); im=np.zeros((H,W,3),np.float32)+np.array([5,2,6],np.float32)
    def f(c):
        embers(c,t,46,285,k=('#ff7a4a','#ff3a5a'),a=.7*a); hmark(c,960,455,230,n,.24*a); words(c,'The Promise','Cinzel.ttf',100,500,10,'#ffe9ee',a,700); words(c,'To be continued','Cinzel.ttf',40,590,8,'#f3dfe2',a*sm(1.0,1.8,t),450); from kit import font; ff=font('m.ttf',26); s="Music: 'Hiraeth' and 'Nightfall' by Scott Buckley, released under CC-BY 4.0, www.scottbuckley.com.au"; c.drawString(s,960-ff.measureText(s)/2,940,ff,P('#a8929a',a*sm(1.6,2.4,t)))
    return fin(sk(im,f),bloom=.4,vig=.5)
if __name__=='__main__':
    o=[]
    for q in sys.argv[1].split(','):
        a=q.split(':'); f=globals()[a[0]]
        for v in a[1].split('/'): t=float(v); n=round(t*30); im=cv2.resize(np.ascontiguousarray(f(n/30,n)),(480,270),interpolation=cv2.INTER_AREA); cv2.putText(im,f'{a[0]} {t:.2f}',(5,18),0,.5,(255,255,255),1); o.append(im)
    k=4; o+=[np.zeros_like(o[0])]*(-len(o)%k); cv2.imwrite('/tmp/x.jpg',np.vstack([np.hstack(o[i:i+k]) for i in range(0,len(o),k)]),[1,90])
