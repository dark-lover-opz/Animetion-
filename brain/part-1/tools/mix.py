# the whole sound of the film: real music, recorded sounds, the two voices
import sys; sys.path.insert(0,'/home/claude/p2')
import numpy as np,subprocess,soundfile as sf,scipy.signal as g,functools,sys,math
from film import AT,VO,TOTAL,SH
R=48000; N=int((TOTAL+.0)*R); db=lambda v:10**(v/20); T=np.arange(N)/R
MD='/home/claude/jars/moodist/public/sounds/'; S='/home/claude/p2/sfx/'; BRO='/home/claude/p2/sep/bro_effects.wav'
@functools.lru_cache(80)
def full(f): return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2)
def rd(f,a=0,d=None,p=1.,rev=False):   # part of a recording; p: speed and pitch together
    f={'n':S+'ns/','k':S+'kn/','m':MD}[f[0]]+f[2:] if f[1]==':' else f; x=full(f); x=x[int(a*R):int((a+d*p)*R) if d else None]
    if p!=1: q=np.arange(0,len(x)-1.01,p); i=np.minimum(q.astype(int),len(x)-2); u=(q-i)[:,None]; x=x[i]*(1-u)+x[i+1]*u
    x=x.astype(np.float64).copy(); return x[::-1].copy() if rev else x
def filt(x,lo=None,hi=None,o=2):
    if hi: x=g.sosfilt(g.butter(o,hi,'low',fs=R,output='sos'),x,axis=0)
    if lo: x=g.sosfilt(g.butter(o,lo,'high',fs=R,output='sos'),x,axis=0)
    return x
def fade(x,a=.004,b=.05): n,m=min(len(x),int(a*R)),min(len(x),int(b*R)); x[:n]*=np.linspace(0,1,n)[:,None]; x[len(x)-m:]*=np.linspace(1,0,m)[:,None]**1.5; return x
def env(x,P): t=np.arange(len(x))/R; return x*np.interp(t,[p[0] for p in P],[db(p[1]) if p[1]>-90 else 0 for p in P])[:,None]
def ir(sec,seed=1,dark=3500,pre=.012): r=np.random.default_rng(seed).normal(0,1,(int(sec*R),2)); t=np.arange(len(r))/R; r*=np.exp(-t*6.9/sec)[:,None]; r=filt(r,180,dark); r=np.vstack([np.zeros((int(pre*R),2)),r]); return r/np.sqrt((r**2).sum(0))
IR={k:ir(*v) for k,v in dict(room=(.5,2,5200,.006),hall=(2.4,3,3400,.02),far=(4.2,4,2300,.05)).items()}
def rev(x,k,wet): y=np.stack([g.fftconvolve(x[:,i],IR[k][:,i]) for i in (0,1)],1); y[:len(x)]=y[:len(x)]*wet+x; y[len(x):]*=wet; return y
BUS={k:np.zeros((N+R*6,2)) for k in ('mus','sfx','amb','vo')}
def put(b,x,at,gain=0.,pan=0.): 
    j=int(round(at*R)); 
    if j<0: x=x[-j:]; j=0
    n=min(len(x),len(BUS[b])-j); BUS[b][j:j+n]+=x[:n]*db(gain)*np.array([min(1,1-pan),min(1,1+pan)])
def pk(x): return x/max(1e-6,np.abs(x).max())
def hit(f,at,gain,a=0,d=None,p=1.,pan=0.,lo=None,hi=None,wet=0,sp='hall',fo=.08,rv=False,fi=.003): # one sound, its loudest point at gain dB
    x=pk(filt(fade(rd(f,a,d,p,rv),fi,fo),lo,hi)); x=rev(x,sp,wet) if wet else x; put('sfx',x,at,gain,pan)
def bed(f,at,d,P,a=0,p=1.,lo=None,hi=None,b='amb',pan=0.):   # long sound, loudness by curve (dB rms)
    n=int(d*R); x=rd(f,a,None,p); 
    if len(x)<n+R:   # loop with a soft join
        y=x.copy(); k=int(.5*R)
        while len(y)<n+R: w=np.linspace(0,1,k)[:,None]; y=np.vstack([y[:-k],y[-k:]*np.sqrt(1-w)+x[:k]*np.sqrt(w),x[k:]])
        x=y
    x=filt(x[:n].copy(),lo,hi); x/=np.sqrt((x**2).mean())+1e-9; put(b,env(x,P),at,0,pan)
bro=lambda at,a,d,gain,**k: hit(BRO,at,gain,a,d,**k)
A=AT; E=lambda s:A[s]
# ================= music =================
H,NF='/home/claude/p2/mus/sb_hiraeth.mp3','/home/claude/p2/mus/sb_nightfall.mp3'
def mus(f,at,a,d,P,**k): x=rd(f,a,d); x=filt(x,k.get('lo'),k.get('hi')); put('mus',env(x,P),at)
star=E('s06')
mus(H,0,1.0,29.,[(0,-60),(1.5,-6),(5,-2.0),(5.8,-3.5),(9.6,-3.5),(10.6,-1),(11.8,-3.5),(15.2,-3.5),(16.,-1),(17.4,-3.5),(19.6,-2.5),(21,0.5),(star+.35,0),(star+1.6,-9),(E('s08'),-24),(28.,-90)])
t0=E('s11')-10.43   # the first big beat stands on the title
mus(NF,26.2,26.2-t0,E('s25')-26.2+.03,[(0,-60),(1.2,-10),(E('s09')-26.2-.05,-4),(E('s09')-26.2,-90),(E('s10')-26.2+.25,-90),(E('s10')-26.2+1.6,-6),(E('s11')-26.2-.03,4),(E('s11')-26.2,5.5),(E('s12')-26.2-.5,4),(E('s12')-26.2+.8,-1),(E('s14')-26.2,-1.),(E('s14')-26.2+2.4,1.5),(E('s15')-26.2+.3,-1.),(E('s24')-26.2-.4,-.5),(E('s24')-26.2,-1),(E('s25')-26.2,0),(E('s25')-26.2+.03,-90)])
F0=E('s35')-250.45; b=E('s25'); seg=lambda s:E(s)-b
x=rd(NF,b-F0,E('s35')-b+7.5); m=seg('s33')+.75; e=E('s35')-b; low=filt(x,None,420,2); w=np.interp(np.arange(len(x))/R,[0,m-.02,m+.05,e-.72,e-.05,e+99],[0,0,1,1,0,0])[:,None]   # when the X breaks, the music sinks under water
x=x*(1-w)+low*w*db(1.5); put('mus',env(x,[(0,-2.5),(.7,-2.5),(.75,-5),(1.6,-1.5),(seg('s31'),-1),(seg('s32'),-2.2),(seg('s33'),-1.5),(m,-2),(m+.3,-12),(e-.8,-12),(e-.02,2.5),(e+.8,2.5),(e+3,0),(e+6,-14),(e+7.5,-60)]),b)
c0=E('s39')-223.42; a=E('s36')+.3; mus(H,a,a-c0,TOTAL-a,[(0,-60),(2.2,-2),(E('s37')-a+3,0),(E('s39')-a-.1,0),(E('s39')-a+.6,1),(E('s39')-a+4.6,1),(E('s39')-a+6,2),(E('s40')-a+1,1),(TOTAL-a-2.8,-5),(TOTAL-a-.05,-70)])
# ================= places (wind, air, rumble) =================
bed('m:nature/wind.mp3',0,24.5,[(0,-60),(1.5,-31),(11,-32),(20,-33),(23.4,-33),(24.3,-60),(24.5,-90)]); bed('n:AMB_01_1_Air_Loop.ogg',0,24.5,[(0,-60),(2,-38),(23.4,-38),(24.3,-90)]); bed('m:animals/birds.mp3',4.6,12.8,[(0,-70),(1.5,-41),(8,-42),(12.8,-75)],lo=900)
bed('n:AMB_04_2_Air_Loop.ogg',E('s10')+.4,E('s25')-E('s10')+3,[(0,-60),(1.2,-24),(4,-30),(8,-31),(20,-33),(30,-33),(38,-30),(40.4,-80)]); bed('n:SFX_HydroThermal_Vents_Loop.ogg',E('s10')+.3,E('s25')-E('s10')+2,[(0,-60),(.8,-20),(3,-27),(8,-34),(30,-36),(37,-28),(39.4,-80)],hi=300); bed('m:nature/howling-wind.mp3',E('s12')-.3,29,[(0,-70),(1.5,-30),(6,-32),(14,-35),(24,-33),(29,-75)]); bed('m:nature/campfire.mp3',E('s12'),7,[(0,-60),(1,-39),(6,-42),(7,-80)],lo=700)
bed('n:INT_Grab_Orb_Deep_Loop.ogg',E('s14')+.5,E('s22')-E('s14'),[(0,-60),(2,-26),(4,-25),(8,-29),(14,-27),(18.4,-27),(19.3,-80)],hi=700); bed('n:INT_Grab_Orb_Scary_Loop.ogg',E('s14')+.5,5.5,[(0,-70),(2,-33),(2.6,-30),(5.5,-80)])
bed('n:AMB_04_2_Air_Loop.ogg',E('s25'),E('s33')-E('s25')+1,[(0,-26),(2,-22),(5,-21),(9,-23),(16.5,-20),(17.4,-70)],a=20); bed('k:thrusterFire_001.ogg',E('s31')+.2,E('s33')+.75-E('s31'),[(0,-50),(.15,-18),(2.8,-17),(4.6,-19),(5.1,-24),(5.2,-90)],p=.8); bed('n:SFX_Orb_Electricity_Loop.wav',E('s31')+.2,E('s33')+.7-E('s31'),[(0,-60),(.2,-19),(4.8,-19),(4.95,-90)],p=1.2)
bed('m:nature/howling-wind.mp3',E('s36'),E('s38')-E('s36')+.3,[(0,-60),(.9,-27),(3,-25),(5.6,-26),(6,-36),(6.3,-90)],a=9,p=1.25); bed('n:AMB_04_2_Air_Loop.ogg',E('s36'),6.2,[(0,-60),(.9,-29),(5.4,-28),(6.0,-90)],a=40,p=1.3)
bed('m:nature/wind.mp3',E('s38')+.6,TOTAL-E('s38')-.6,[(0,-70),(2,-37),(3.6,-30),(6,-28),(9.5,-29),(12.5,-36),(16.2,-80)],a=30); bed('m:nature/howling-wind.mp3',E('s39')-.3,8.8,[(0,-70),(1.6,-31),(6,-32),(8.8,-80)],a=30); bed('n:SFX_HydroThermal_Vents_Loop.ogg',E('s39'),8.4,[(0,-60),(1.2,-33),(6.5,-34),(8.4,-80)],hi=260)
# ================= sounds that belong to a moment =================
s=E('s01'); hit('n:SFX_Beat03_WindGust.ogg',s+.2,-24,p=.8,wet=.4); hit('n:SFX_Beat03_WindGust.ogg',E('s02')-.8,-24,p=.7,wet=.3,pan=-.3); hit('n:SFX_Beat03_WindGust.ogg',E('s03')-.6,-25,p=.9,pan=.3)
for i,(t,p) in enumerate(((.4,1.),(2.6,.9),(4.4,1.1))): hit(f'k:cloth{i+1}.ogg',E('s03')+t,-33,p=p,pan=.2-.2*i)
s=E('s05'); hit('k:cloth4.ogg',s+.25,-24,p=1.1); hit('k:cloth2.ogg',s+.75,-22,p=1.3); hit('k:impactSoft_heavy_001.ogg',s+1.2,-17,p=1.25,wet=.2,sp='room'); hit('m:things/wind-chimes.mp3',s+1.22,-20,a=2.0,d=2.2,lo=900,wet=.5,fo=1.2)
s=E('s06'); hit('m:things/singing-bowl.mp3',s+.3,-15,a=.0,d=3.2,p=1.6,wet=.5,fo=1.,fi=.4); hit('k:impactBell_heavy_002.ogg',s+.38,-19,p=1.9,wet=.8,sp='far'); hit('n:SFX_tinnitus.ogg',s+.2,-27,a=2.6,d=4.5,fo=.4); bed('k:forceField_002.ogg',s+.8,4.0,[(0,-60),(1,-34),(2.6,-24),(3.9,-14),(4.,-90)],p=.5,b='sfx')
s=E('s07'); [hit('k:impactSoft_heavy_000.ogg',s+t,-9+q,p=.62,hi=170,wet=.1,sp='room') for t,q in ((.12,0),(.36,-4),(.86,1),(1.08,-3),(1.52,2))]
s=E('s08'); hit('n:SFX_Thunder_03.ogg',s-1.15,-8,a=.9,d=2.15,rv=True,fo=.01,fi=1.2); bro(s+.05,1.7,.95,-8,fi=.5,fo=.02); hit('k:thrusterFire_004.ogg',s-.2,-13,d=1.2,p=1.5,fi=1.,fo=.01)
s=E('s09'); hit('k:impactPunch_heavy_000.ogg',s,-3,p=.9); bro(s,23.85,.35,-5); hit('n:SFX_Beat03_WindGust.ogg',s-.12,-9,a=.7,d=.5,p=2.2); hit('k:impactPunch_medium_002.ogg',s+.2,-6,p=.8); hit('n:SFX_Thunder_02.ogg',s+.3,-3.5,a=.9,d=.36,fo=.03); hit('k:explosionCrunch_002.ogg',s+.3,-4,p=.7,d=.36,fo=.03); bro(s+.3,87.75,.38,-5,fo=.03); hit('n:SFX_tinnitus.ogg',s+.62,-20,a=4.4,d=1.4,fo=.9)
s=E('s10'); 
for f,q,a_,d_,p_ in (('n:SFX_Thunder_03.ogg',-1.5,.25,6.,.9),('k:lowFrequency_explosion_000.ogg',-1.5,0,None,.62),('n:SFX_Polaris_Destruction.ogg',-6,5.1,5.5,.9),('n:SFX_Sub_Hits_Seabed.ogg',-3,0,None,.8),('n:SFX_Kraken_Ship_Impact_02.ogg',-5,0,5,.7)): hit(f,s+.02,q,a_,d_,p_,fo=1.4,wet=.25)
bro(s+.04,13.3,2.4,-6,fo=.8); hit('m:nature/waterfall.mp3',s+.1,-11,a=4,d=2.4,p=.6,fi=.4,fo=1.4)
for i in range(12): hit(f'k:impactMining_00{i%5}.ogg',s+.35+i*.19+.05*math.sin(i*7),-15-i*.6,p=.6+.05*(i%4),pan=.8*math.sin(i*2.3),wet=.2)
s=E('s11'); hit('n:SFX_Kraken_Ship_Impact_01.ogg',s,-3.5,p=.72,wet=.35,sp='far'); hit('k:lowFrequency_explosion_001.ogg',s,-2.5,p=.55,fo=.5); bro(s,41.25,1.3,-8,fo=.6); hit('n:SFX_Thunder_02.ogg',s+1.5,-13,p=.85,wet=.4,sp='far',pan=.4); hit('k:impactBell_heavy_001.ogg',s+.02,-17,p=.6,wet=.9,sp='far')
s=E('s12'); hit('k:footstep_grass_002.ogg',s+1.7,-24,p=.8); hit('k:cloth3.ogg',s+1.6,-26); hit('n:SFX_Thunder_02.ogg',s+.9,-22,p=.7,hi=400,wet=.5,sp='far',pan=-.5)
s=E('s13'); [hit(f'k:footstep_concrete_00{i}.ogg',s+t,-18,p=.75,wet=.25) for i,t in enumerate((.12,.52))]; hit('k:footstep_grass_001.ogg',s+.13,-17,p=.7); hit('k:footstep_grass_003.ogg',s+.53,-18,p=.7)
s=E('s14'); bed('n:SFX_Orb_Electricity_Loop.wav',s+.5,3.7,[(0,-70),(.8,-30),(2.0,-20),(2.1,-12),(2.5,-20),(3.7,-60)],p=1.1,b='sfx'); hit('k:forceField_001.ogg',s+.6,-22,p=.4,fo=.6,wet=.3)
for i,t in enumerate((.75,1.15,1.5,1.85,2.15,2.4)): hit(f'k:laserLarge_00{i%5}.ogg',s+t,-24+i*1.6,p=.55+.07*i,lo=200,wet=.3,pan=.3*(-1)**i)
bro(s+2.5,54.85,1.5,-4,fo=.5); hit('n:SFX_Thunder_02.ogg',s+2.55,-7,a=.9,d=3,wet=.2,fo=1.); hit('k:lowFrequency_explosion_000.ogg',s+2.5,-5,p=.6); hit('k:impactPlate_heavy_002.ogg',s+2.55,-13,p=.6,wet=.5)
s=E('s15'); hit('n:SFX_Kraken_Underwater_Roar.ogg',s-.2,-24,p=.6,hi=500,wet=.3)
s=E('s17'); 
for i,t in enumerate((0,.571,1.143,1.714,2.286)): hit('k:impactSoft_heavy_00%d.ogg'%(i%5),s+t+.02,-7,p=.62,hi=420,wet=.15); hit('k:impactMining_00%d.ogg'%(i%5),s+t+.02,-17,p=.6,wet=.15); hit('k:footstep_concrete_00%d.ogg'%(i%5),s+t+.02,-15,p=.6)
s=E('s18'); bro(s-.03,54.9,1.2,-5,fo=.4); hit('n:SFX_Thunder_02.ogg',s,-8,a=.92,d=1.5,p=1.1,fo=.8); hit('k:lowFrequency_explosion_001.ogg',s,-6,p=.7); bed('n:SFX_Orb_Electricity_Loop.wav',s,1.5,[(0,-14),(.4,-20),(1.4,-26),(1.5,-90)],p=1.3,b='sfx')
s=E('s19'); hit('n:SFX_Beat03_WindGust.ogg',s-.3,-19,p=.6,hi=900)
s=E('s20'); hit('n:SFX_Sub_Hits_Seabed.ogg',s,-9,p=.6,fo=.4); 
s=E('s21'); hit('n:SFX_Kraken_Underwater_Roar.ogg',s-.1,-14,p=.5,hi=420,d=2.2,fo=.6,fi=.3); hit('n:SFX_Beat03_WindGust.ogg',s+.05,-13,p=.55,hi=700); hit('n:SFX_Sub_Hits_Seabed.ogg',s+1.1,-8,p=.55)
s=E('s23'); hit('n:SFX_Kraken_Angry_Roar.ogg',s+.0,-22,a=.4,d=1.6,p=.55,hi=900,wet=.2); bed('n:SFX_Orb_Electricity_Loop.wav',s,1.85,[(0,-50),(.6,-28),(1.5,-19),(1.84,-12),(1.85,-90)],p=1.2,b='sfx'); hit('n:SFX_Thunder_01.ogg',s+.2,-12,a=2.6,d=1.65,fi=.8,fo=.02)
s=E('s24'); bro(s-.02,75.0,1.22,-3,fo=.05); hit('n:SFX_Thunder_02.ogg',s,-3,a=.9,d=1.6,fo=.6); hit('k:explosionCrunch_003.ogg',s,-7,p=.8); bed('n:SFX_Orb_Electricity_Loop.wav',s,1.22,[(0,-9),(.3,-14),(1.,-11),(1.21,-8),(1.22,-90)],p=1.5,b='sfx'); hit('k:forceField_003.ogg',s+.35,-13,p=.6)
s=E('s25'); hit('n:SFX_Beat03_WindGust.ogg',s+.02,-4,a=.2,d=.75,p=1.6,fo=.02); hit('k:thrusterFire_002.ogg',s+.05,-10,d=.72,p=2.,fi=.5,fo=.01); h=s+.75
for f,q,a_,d_,p_ in (('k:impactPunch_heavy_001.ogg',-1.5,0,None,.75),('k:explosionCrunch_000.ogg',-3,0,None,.62),('k:lowFrequency_explosion_000.ogg',-1.5,0,None,.7),('n:SFX_Thunder_02.ogg',-3,.92,3.,1.),('n:SFX_Kraken_Ship_Impact_02.ogg',-4,0,3,.8)): hit(f,h,q,a_,d_,p_,fo=.8)
bro(h,13.32,1.9,-4,fo=.7); bed('n:SFX_Orb_Electricity_Loop.wav',h+.2,1.6,[(0,-11),(.5,-15),(1.5,-22),(1.6,-60)],p=1.4,b='sfx')
for i in range(12): hit(f'k:impactMining_00{(i*3)%5}.ogg',h+.25+i*.1,-13-i*.5,p=.7+.08*(i%4),pan=.8*math.sin(i*2.1))
s=E('s26')
for i in range(15):
    t=.06+i*.2027
    if t<1.12: hit(f'k:footstep_concrete_00{i%5}.ogg',s+t,-11,p=.9+.05*(i%3)); hit(f'k:footstep_grass_00{i%5}.ogg',s+t,-14,p=.9)
for i in range(7):
    t=.15+i*.42
    if t<2.95: hit('n:SFX_Thunder_02.ogg',s+t,-4.5 if i%2 else -3.5,a=.93,d=.75,p=1.05+.08*(i%3),fo=.45,pan=.5); hit(f'k:explosionCrunch_00{i%5}.ogg',s+t,-9,p=.85,pan=.4); hit(f'k:laserLarge_00{i%5}.ogg',s+t,-15,p=.8,pan=.5); hit(f'k:impactMining_00{i%5}.ogg',s+t+.12,-12,p=.75,pan=.6)
hit('n:SFX_Beat03_WindGust.ogg',s+1.2,-9,a=.5,d=.9,p=1.5); hit('k:impactPunch_medium_001.ogg',s+2.14,-7,p=.75); hit('k:impactSoft_heavy_002.ogg',s+2.14,-7,p=.7); hit('k:explosionCrunch_002.ogg',s+2.15,-13,p=.8); bed('m:nature/waterfall.mp3',s,3.,[(0,-40),(.3,-25),(2.8,-24),(3.,-90)],p=1.1,b='sfx',lo=300)
s=E('s27'); [hit(f,s,q,a_,d_,p_,fo=.6) for f,q,a_,d_,p_ in (('k:lowFrequency_explosion_001.ogg',-2,0,None,.75),('k:explosionCrunch_004.ogg',-3,0,None,.65),('n:SFX_Thunder_03.ogg',-5,.4,1.8,1.2),('n:SFX_Mast_Break.ogg',-7,3.6,1.6,.9))]; bro(s,30.0,1.6,-4,fo=.4); hit('n:SFX_Beat03_WindGust.ogg',s+.6,-6,a=.3,d=.95,p=1.3,fo=.05)
s=E('s28'); bro(s,77.7,1.5,-4,fo=.03); hit('k:thrusterFire_003.ogg',s,-7,d=1.5,p=1.4,fi=.2,fo=.01); hit('n:SFX_Kraken_Angry_Roar.ogg',s+.02,-9,a=.5,d=1.45,p=.72,fo=.1); bed('n:SFX_Orb_Electricity_Loop.wav',s,1.5,[(0,-14),(.8,-14),(1.48,-8),(1.5,-90)],p=1.5,b='sfx'); hit('n:SFX_Beat03_WindGust.ogg',s+.55,-6,a=.2,d=.95,p=1.2,fo=.02)
s=E('s29'); hit('n:SFX_Sub_Hits_Seabed.ogg',s,-7,p=.8); hit('n:SFX_Thunder_01.ogg',s+.05,-13,a=4.8,d=.68,fi=.6,fo=.02); h=s+.75; bro(h-.05,71.1,1.55,-3.5,fo=.3); hit('k:impactBell_heavy_000.ogg',h,-9,p=.7,wet=.6); hit('k:forceField_000.ogg',h,-7,p=.6); hit('k:lowFrequency_explosion_000.ogg',h,-4,p=.8); bed('m:nature/campfire.mp3',h,1.6,[(0,-15),(1.4,-19),(1.6,-90)],p=.8,b='sfx')
s=E('s30'); hit('n:SFX_Beat03_WindGust.ogg',s-.1,-9,a=.4,d=1.1,p=1.4); hit('m:things/singing-bowl.mp3',s+.3,-13,d=1.6,p=1.2,wet=.4,fi=.3,fo=.3); bro(s+.3,72.4,1.15,-7,fi=.2,fo=.05); bed('n:SFX_Orb_Shell_Loop.wav',s+.2,1.35,[(0,-50),(.6,-19),(1.3,-10),(1.35,-90)],p=1.3,b='sfx')
s=E('s31'); [hit(f,s,q,a_,d_,p_,fo=.8) for f,q,a_,d_,p_ in (('k:impactPunch_heavy_003.ogg',0,0,None,.7),('k:lowFrequency_explosion_001.ogg',-1,0,None,.65),('k:explosionCrunch_001.ogg',-2.5,0,None,.6),('n:SFX_Kraken_Ship_Impact_01.ogg',-2.5,0,4,.8),('n:SFX_Thunder_03.ogg',-3,.3,3.5,1.1),('k:impactPlate_heavy_000.ogg',-6,0,None,.5))]; bro(s,87.2,1.0,-3,fo=.1); bro(s+.27,82.0,.9,-6,fo=.4); hit('k:impactBell_heavy_003.ogg',s+.01,-12,p=.5,wet=.7)
[bro(s+at,fr_/30,d_,-3,fo=.05) for at,fr_,d_ in ((.0,597,.73),(.76,629,.73),(1.51,664,.72),(2.23,2424,.77))]
for i,t in enumerate((.75,1.5,2.25)): hit('n:SFX_Thunder_02.ogg',s+t,-6,a=.92,d=.8,p=1.+.1*i,pan=.4*(-1)**i,fo=.5); hit(f'k:impactPunch_heavy_00{i}.ogg',s+t,-7,p=.7)
s=E('s32'); hit('n:SFX_Beat03_WindGust.ogg',s-.05,-9,a=.5,d=.8,p=1.6); hit('k:explosionCrunch_002.ogg',s,-9,p=.8)
s=E('s33'); [hit(f'k:impactGlass_heavy_00{i%5}.ogg',s+t,-15+i,p=.9+.07*i,wet=.2) for i,t in enumerate((.14,.3,.42,.52,.6,.67))]; h=s+.75; [hit(f'k:impactGlass_heavy_00{i%5}.ogg',h+.02*i,-3-i,p=.62+.12*i,wet=.6,pan=.3*(-1)**i) for i in range(6)]; hit('n:SFX_Kraken_Ship_Impact_01.ogg',h,-6,p=.9,hi=2500,d=1.5,fo=1.); hit('k:impactBell_heavy_004.ogg',h,-10,p=1.4,wet=1.,sp='far'); [hit(f'k:impactGlass_heavy_00{i%5}.ogg',h+.15+.09*i,-17-i,p=1.5+.1*i,wet=.6,pan=.5*(-1)**i) for i in range(7)]
s=E('s34'); [hit('k:impactSoft_heavy_000.ogg',s+t,q,p=.58,hi=160) for t,q in ((.12,-7),(.38,-11),(1.05,-7),(1.3,-11))]; hit('m:nature/droplets.mp3',s+1.25,-22,a=.42,d=.5,wet=.7); bro(s+1.42,75.05,.85,-8,fi=.3,fo=.02); bed('n:SFX_Orb_Electricity_Loop.wav',s+1.4,.86,[(0,-40),(.5,-16),(.84,-7),(.86,-90)],p=1.4,b='sfx'); hit('n:SFX_Thunder_03.ogg',s+1.2,-10,a=.6,d=1.05,rv=True,fi=.8,fo=.01)
s=E('s35'); 
for f,q,a_,d_,p_ in (('n:SFX_Thunder_03.ogg',-1,.25,7.,.85),('k:lowFrequency_explosion_000.ogg',-1,0,None,.5),('n:SFX_Polaris_Destruction.ogg',-4,5.1,6.,.85),('k:explosionCrunch_000.ogg',-3,0,None,.5),('n:SFX_Kraken_Ship_Impact_02.ogg',-3,0,6,.65),('k:impactPunch_heavy_004.ogg',-2,0,None,.6)): hit(f,s+.01,q,a_,d_,p_,fo=1.8,wet=.25)
bro(s,13.3,2.6,-4,fo=1.); [hit(f'k:impactMining_00{i%5}.ogg',s+.4+i*.13,-12-i*.6,p=.6+.06*(i%4),pan=.8*math.sin(i*2.3),wet=.2) for i in range(14)]
s=E('s37'); hit('n:SFX_Sub_Hits_Seabed.ogg',s+3.0,-6,p=.8,hi=700,wet=.3); hit('n:SFX_Sub_Thud_On_Deck.ogg',s+3.0,-9,p=.7,hi=900,wet=.3)
s=E('s38'); [hit('k:impactSoft_heavy_000.ogg',s+t,q,p=.58,hi=150) for t,q in ((.75,-15),(1.0,-19),(1.8,-13),(2.05,-17))]; hit('k:footstep_grass_004.ogg',s+2.6,-22,p=.7); hit('k:cloth1.ogg',s+2.7,-24,p=.8)
s=E('s39'); hit('n:SFX_Thunder_02.ogg',s+.35,-14,p=.75,hi=900,wet=.6,sp='far',pan=-.3); hit('n:SFX_Thunder_03.ogg',s+3.9,-14,p=.8,hi=700,wet=.5,sp='far',pan=-.2,fo=2.); hit('n:SFX_Beat03_WindGust.ogg',s+2.2,-17,p=.7,pan=.4); hit('n:SFX_Beat03_WindGust.ogg',s+5.4,-18,p=.8,pan=-.4)
L_=s+4.42+.60; hit('k:cloth4.ogg',s+4.5,-20,p=.8); hit('k:footstep_concrete_002.ogg',s+4.55,-17,p=.6); hit('n:SFX_Beat03_WindGust.ogg',L_-.14,-9,a=.3,d=1.3,p=1.25,fo=.7); hit('k:impactPunch_heavy_002.ogg',L_,-9,p=.7,wet=.15); hit('k:lowFrequency_explosion_001.ogg',L_,-11,p=.8,fo=.6); hit('k:explosionCrunch_001.ogg',L_+.01,-15,p=.8); hit('k:thrusterFire_002.ogg',L_+.05,-19,d=1.6,p=1.1,fi=.05,fo=1.2,lo=250); [hit(f'k:impactMining_00{i%5}.ogg',L_+.3+i*.13,-19-i,p=.8+.06*(i%3),pan=.5*math.sin(i*2.1)) for i in range(6)]
s=E('s40'); hit('k:lowFrequency_explosion_001.ogg',s+.35,-13,p=.5,hi=300,wet=.4,sp='far')
# ================= voices =================
LV=dict(g1=-15.5,f1a=-15.5,g2=-15.,f3=-13,g4=-14.5,d1=-15,g5=-14,d2a=-15.5,d2b=-14,d3a=-15.5,d3b=-15,g6=-14,d4=-14.5,g7=-11.5,f2=-15,f1b=-15,g8a=-15,g8b=-14.5)
SPAN=[]
for k,sh,at in VO:
    x,sr=sf.read(f'/home/claude/p2/vo/final/{k}.wav',dtype='float64'); x=g.resample_poly(x,2,1); x=g.sosfilt(g.butter(2,75,'high',fs=R,output='sos'),x); r=np.sqrt((x[np.abs(x)>.02*np.abs(x).max()]**2).mean()); x=x/r; x=np.tanh(x*.42)/.42; y=np.stack([x,x],1)
    dark=k[0]=='d'; 
    if dark:   # deeper body and a big dark room, like in the brother's film
        lowp=g.sosfilt(g.butter(2,260,'low',fs=R,output='sos'),x); y+=lowp[:,None]*.45; d=int(.018*R); z=np.zeros_like(y); z[d:]=y[:-d]; y=y+z*.22*np.array([1,-1]); y=rev(y,'hall',.30)
    elif k=='f1b' and sh=='s37': y=rev(filt(y,160,5200),'far',.55); 
    elif k in ('g4','g7'): y=rev(y,'far',.34 if k=='g4' else .16)
    elif k in ('g1','g8a','g8b'): y=rev(y,'room',.16)
    else: y=rev(y,'hall',.13)
    put('vo',y,E(sh)+at,LV[k]); SPAN.append((k,E(sh)+at,E(sh)+at+len(x)/R))
if __name__=='__main__':
    n=N; M_,X,B_,V=(BUS[k][:n] for k in ('mus','sfx','amb','vo'))
    # the music goes a little down while somebody speaks
    duck=np.ones(n)
    for k,a,b in SPAN: d=db(-1.5 if k in ('g7','f3') else -4.0); w=np.interp(T,[a-.25,a,b,b+.45],[1,d,d,1]); duck=np.minimum(duck,w)
    mg=float(sys.argv[1]) if len(sys.argv)>1 else 0.
    M2=M_*duck[:,None]*db(mg); X2=X*np.sqrt(duck)[:,None]; M2=M2*db(2.5); X2=X2*db(-4.5); mix=M2+X2+B_*duck[:,None]*db(1)+V
    # gentle limiter with look-ahead
    pre=db(-.6); y=mix*pre; pkv=np.abs(y).max(1); L=int(.004*R); c=db(-1.2); need=np.minimum(1,c/np.maximum(pkv,1e-9)); from scipy.ndimage import minimum_filter1d; need=minimum_filter1d(need,2*L+1); a=np.exp(-1/(.09*R)); out=np.empty(n); q=1.
    for i in range(0,n,24): v=need[i:i+24].min(); q=v if v<q else 1-(1-q)*a**24 if 1-(1-q)*a**24<v else v; out[i:i+24]=q
    k=np.hanning(2*L+1); out=np.convolve(np.minimum(out,need),k/k.sum(),'same'); y*=out[:,None]; y=np.clip(y,-db(-1.),db(-1.)); f=int(.4*R); y[-f:]*=np.linspace(1,0,f)[:,None]
    sf.write('/home/claude/p4/mix.wav',y,R); [sf.write(f'/home/claude/p4/stem_{a}.wav',(b*.7).astype(np.float32),R) for a,b in (('mus',M2),('sfx',X2+B_),('vo',V))]
    print('smallest gain',round(20*np.log10(out.min()),1)); rm=lambda z:20*np.log10(np.sqrt((z**2).mean())+1e-9)
    for s,_,d in ((s,a,d) for a,s,d in SH): i,j=int(AT[s]*R),int((AT[s]+d)*R); print(s,round(AT[s],1),'all %.0f mus %.0f sfx %.0f vo %.0f'%(rm(y[i:j]),rm(M2[i:j]),rm(X2[i:j]+B_[i:j]),rm(V[i:j])))
