# clean outline for the scared face: smooth face line, no second ear, smooth shoulders and neck
import cv2,numpy as np
f='/home/claude/p2/art/g_scared_nm.png'; a=cv2.imread('/tmp/g_scared_nm.bak.png',-1).astype(np.float32); H,W=a.shape[:2]; Z=4
def spl(p,n=24):
    p=np.array(p,float); q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]
    for i in range(1,len(q)-2):
        for u in np.linspace(0,1,n,endpoint=False): o.append(.5*((2*q[i])+(-q[i-1]+q[i+1])*u+(2*q[i-1]-5*q[i]+4*q[i+1]-q[i+2])*u*u+(-q[i-1]+3*q[i]-3*q[i+1]+q[i+2])*u**3))
    return np.array(o+[p[-1]])
face=spl([(498,-6),(560,24),(615,55),(665,95),(694,130),(716,172),(738,218),(755,258),(768,302),(778,345),(783,390),(779,440),(764,495),(742,548),(720,596),(704,630),(688,648),(664,656)])
sh=spl([(664,656),(700,659),(745,657),(800,656),(850,662),(896,675),(924,694),(936,726),(934,768),(920,812),(906,860),(894,908),(880,956)])
hb=spl([(172,99),(200,102),(233,104),(241,140),(244,190),(243,250),(245,305),(253,358)]); et=spl([(253,358),(205,367),(155,378),(105,394),(66,412),(41,424)]); eb=spl([(41,424),(78,449),(120,472),(168,496),(215,513),(262,523),(315,528),(366,532)])
left=spl([(366,532),(379,566),(385,610),(386,668),(383,712),(368,746),(330,780),(292,820),(256,862),(214,892),(170,920),(130,956)])
def fill(P): m=np.zeros((H*2,W*2),np.uint8); cv2.fillPoly(m,[np.round(np.array(P)*2*16).astype(np.int32)],255,cv2.LINE_AA,4); return cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
R=fill([*face,*sh,(W+20,956),(W+20,-20)]); L=fill([*hb,*et,*eb,*left,(-20,956),(-20,99)])
# paint skin where white rims, dark bits and holes were, near the new outline
def skin(m,c): 
    m=m[...,None]; a[...,:3]=a[...,:3]*(1-m)+np.array(c[::-1],np.float32)*m
hsv=cv2.cvtColor(a[...,:3].clip(0,255).astype(np.uint8),cv2.COLOR_BGR2HSV); al=a[...,3]/255
near=np.zeros((H,W),np.uint8); [cv2.polylines(near,[np.round(p).astype(np.int32)],False,255,w) for p,w in ((face,20),(sh,30),(left,16),(hb,12),(et,12),(eb,12))]
bad=((near>0)&((al<.98)|((hsv[...,1]<90)&(hsv[...,2]>90))|(hsv[...,2]<150)))
box=np.zeros((H,W),bool); box[228:372,748:800]=True; box[640:672,645:890]=True; bad|=box&((hsv[...,1]<120)|(al<.98))|(box&(hsv[...,2]<150)&(near>0))
bad=cv2.dilate(bad.astype(np.uint8),np.ones((5,5),np.uint8)); eye=np.zeros((H,W),np.uint8); cv2.ellipse(eye,(698,256),(53,82),-3,0,360,1,-1); bad[eye>0]=0
src=a[...,:3].clip(0,255).astype(np.uint8); src=cv2.inpaint(src,(bad*255).astype(np.uint8),7,cv2.INPAINT_TELEA); a[...,:3]=src
al=np.maximum(al,cv2.dilate(near,np.ones((3,3),np.uint8))/255.); al=al*(1-R)*(1-L); 
# one clean ink line
ink=np.zeros((H*Z,W*Z),np.uint8)
for P,w0 in ((face,5.2),(sh,5.4),(left,5.),(hb,5.),(et,4.2),(eb,5.)):
    n=len(P)
    for i in range(n-1):
        u=i/n; w=w0*(.72+.38*np.sin(u*9+1)**2); cv2.line(ink,tuple(np.round(P[i]*Z).astype(int)),tuple(np.round(P[i+1]*Z).astype(int)),255,max(1,int(w*Z)),cv2.LINE_AA)
ink=cv2.resize(ink,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
a[...,:3]=a[...,:3]*(1-ink[...,None])+np.array([28,14,12],np.float32)*ink[...,None]; al=np.maximum(al,ink); a[...,3]=al*255
cv2.imwrite(f,a.clip(0,255).astype(np.uint8)); b=(a[...,:3]*al[...,None]+np.array([200,60,200])*(1-al[...,None])).clip(0,255).astype(np.uint8); cv2.imwrite('/tmp/g.png',b)
