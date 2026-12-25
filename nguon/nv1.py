from dung import *
DEAD=dict(tone=(.27,.245,.225),blot=.16,vein=.55,lipc=(.12,.07,.07),nail=(.10,.08,.07))
def nb(l,h): return lambda R:ss(l,h,R)
def handdark(n,k=1.,a='wrist'):
    j=[n.J[a+'.'+s].astype(np.float32) for s in'LR'];d=[n.Tl['finger3-3.'+s].astype(np.float32) for s in'LR']
    def f(q):
        r=np.zeros(q['ao'].shape,np.float32)
        for p,e in zip(j,d): ax=(e-p)/np.linalg.norm(e-p);t=((q['R']-p)@ax)/np.linalg.norm(e-p);r=np.maximum(r,ss(-.25,.9,t)*(np.linalg.norm(q['R']-p-ax*((q['R']-p)@ax)[...,None],axis=-1)<.16))
        return r*k*(.75+.5*(fbm(q['R'],20,3,3)))
    return f
def soatve():
    n=Nguoi('male',weight='min',height=.7,mods={'*-hand-fingers-length-incr':1.4,'*-lowerarm-scale-vert-incr':1.});setsc(n);khongmat(n);dung_thang(n,curl=12)
    cl=suit(n);cl+=cap(n)
    J=n.J;nk=J['neck01'][1];jk=n.jk
    cl.append(pn(n,jk,[(.085,nk-.185),(.14,nk-.182),(.14,nk-.198),(.085,nk-.201)],off=.012,pid=4,h=.006))
    c=lambda x,y,o=.012:(lambda b:b.V.mean(0))(button(n,jk,(x,y),.001,4))+np.array([0,0,o])
    P=np.array([c(.05,nk-.13),c(.04,nk-.22),c(.022,nk-.30),c(.012,nk-.37)]);from scipy.interpolate import CubicSpline
    P=CubicSpline(range(4),P)(np.linspace(0,3,40))
    for i in range(0,40):
        v,f=lathe([(.0001,.0034),(.003,.002),(.0034,0),(.003,-.002),(.0001,-.0034)],7,P[i]);L=rigid(n,v,f,'spine02',4,False);cl.append(L)
    v,f=lathe([(.0001,.012),(.006,.012),(.007,.008),(.0135,.006),(.0145,-.004),(.0145,-.016),(.012,-.022),(.0001,-.022)],16,P[-1]+np.array([0,-.018,.004]));cl.append(rigid(n,v,f,'spine02',4,False))
    v,f=tube([P[-1]+[0,-.026,.0],P[-1]+[0,-.052,.004]],[.007,.008],10);cl.append(rigid(n,v,f,'spine02',4,False))
    finish(n,'soatve',cl,sk=dict(tone=(.34,.32,.30),blot=.09,vein=.35,noface=True,rough=.42,dark=handdark(n,.9),wr=.2))
def khongmat_():
    n=Nguoi('male',weight='average',height=.5);setsc(n);khongmat(n);dung_thang(n,arm=.2);cl=suit(n)
    v=n.R;u=v[:,1]>1.0
    finish(n,'khongmat',cl,sk=dict(tone=(.36,.27,.215),blot=.12,noface=True,rough=.5,vein=.2),bodykeep=None)
def toc_dai(n,rng,L=.75,cnt=620,cl=[],face=1.2,part=0.,wild=.22,front=.0,**k):
    col=[(n.pose(n.R),BQ)]+[(c.V,c.F) for c in cl];S=hair(n,cnt,L,rng,part=part,face=face,front=front,col=col,wild=wild,**{'grav':.36,'step':.024,**k});return hairw(n,S)
def vayban(P,pid,c,lv=1.,col=(.34,.32,.285)):
    y=P[...,1];lo=y.min();return c
def bancu(hem,top,k=1.,blood=0.):
    def f(P,pid,c,r):
        t=ss(top,hem,P[...,1]);a=fbm(P*np.array([1,.45,1],np.float32),9,5,5);g=ss(.55-.35*t,.80-.25*t,a)*k;s=pid==1;c=mix(c,(.07,.050,.034),g*.85*s);d=fbm(P,26,3,15);c=mix(c,(.03,.022,.016),ss(.62,.72,d)*g*s*.8)
        if blood:
            b=blood(P) if callable(blood) else 0;c=mix(c,(.09,.006,.005),b*s);r=r*(1-.35*b*s)
        return c,r
    return f
WHITE={1:(.33,.315,.28)}
def khachcuoi(sit=0):
    rng=np.random.default_rng(3);n=Nguoi('female',weight='min',height=.35);setsc(n)
    if sit:
        ngoi(n,.46,w=.06);nguc(n,10);n.rot('neck01',(1,0,0),14);n.rot('head',(1,0,0),14)
        hy=n.P('lowerleg01.L')[1]+.07;hz=n.P('upperleg01.L')[2]+.24
        for k,s in(('L',1),('R',-1)):
            ik(n,k,(.060*s,hy+.085,hz-.04),(s*1,-.4,-.3));n.aim('wrist.'+k,'finger3-1.'+k,(-.62*s,-.32,.7));n.palmto(k,(0,-1,-.1));n.curl(k,18)
        q=np.array([[x,y,z] for x in(-.6,.6) for y in(.30,.462) for z in(-.35,.42)]);seat=(q,np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]))
        d=dress(n,length=.80,flare=.06,sleeve=.93,sim=45,seat=seat,wr=-.05)
    else:
        dung_thang(n,w=.03,arm=.26,fwd=.02);n.rot('neck01',(1,0,0),6);n.rot('head',(1,0,0),12);d=dress(n,length=.72,flare=.075,sleeve=.93,sim=40,rag=.05)
    cl=[d];S=toc_dai(n,rng,.95 if not sit else .82,760,cl,face=1.6,width=.017)
    finish(n,'khachcuoi'+('_ngoi' if sit else ''),cl,[S],eyes(n),sk={**DEAD,'sock':.9,'grime':.3},ct=dict(pal=WHITE,dirt=.3,stain=bancu(n.P('foot.L')[1]+.25,n.P('neck01')[1]-.2)),info=dict(kieumat='trang',mautoc=0x0c0a0a))
def quansat():
    rng=np.random.default_rng(5);n=Nguoi('female',weight='min',height=.6,mods={'*-hand-fingers-length-incr':1.2,'head/head-oval':.6});setsc(n);mo(n,'eyebrows-*-inner-up',.6);mo(n,'mouth-depression',.5);dung_thang(n,w=.03,arm=.2)
    n.rot('spine02',(0,0,1),7);n.rot('neck02',(0,0,1),10)
    ik(n,'R',(-.30,1.28,.20),(-1,-.6,-.2));n.aim('wrist.R','finger3-1.R',(.55,.35,.55));n.palmto('R',(.5,-.1,-.8));n.curl('R',28)
    d=dress(n,length=.80,flare=.05,sleeve=.93,sim=30);cl=[d];S=toc_dai(n,rng,.8,620,cl,face=0,part=.0,width=.016,wild=.3)
    finish(n,'quansat',cl,[S],eyes(n),sk={**DEAD,'tone':(.36,.335,.31),'sock':1.,'sockr':.036,'crack':1.,'lipc':(.05,.02,.02),'blood':None},ct=dict(pal={1:(.008,.008,.009)}),info=dict(kieumat='chet',mautoc=0x0a0808))
def treem():
    rng=np.random.default_rng(6);n=Nguoi('female',age='child',weight='min',mods={'eyes/*-eye-scale-incr':1.6});n.sc=.72;mo(n,'eyebrows-*-inner-up',.5);n.joint();dung_thang(n,w=.05,arm=.34,fwd=.05);n.rot('neck02',(1,0,0),6)
    print('cao tre',n.J['head']);hip=n.J['upperleg01.L'][1]
    d=dress(n,length=.27,flare=.07,sleeve=-.72,sim=36,loose=.004);cl=[d];S=toc_dai(n,rng,.24,520,cl,face=.15,width=.014,wild=.75,front=-.0,step=.012)
    nk=n.P('neck01')[1]
    bl=lambda P:np.clip(ss(.17,.03,np.abs(P[...,0])+.35*np.maximum(0,nk-.02-P[...,1])+.12*(fbm(P*np.array([1,.3,1],np.float32),26,4,4)-.5))*ss(nk-.42,nk-.20,P[...,1])*(P[...,2]>0)*1.4,0,1)
    bv=n.pose(n.R)
    finish(n,'treem',cl,[S],eyes(n,1.02),sk={**DEAD,'tone':(.34,.315,.29),'sock':1.,'sockr':.030,'grime':.6,'blood':lambda q:.8*ss(.46,.6,fbm(q['P']*np.array([1,.3,1],np.float32),40,3,3))*(q['P'][...,1]<nk+.045)*(q['P'][...,1]>nk-.1)*(np.abs(q['P'][...,0])<.09)},ct=dict(pal={1:(.31,.285,.245)},dirt=.4,stain=bancu(n.P('foot.L')[1]+.2,nk-.1,.8,bl)),info=dict(kieumat='den',mautoc=0x15100d,tay=[float(x) for x in n.P('finger3-2.L')]))
    # gau bong
    gau(n)
def gau(n):
    from types import SimpleNamespace
    parts=[((0,.10,0),.055,(1,1.15,.85)),((0,.205,.008),.050,(1,.92,.92)),((.040,.245,0),.019,(1,1,.55)),((-.040,.245,0),.019,(1,1,.55)),((0,.193,.048),.021,(1,.8,.8)),((.062,.115,.015),.021,(1.5,.9,.9)),((-.062,.115,.015),.021,(1.5,.9,.9)),((.036,.040,.040),.026,(.9,.9,1.6)),((-.036,.040,.040),.026,(.9,.9,1.6))]
    def fn(X):
        r=None
        for c,s,k in parts:
            d=(np.linalg.norm((X-np.array(c))/np.array(k),axis=1)-s)*min(k);
            if r is None:r=d
            else: kk=.012;h=np.clip(.5+.5*(d-r)/kk,0,1);r=d*(1-h)+r*h-kk*h*(1-h)
        return r+.0045*(fbm(X,160,3,3)-.5)*2
    v,f=sdfmesh(fn,[-.13,-.02,-.08],[.13,.29,.12],.0052);f=np.c_[f,f[:,2]];cl=[];o=np.array(n.P('finger3-3.L'))-np.array([-.02,.20,-.02])
    if normals(v,f)[v[:,1].argmax()][1]<0:f=f[:,::-1]
    cl.append(rigid(n,v+o,f,'wrist.L',1,False))
    for x in(.019,-.019): a,b=ball(np.array([x,.217,.050])+o,.0065,10,8);cl.append(rigid(n,a,b,'wrist.L',9,False))
    a,b=ball(np.array([0,.202,.066])+o,.0075,10,8,(1.2,.8,.8));cl.append(rigid(n,a,b,'wrist.L',9,False))
    finish(n,'gau',cl,showbody=False,csize=512,ct=dict(pal={1:(.13,.070,.034)},dirt=.6))
if __name__=='__main__':
    for x in sys.argv[1:]:
        f,_,a=x.partition(':');globals()[f](*([int(a)] if a else []))
