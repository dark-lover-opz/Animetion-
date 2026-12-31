# Cuts the character out of a frame: bg() puts the clean background where he was, matte() gives his exact shape.
import cv2,numpy as np,json,sys,os
from background import *
ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1); K={n:k for k,(a,b) in S.items() for n in range(a,b+1)}; PL={}; TT={}
def plate(k):
    if k not in PL: PL[k]=cv2.imread(f'pl/{k}.png'); TT[k]=json.load(open(f'pl/{k}.json'))
    return PL[k],TT[k]
def bg(n,f,k,m):
    P,T=plate(k); p=warp(P,T,n).astype(np.float32); w=(cv2.erode((m==0).astype(np.uint8),np.ones((3,3)))).astype(np.float32); r=(f.astype(np.float32)-p); lim=np.abs(r).max(2)<45; w*=lim; sg=(0,0); b=cv2.GaussianBlur(w,sg,45); c=cv2.GaussianBlur(r*w[...,None],sg,45)/(b[...,None]+1e-3); c=np.clip(c,-30,30); p=np.clip(p+c*np.clip(b*20,0,1)[...,None],0,255)
    a=cv2.GaussianBlur(cv2.erode(cv2.dilate(m,el(9)),el(3)).astype(np.float32),(0,0),2.2)[...,None]; return f*(1-a)+p*a,p
def matte(f,p,m,k,solid=None): # 1 inside the character
    d=np.abs(f.astype(np.float32)-p).max(2); h,s,v=cv2.split(cv2.cvtColor(f,cv2.COLOR_BGR2HSV)); blue=((h>84)&(h<119)&(s>58)&(v>24)); blue=blue|((h>112)&(h<131)&(s>42)&(v>160) if k not in('a','b','e','f') else (h>90)&(h<134)&(s>26)&(v>196))
    dark=(v<66)&(d>26); dark=dark&(cv2.dilate(blue.astype(np.uint8),el(11))>0) if k in 'ef' else dark; q=(((d>26)|blue)&(m>0)).astype(np.uint8)
    if k in 'ef': vv=v.astype(int); q=((blue|dark|((d>26)&(vv>105)&(cv2.dilate(blue.astype(np.uint8),el(41))>0))|((d>26)&(vv>175)&(cv2.dilate(blue.astype(np.uint8),el(121))>0)))&(m>0)).astype(np.uint8)
    if k in('h','j1','j2'): dark=dark&(cv2.dilate((blue).astype(np.uint8),el(11))>0) if k=='j1' else dark; r_,g_,b_=[f[...,i].astype(int) for i in(2,1,0)]; nb=cv2.dilate(blue.astype(np.uint8),el(35))>0; hot=((r_-g_>70)&(r_>112)&(d>30)&nb)|((b_>165)&(r_>188)&(r_-g_>24)&(d>30)&nb); q=((blue|dark|hot|((d>34)&(h>98)&(h<136)))&(m>0)).astype(np.uint8); rl=cv2.dilate((hot&(r_-g_>40)).astype(np.uint8),el(21 if k!='j1' else 7)); big=cv2.morphologyEx(cv2.copyMakeBorder(q,60,60,60,60,cv2.BORDER_REPLICATE),cv2.MORPH_CLOSE,el(39))[60:-60,60:-60]; q=q|(big&rl&(d>14).astype(np.uint8))
    if k=='j1': q=(((d>30)|blue|hot)&(m>0)).astype(np.uint8)
    if k=='a': B_,G_,R_=[f[...,i].astype(int) for i in range(3)]; q=(q>0)&~((R_>=G_-2)&(v>120)&(cv2.dilate(blue.astype(np.uint8),el(7))==0)); q=q.astype(np.uint8)
    if k=='b': z=q[600:,1230:1400]; z=cv2.copyMakeBorder(z,40,40,40,40,cv2.BORDER_REPLICATE); q[600:,1230:1400]=cv2.morphologyEx(((z>0)|(cv2.copyMakeBorder(((d>16)&(v>90)).astype(np.uint8)[600:,1230:1400],40,40,40,40,cv2.BORDER_REPLICATE)>0)).astype(np.uint8),cv2.MORPH_CLOSE,el(25))[40:-40,40:-40]
    if k=='c': L_=(np.arange(f.shape[1])[None]<700); nb=cv2.dilate(blue.astype(np.uint8),el(7))>0; q=np.where(L_,(blue|((v<95)&nb)),q>0).astype(np.uint8);
    P=100; q=cv2.copyMakeBorder(q,P,P,P,P,cv2.BORDER_REPLICATE); q=cv2.morphologyEx(q,cv2.MORPH_OPEN,el(5)); q=cv2.morphologyEx(q,cv2.MORPH_CLOSE,el(25 if k in('h','j2') else (7 if k=='j1' else (3 if k=='c' else 9)))); cs,hi=cv2.findContours(q,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); q[:]=0
    for i,c in enumerate(cs):
        if hi[0][i][3]<0 and cv2.contourArea(c)>400: cv2.drawContours(q,[c],-1,1,-1)
    # real openings (between arm and body) stay open: big holes where the picture equals the clean background
    if k in('d1','d2','g','h'): core=cv2.erode(q,el(13)); good=cv2.copyMakeBorder(((d>24)|blue).astype(np.uint8),P,P,P,P,cv2.BORDER_REPLICATE); q=core|(q&cv2.morphologyEx(good,cv2.MORPH_CLOSE,el(3)))
    if solid is not None: q[P:-P,P:-P]|=solid
    if k not in('a','e','c','j1'): cs2,_=cv2.findContours(q,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(q,cs2,-1,1,-1)
    for i,c in enumerate(cs):
        if k in('a','e','c','j1') and hi[0][i][3]>=0 and cv2.contourArea(c)>260: z=np.zeros_like(q); cv2.drawContours(z,[c],-1,1,-1); z=z[P:-P,P:-P]>0; (z.sum()>150 and np.median(d[z])<24 and not blue[z].mean()>.1) and q.__setitem__((slice(P,-P),slice(P,-P)),np.where(z&((solid==0) if solid is not None else True),0,q[P:-P,P:-P]))
    return cv2.GaussianBlur(q[P:-P,P:-P].astype(np.float32),(0,0),.8)
