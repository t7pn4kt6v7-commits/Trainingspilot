# Bewegungen: Winkel je Haltung (wie POSE in spieler.py), weich überblendet, je Bild 22 Knochendrehungen + Höhe/Versatz der Hüfte
def misch(a,b,u):
    o={}
    for k in set(a)|set(b):
        x,y=a.get(k,0),b.get(k,0)
        if isinstance(x,tuple) or isinstance(y,tuple):
            x=x or (0,)*3; y=y or (0,)*3; o[k]=tuple(p+(q-p)*u for p,q in zip(x,y))
        else: o[k]=x+(y-x)*u
    return o
def folge(keys,n,loop=False): # keys: [(Zeit 0-1, Haltung)], glatt über Kosinus
    r=[]
    for i in range(n):
        t=i/n if loop else i/(n-1)
        for (a,p),(b,q) in zip(keys,keys[1:]):
            if a<=t<=b+1e-9: u=(t-a)/(b-a); r.append(misch(p,q,(1-math.cos(u*math.pi))/2)); break
    return r
def zyklus(f,n): return [f(i/n*2*math.pi) for i in range(n)]
c_,s_=math.cos,math.sin
def bein(f,vor,hin,kn,fuss=0): # Schwungphase hebt das Knie, Standphase fast gestreckt
    m,a=(vor+hin)/2,(vor-hin)/2; return (m+a*c_(f), 12+kn*max(0,-s_(f-.35))**1.3+(8*max(0,s_(f))), 2)
def lauf(f): return dict(lean=11,L=bein(f,52,-28,84),R=bein(f+math.pi,52,-28,84),aL=(-6-40*c_(f),12,82),aR=(-6+40*c_(f),12,82),tw=8*c_(f),up=.05*abs(s_(f+.35))**1.2)
def geh(f): return dict(lean=3,L=bein(f,25,-17,42),R=bein(f+math.pi,25,-17,42),aL=(-20*c_(f),10,26),aR=(20*c_(f),10,26),tw=4*c_(f),up=.008*abs(s_(f)))
def halt(f): d=lauf(f); d.update(lean=7,aL=(38,6,62),aR=(38,6,62),tw=3*c_(f)); return d
def prellt(f): d=lauf(f); d.update(aR=(30+12*s_(2*f),16,40)); return d
def steh(f): return dict(lean=3+.8*s_(f),L=(8,12,6),R=(-2,8,7),aL=(6+2*s_(f),12+c_(f),24),aR=(-2-2*s_(f),12+c_(f),26),tw=1.5*s_(f))
def bereit(f): b=abs(s_(f)); return dict(lean=17,L=(34+5*b,48+9*b,15),R=(26+5*b,50+9*b,15),aL=(18,36,48),aR=(16,36,48),tw=3*s_(f),up=.012*b)
def torw(f): b=abs(s_(f)); return dict(lean=15,L=(34+6*b,54+9*b,18),R=(34+6*b,54+9*b,18),aL=(42,36,58+6*b),aR=(42,36,58+6*b),tw=0,up=.015*b)
def seit(f): return dict(lean=15,L=(30,48+10*s_(f),16+13*c_(f)),R=(30,48-10*s_(f),16+13*c_(f)),aL=(20,38,46),aR=(18,38,46),tw=0,up=.02*abs(s_(f)))
def trainer(f): return dict(lean=1+.5*s_(f),L=(4,6,8),R=(-2,6,8),aL=(6,12,22),aR=(46+4*s_(f),16,70),tw=3*s_(f))
def knieheb(f): d=lauf(f); d.update(lean=3,L=bein(f,82,2,92),R=bein(f+math.pi,82,2,92)); return d
def huepf(f): h=max(0,s_(f)); t=max(0,-s_(f)); return dict(lean=8+8*t,L=(12+24*t,20+44*t+18*h,5),R=(12+24*t,20+44*t+18*h,5),aL=(-20+50*h,16,40),aR=(-20+50*h,16,40),tw=0,up=.26*h)
ST=steh(0); BR=bereit(0)
AUS=dict(lean=10,L=(20,26,5),R=(-48,78,8),aL=(38,40,40),aR=(-34,30,34),tw=14)
TRF=dict(lean=0,L=(-4,16,7),R=(24,20,5),aL=(14,46,30),aR=(-8,36,34),tw=-4)
NACH=dict(lean=-5,L=(-12,10,7),R=(58,14,4),aL=(-22,44,34),aR=(36,34,34),tw=-14,up=.01)
IAUS=dict(lean=6,L=(14,22,5),R=(-28,46,14),aL=(20,26,36),aR=(-18,24,34),tw=6)
INACH=dict(lean=2,L=(-3,14,6),R=(34,14,10),aL=(-8,30,32),aR=(14,26,32),tw=-6)
HOCK=dict(lean=20,L=(48,78,6),R=(48,78,6),aL=(-40,20,30),aR=(-40,20,30),tw=0)
SPR=dict(lean=-12,L=(-14,34,5),R=(-20,44,5),aL=(50,44,60),aR=(50,44,60),tw=0,up=.34)
KOPF=dict(lean=20,L=(10,26,5),R=(4,32,5),aL=(-10,40,70),aR=(-10,40,70),tw=0,up=.30)
LAND=dict(lean=12,L=(32,52,8),R=(32,52,8),aL=(10,34,44),aR=(10,34,44),tw=0)
WUP=dict(lean=-10,L=(14,18,6),R=(-14,22,6),aL=(165,14,62),aR=(165,14,62),tw=0)
WAB=dict(lean=14,L=(18,24,6),R=(-22,18,6),aL=(84,10,16),aR=(84,10,16),tw=0)
UNT=dict(lean=16,L=(28,40,8),R=(28,40,8),aL=(20,8,10),aR=(20,8,10),tw=0)
UNTV=dict(lean=4,L=(12,18,8),R=(8,16,8),aL=(76,8,14),aR=(76,8,14),tw=0)
FANG=dict(lean=6,L=(16,26,10),R=(8,24,10),aL=(74,10,34),aR=(74,10,34),tw=0)
HALT=dict(lean=5,L=(8,12,7),R=(-2,10,7),aL=(40,4,64),aR=(40,4,64),tw=0)
JU=dict(lean=-4,L=(4,10,9),R=(-3,10,9),aL=(160,24,16),aR=(160,24,16),tw=0,up=.0)
JU2=dict(JU,L=(14,30,9),R=(10,30,9),up=.16)
HECH=dict(lean=8,roll=72,L=(10,16,6),R=(26,50,16),aL=(150,26,8),aR=(160,16,10),tw=0,up=.34)
HECA=dict(lean=18,roll=22,L=(36,66,20),R=(30,40,24),aL=(90,40,30),aR=(70,40,30),tw=0)
HECL=dict(HECH,up=.04)
GRUND=dict(lean=8,roll=84,L=(28,44,6),R=(40,70,12),aL=(120,20,40),aR=(120,10,40),tw=0,up=.0)
TAKL=dict(lean=12,L=(8,46,8),R=(50,18,8),aL=(20,50,30),aR=(-10,46,34),tw=-6)
ZEIG=dict(lean=1,L=(4,6,8),R=(-2,6,8),aL=(6,12,22),aR=(92,20,8),tw=-6)
PF=dict(lean=1,L=(4,6,8),R=(-2,6,8),aL=(6,12,22),aR=(56,14,110),tw=0)
SITZ=dict(lean=-8,L=(88,26,14),R=(88,26,14),aL=(-34,16,8),aR=(-34,16,8),tw=0,sitz=1)
HOCKE=dict(lean=24,L=(88,128,16),R=(88,128,16),aL=(50,16,20),aR=(50,16,20),tw=0)
SOHL=dict(lean=2,L=(0,10,6),R=(44,48,4),aL=(14,26,30),aR=(-6,26,34),tw=0)
def kriech(f): return dict(lean=72,L=(78+16*c_(f),88,8),R=(78-16*c_(f),88,8),aL=(70-18*c_(f),8,0),aR=(70+18*c_(f),8,0),tw=0)
def hampel(f): u=(1-c_(f))/2; return dict(lean=1,L=(4,10,4+20*u),R=(4,10,4+20*u),aL=(10,20+140*u,6),aR=(10,20+140*u,6),tw=0,up=.10*abs(s_(f)))
def balance(f): d=geh(f); d.update(aL=(8,82,6),aR=(8,82,6)); return d
BUECK=dict(lean=58,L=(40,56,10),R=(30,56,10),aL=(40,10,10),aR=(62,8,6),tw=0)
CL={'kriech':(zyklus(kriech,20),1),'hampel':(zyklus(hampel,20),1),'balance':(zyklus(balance,20),1),'bueck':(folge([(0,ST),(.45,BUECK),(.6,BUECK),(1,ST)],26),0),
 'steh':(zyklus(steh,16),1),'geh':(zyklus(geh,24),1),'lauf':(zyklus(lauf,24),1),'halt':(zyklus(halt,24),1),'prell':(zyklus(prellt,24),1),'bereit':(zyklus(bereit,16),1),'tw':(zyklus(torw,16),1),'seit':(zyklus(seit,16),1),
 'knie':(zyklus(knieheb,24),1),'huepf':(zyklus(huepf,20),1),'trainer':(zyklus(trainer,16),1),
 'schuss':(folge([(0,ST),(.36,AUS),(.52,TRF),(.68,NACH),(1,ST)],22),0),'pass':(folge([(0,ST),(.36,IAUS),(.52,TRF),(.68,INACH),(1,ST)],18),0),
 'kopf':(folge([(0,ST),(.26,HOCK),(.46,SPR),(.56,KOPF),(.74,LAND),(1,ST)],24),0),'einwurf':(folge([(0,HALT),(.4,WUP),(.58,WAB),(1,ST)],18),0),'roll':(folge([(0,HALT),(.34,UNT),(.56,UNTV),(1,ST)],16),0),
 'fang':(folge([(0,BR),(.45,FANG),(1,HALT)],12),0),'trag':(zyklus(lambda f:misch(HALT,dict(HALT,lean=6),.5+.5*s_(f)),8),1),'jubel':(folge([(0,JU),(.5,JU2),(1,JU)],16,True),1),
 'hecht':(folge([(0,torw(0)),(.25,HECA),(.55,HECH),(.72,HECL),(1,GRUND)],20),0),'tackl':(folge([(0,BR),(.45,TAKL),(1,BR)],14),0),
 'zeig':(folge([(0,trainer(0)),(.3,ZEIG),(.7,ZEIG),(1,trainer(0))],14),0),'pfiff':(folge([(0,trainer(0)),(.3,PF),(.7,PF),(1,trainer(0))],12),0),
 'sitz':(zyklus(lambda f:dict(SITZ,lean=-4+s_(f)),8),1),'hocke':(zyklus(lambda f:dict(HOCKE,lean=24+s_(f)),8),1),'sohle':(folge([(0,ST),(.5,SOHL),(1,ST)],12),0)}
def clips(rig):
    o={}; roh={b:rig.data.bones[b].matrix_local.to_quaternion() for b in KN}; hk=rig.data.bones['pelvis'].head_local; k=rig.scale[0]
    for n,(fr,lp) in CL.items():
        b=b''
        for P in fr:
            pose(rig,P); z=min((rig.pose.bones[x+s].tail if e else rig.pose.bones[x+s].head).z for x in('foot','ball','calf','hand') for s in('_l','_r') for e in(0,1))
            ro=Q((0,1,0),R(P.get('roll',0))) # seitlich kippen (Hechtsprung)
            pk=rig.pose.bones['pelvis'].head
            pts=[ro@(rig.pose.bones[x+s].tail-pk) for x in('foot','ball','hand','lowerarm') for s in('_l','_r')]+[ro@(rig.pose.bones[x+s].head-pk) for x in('foot','upperarm','thigh') for s in('_l','_r')]
            tief=min(p.z for p in pts); hoch=-tief*k+.03+P.get('up',0)
            if P.get('sitz'): hoch=.13
            if P.get('roll',0)>50: hoch=max(hoch,.16+P.get('up',0))
            b+=struct.pack('<3h',0,0,int(hoch*10000))
            for x in KN:
                q=ro@rig.pose.bones[x].matrix.to_quaternion()@roh[x].inverted(); q.normalize()
                if q.w<0: q.negate()
                b+=struct.pack('<4b',*[int(round(c*127)) for c in(q.x,q.y,q.z,q.w)])
        o[n]=[len(fr),lp,base64.b64encode(b).decode()]
    print('## Bewegungen',sum(x[0] for x in o.values()),'Bilder',sum(len(x[2]) for x in o.values())//1024,'KB'); return o
