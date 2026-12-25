from nv2 import *
SONG=dict(blot=.07,vein=0,sock=.28,sockr=.026,sockc=(.10,.055,.045),lipc=(.20,.085,.075),brow=1,rough=.5)
def cuoi(n):
    mo(n,'mouth-corner-puller',1.5);mo(n,'mouth-upward-retraction',.5);mo(n,'mouth-depression-retraction',.5);mo(n,'mouth-part-later',.5);mo(n,'eye-*-opened-up',1.);n.joint()
def ven(n):
    h=n.P('head');e=n.P('head')+np.array([0,.05,0])
    def f(p,t):
        if p[2]>h[2]+.025 and p[1]<h[1]+.13 and p[1]>h[1]-.14 and abs(p[0]-h[0])<.085: return np.array([(3. if p[0]>h[0] else -3.),0,-1.2])
        return np.zeros(3)
    return f
def rangc(n):
    c,lo,hi=mouthc(n);w=(hi[0]-lo[0])/2;return teeth(n,(0,0,c[2]-.005),w*.90,w*.95,[(1,c[1]+.012,16,.011),(0,c[1]-.012,15,.010)],jaw=False,seed=3,sharp=.02,bend=.011)
def tocngan(n,rng,mau=0x120e0c,L=.075,cnt=520,front=.0):
    n.mau=mau;return hair(n,cnt,lambda p,r:np.where(p[:,1]>n.eye['l'][1]+.045,L,.022)*(.8+.4*r.random(len(p))),rng,part=.03,face=.25,front=front,col=[(n.pose(n.R),BQ)],width=.012,wild=.16,grav=.06,step=.009,offs=.004,short=True)
def hk1(c=0):
    rng=np.random.default_rng(21);n=Nguoi('male',weight='average',old=.25);setsc(n)
    if c:cuoi(n)
    ngoi(n,.46,w=.17);nguc(n,4)
    for k,s in(('L',1),('R',-1)): ik(n,k,(.13*s,n.P('lowerleg01.L')[1]+.10,n.P('lowerleg01.L')[2]-.14),(s,-.2,-.5));n.aim('wrist.'+k,'finger3-1.'+k,(-.25*s,-.25,1));n.palmto(k,(0,-1,0));n.curl(k,10)
    cl=suit(n,wr=-.045)
    if c: cl.append(rangc(n))
    finish(n,'hk1_cuoi' if c else 'hk1',cl,[tocngan(n,rng)],eyes(n),sk={**SONG,'tone':(.37,.245,.175),'wr':.15},ct=dict(pal={1:(.022,.026,.036),3:(.09,.012,.014),2:(.42,.43,.45)},dirt=.05),info=dict(mautoc=0x14100e))
def hk2():
    rng=np.random.default_rng(22);n=Nguoi('female',weight='average',mods={'head/head-oval':.5});setsc(n);ngoi(n,.46,w=.05);nguc(n,3);n.rot('neck02',(1,0,0),8)
    hy=n.P('lowerleg01.L')[1]+.06;hz=n.P('lowerleg01.L')[2]
    for k,s in(('L',1),('R',-1)): ik(n,k,(.055*s,hy+.10,hz-.20),(s,-.4,-.4));n.aim('wrist.'+k,'finger3-1.'+k,(-.6*s,-.3,.7));n.palmto(k,(0,-1,0));n.curl(k,16)
    q=np.array([[x,y,z] for x in(-.6,.6) for y in(.30,.462) for z in(-.35,.42)]);seat=(q,np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]))
    d=dress(n,length=.62,flare=.05,sleeve=.93,sim=40,seat=seat,wr=-.045);cl=[d,shoe(n,'L'),shoe(n,'R'),collar(n,2,.026,1.1)];w=n.P('spine05')[1]
    S=hair(n,560,.34,rng,part=.02,face=.0,col=[(n.pose(n.R),BQ),(d.V,d.F)],width=.013,wild=.14,grav=.34,step=.02,flow=ven(n))
    finish(n,'hk2',cl,[hairw(n,S,.2)],eyes(n),sk={**SONG,'tone':(.44,.30,.225),'lipc':(.30,.075,.07)},ct=dict(pal={1:(.12,.030,.034),2:(.42,.40,.37)},dirt=.05,pat=lambda P,pid,c:mix(c,(.028,.028,.034),((P[...,1]<w-.05)&(pid==1)).astype(np.float32))),info=dict(mautoc=0x1c1310))
def hk3():
    rng=np.random.default_rng(23);n=Nguoi('male',weight='average',old=1.);setsc(n);ngoi(n,.46,w=.2);nguc(n,18);n.rot('neck02',(1,0,0),8)
    hy=n.P('lowerleg01.L')[1];hz=n.P('lowerleg01.L')[2]
    for k,s in(('L',1),('R',-1)): ik(n,k,(.05*s,hy+.06,hz-.06),(s,-.3,-.4));n.aim('wrist.'+k,'finger3-1.'+k,(-.5*s,-.5,.7));n.palmto(k,(-.2*s,-1,0));n.curl(k,28)
    cl=suit(n,tie=False,loose=.008,wr=-.07)
    finish(n,'hk3',cl,[tocngan(n,rng,L=.06,front=.18)],eyes(n),sk={**SONG,'tone':(.32,.205,.145),'wr':.9,'browc':(.25,.24,.23)},ct=dict(pal={1:(.055,.042,.028),2:(.16,.14,.11)},dirt=.25),info=dict(mautoc=0x8f8a86))
def hk4():
    rng=np.random.default_rng(24);n=Nguoi('male',weight='min',height=.2);setsc(n);dung_thang(n,w=.09,arm=.18);n.rot('neck02',(1,0,0),9)
    ik(n,'R',(-.23,1.86,.20),(-1,-.3,.4));n.aim('wrist.R','finger3-1.R',(.1,.9,.2));n.palmto('R',(.2,.1,1));n.curl('R',62)
    cl=suit(n,tie=False,loose=.006,wr=-.06)
    finish(n,'hk4',cl,[tocngan(n,rng,L=.10)],eyes(n),sk={**SONG,'tone':(.34,.22,.155)},ct=dict(pal={1:(.030,.036,.030),2:(.05,.052,.058)},dirt=.15),info=dict(mautoc=0x100d0c))
def hk5(c=0):
    rng=np.random.default_rng(25);n=Nguoi('female',weight='min',height=.1);setsc(n)
    if c:cuoi(n)
    dung_thang(n,w=.05,arm=.24)
    if not c:n.rot('neck02',(1,0,0),14);n.rot('head',(1,0,0),8)
    ik(n,'R',(-.05,n.P('spine02')[1]+.02,.30),(-1,-.8,-.2));n.aim('wrist.R','finger3-1.R',(.5,.45,.6));n.palmto('R',(.3,.6,-.6));n.curl('R',34)
    d=dress(n,length=.55,flare=.07,sleeve=.93,sim=34,wr=-.045);cl=[d,shoe(n,'L'),shoe(n,'R')]
    h=(n.P('finger3-2.R')+n.P('finger2-2.R'))/2;nn=n.palm('R');u=nz(np.cross([1,0,0],nn));r=np.cross(u,nn);q=[];o=h+nn*.022+u*.02
    for z in(-.004,.004):
        for a,b in((-.036,-.075),(.036,-.075),(.036,.075),(-.036,.075)): q.append(o+r*a+u*b+nn*z)
    cl.append(rigid(n,np.array(q),np.array([[0,1,2,3],[7,6,5,4],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]]),'wrist.R',9,False))
    if c: cl.append(rangc(n))
    S=hair(n,600,.46,rng,part=-.02,face=.05,col=[(n.pose(n.R),BQ),(d.V,d.F)],width=.013,wild=.14,grav=.34,step=.02,flow=ven(n))
    finish(n,'hk5_cuoi' if c else 'hk5',cl,[hairw(n,S,.25)],eyes(n),sk={**SONG,'tone':(.42,.285,.215),'lipc':(.27,.08,.075)},ct=dict(pal={1:(.045,.060,.095)},dirt=.06),info=dict(mautoc=0x18100d))
def hk6():
    rng=np.random.default_rng(26);n=Nguoi('male',weight='average',muscle='max');setsc(n);ngoi(n,.46,w=.24);nguc(n,12);n.rot('neck01',(1,0,0),16);n.rot('neck03',(1,0,0),18);n.rot('head',(0,0,1),10)
    hy=n.P('lowerleg01.L')[1];hz=n.P('lowerleg01.L')[2]
    for k,s in(('L',1),('R',-1)): ik(n,k,(.07*s,hy+.10,hz-.22),(s,-.3,-.4));n.aim('wrist.'+k,'finger3-1.'+k,(-.6*s,-.3,.6));n.palmto(k,(-.2*s,-1,0));n.curl(k,20)
    mo(n,'eye-*-closure',1.);cl=suit(n,tie=False,loose=.008,wr=-.06)
    finish(n,'hk6',cl,[tocngan(n,rng,L=.05)],eyes(n),sk={**SONG,'tone':(.29,.18,.125)},ct=dict(pal={1:(.085,.075,.055),2:(.03,.03,.032)},dirt=.4),info=dict(mautoc=0x0e0b0a))
def nc1():
    rng=np.random.default_rng(31);n=Nguoi('male',weight='average',height=.1);setsc(n);dung_thang(n,arm=.17,fwd=.10);cl=suit(n,tie=False,loose=.007,wr=-.06)
    finish(n,'nc1',cl,[tocngan(n,rng,L=.085)],eyes(n),sk={**SONG,'tone':(.36,.235,.17)},ct=dict(pal={1:(.16,.16,.16),2:(.30,.30,.30)},dirt=.12),info=dict(mautoc=0x120e0c))
def nc2():
    rng=np.random.default_rng(32);n=Nguoi('female',weight='average',height=.1);setsc(n);dung_thang(n,w=.05,arm=.19,fwd=.10);cl=suit(n,tie=False,loose=.004,wr=-.05)
    S=hair(n,520,.27,rng,part=.02,face=.0,col=[(n.pose(n.R),BQ)]+[(c.V,c.F) for c in cl if getattr(c,'part','')=='ao'],width=.013,wild=.14,grav=.34,step=.018,flow=ven(n))
    finish(n,'nc2',cl,[hairw(n,S,.2)],eyes(n),sk={**SONG,'tone':(.42,.285,.21),'lipc':(.25,.08,.075)},ct=dict(pal={1:(.16,.16,.16),2:(.30,.30,.30)},dirt=.1),info=dict(mautoc=0x1a120e))
if __name__=='__main__':
    for x in sys.argv[1:]:
        f,_,a=x.partition(':')
        try: globals()[f](*([int(a)] if a else []))
        except Exception:
            import traceback;print('LOI',x);traceback.print_exc(limit=-3)
