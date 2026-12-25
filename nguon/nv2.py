from nv1 import *
def matden(q,V): pass
def ngoinguoc():
    rng=np.random.default_rng(8);n=Nguoi('male',weight='min',height=.4,mods={'mouth/mouth-scale-horiz-incr':.6});setsc(n);mo(n,'mouth-corner-puller',.8);mo(n,'eye-*-opened-up',.9);n.joint();ngoi(n,.46,w=.22);nguc(n,20);
    for b,a in(('neck01',26),('neck02',26),('neck03',26),('head',24)): n.rot(b,(0,0,1),a)
    n.rot('head',(1,0,0),-14)
    for k,s in(('L',1),('R',-1)): ik(n,k,(.16*s,n.P('lowerleg01.L')[1]-.10,n.P('lowerleg01.L')[2]+.02),(s,-.1,-.5));n.aim('wrist.'+k,'finger3-1.'+k,(-.05*s,-1,.12));n.palmto(k,(-s*.3,0,-1));n.curl(k,15)
    cl=suit(n,wr=-.06);S=hair(n,520,.13,rng,part=.05,col=[(n.pose(n.R),BQ)],width=.012,wild=.35,grav=.05,step=.011)
    finish(n,'ngoinguoc',cl,[S],eyes(n),sk={**DEAD,'tone':(.33,.30,.27),'sock':1.,'sockr':.030,'crack':.25,'wr':.3,'lipc':(.10,.03,.03)},info=dict(kieumat='den',mautoc=0x0d0b0a))
def vothanh():
    rng=np.random.default_rng(9);n=Nguoi('female',weight='min',height=.4);setsc(n);mo(n,'mouth-open',1.15);mo(n,'eye-*-closure',.0);n.joint();ham(n,.030,-.004,.06);n.joint()
    c,lo,hi=mouthc(n);dung_thang(n,w=.05,arm=.26)
    n.scale('neck01','neck02',2.6,.93).scale('neck02','neck03',2.6,.95).scale('neck03','head',1.8,1);n.rot('neck01',(1,0,0),-6);n.rot('neck03',(1,0,0),-10);n.rot('head',(1,0,0),-22)
    cl=[dress(n,length=.60,flare=.07,sleeve=-.7,sim=36,neck=.055)]
    w=(hi[0]-lo[0])/2;cl.append(teeth(n,(0,0,c[2]-.010),w*.80,w*1.0,[(1,hi[1]-.004,14,.010),(0,lo[1]+.012,13,.009)],seed=2,sharp=.35))
    S=hair(n,520,.26,rng,part=0,col=[(n.pose(n.R),BQ)],width=.013,wild=.4,grav=.10)
    nk=n.P('neck01')[1]
    finish(n,'vothanh',cl,[S],eyes(n),sk={**DEAD,'tone':(.33,.26,.23),'sock':1.,'sockr':.030,'vein':1.,'wr':.5,'blood':lambda q:.75*ss(.5,.66,fbm(q['P']*np.array([1,.25,1],np.float32),24,4,3))},ct=dict(pal={1:(.24,.19,.155)},dirt=.5,stain=bancu(nk-.9,nk-.1,1.,lambda P:.85*ss(.50,.66,fbm(P*np.array([1,.3,1],np.float32),12,4,8)))),info=dict(kieumat='den',mautoc=0x120c0a))
def truongga():
    rng=np.random.default_rng(10);n=Nguoi('male',weight='min',height=.6,old=.45,mods={'mouth/mouth-scale-horiz-incr':1.5,'mouth/mouth-lowerlip-volume-decr':1.3,'mouth/mouth-upperlip-volume-decr':1.3,'chin/chin-prominent-incr':.4,'nose/nose-scale-vert-incr':.5,'*-hand-fingers-length-incr':1.});setsc(n);mo(n,'mouth-corner-puller',1.35);mo(n,'mouth-upward-retraction',.55);mo(n,'mouth-depression-retraction',.55);mo(n,'mouth-part-later',.6);mo(n,'eyebrows-*-down',.6);n.joint()
    c,lo,hi=mouthc(n);dung_thang(n);n.rot('neck02',(1,0,0),7)
    e=outframe(n,'head',c[None])[0]
    ik(n,'R',e+np.array([-.035,-.185,.075]),(-1,-.9,.2));n.aim('wrist.R','finger3-1.R',(.12,1,-.12));n.palmto('R',(.85,0,-.5));n.curl('R',[4,80,84,86])
    tip=n.Tl['finger2-3.R'];tp=(n.M['finger2-3.R']@np.r_[tip,1])[:3];ik(n,'R',n.P('wrist.R')+e+np.array([-.002,.026,.020])-tp,(-1,-.9,.2));n.aim('wrist.R','finger3-1.R',(.12,1,-.12));n.palmto('R',(.85,0,-.5))
    tp=(n.M['finger2-3.R']@np.r_[tip,1])[:3];A=np.eye(4)
    ik(n,'R',n.P('wrist.R')+e+np.array([-.002,.026,.020])-tp,(-1,-.9,.2));n.aim('wrist.R','finger3-1.R',(.12,1,-.12));n.palmto('R',(.85,0,-.5));n.curl('R',38,(1,),(.4,1,1))
    for _ in range(2):
        for a_,b_ in(('finger2-1.R','finger2-2.R'),('finger2-2.R','finger2-3.R')): n.aim(a_,b_,(.05,1,-.10))
        p0=n.P('finger2-3.R');t1=(n.M['finger2-3.R']@np.r_[tip,1])[:3];ax=np.cross(nz(t1-p0),nz(np.array([.05,1,-.10])));n.rot('finger2-3.R',ax,math.degrees(math.asin(min(1,np.linalg.norm(ax)))))
        t1=(n.M['finger2-3.R']@np.r_[tip,1])[:3];ik(n,'R',n.P('wrist.R')+e+np.array([.0,.022,.030])-t1,(-1,-.9,.2));n.aim('wrist.R','finger3-1.R',(.12,1,-.12));n.palmto('R',(.85,0,-.5))
    cl=suit(n);cl+=cap(n);w=(hi[0]-lo[0])/2;print('mieng',c,lo,hi)
    cl.append(teeth(n,(0,0,c[2]-.004),w*.93,w*.95,[(1,c[1]+.013,16,.0125),(0,c[1]-.014,15,.0115)],jaw=False,seed=3,sharp=.12,size=1.0,bend=.013))
    S=hair(n,300,.07,rng,col=[(n.pose(n.R),BQ)],width=.011,wild=.2,grav=.05,step=.01)
    finish(n,'truongga',cl,[S],eyes(n),sk={**DEAD,'tone':(.36,.32,.285),'sock':.9,'sockr':.030,'wr':.9,'vein':.4,'lipc':(.05,.018,.018),'brow':.8},info=dict(kieumat='chet',mautoc=0x0b0a0a))
def gacham():
    n=Nguoi('male',weight='average',height=.7,mods={'*-hand-fingers-length-incr':.6});setsc(n);dung_thang(n,arm=.18)
    n.rot('neck02',(1,0,0),14);ik(n,'R',(-.36,1.24,.36),(-.8,-1,-.1));n.aim('wrist.R','finger3-1.R',(-.1,-.35,.9));n.palmto('R',(.15,-1,-.3));n.curl('R',72)
    J=n.J;hip=J['upperleg01.L'][1];an=J['foot.L'][1];nk=J['neck01'][1];HQ,_=faces('helper-hair');e=n.eye['l'];col=[(n.pose(n.R),BQ)]
    tr=garment(n,[(TQ,lambda S:.014+.018*ss(hip,an,S[:,1]))],lambda v:(v[:,1]<hip+.09)&(v[:,1]>an+.012),h=.0145);posed(n,tr);tr.pid=10;tr.part='quan'
    a=armcut(n,.98);hx=n.R[np.unique(BQ)];zc=n.J['head'][2]
    def kp(v): return a(v)&(v[:,1]>hip-.62)&~((v[:,2]>zc+.045)&(((v[:,0]/.078)**2+((v[:,1]-(e[1]-.018))/.125)**2)<1))
    H=BQ[(n.R[BQ][:,:,1]>nk+.0).all(1)&(np.abs(n.R[BQ][:,:,0])<.12).all(1)]
    jk=garment(n,[(TQ,.030),(SQ,lambda S:.045+.05*ss(hip+.1,hip-.55,S[:,1])),(H,lambda S:.026+.022*ss(e[1]-.05,e[1]+.12,S[:,1])+.02*ss(zc+.05,zc+.12,S[:,2]))],kp,h=.0135)
    u=np.unique(H);smoothborder(jk,30);posed(n,jk);pin=np.maximum(ss(nk-.1,nk-.03,jk.rest[:,1]),0);cloth(jk,col+[(tr.V,tr.F)],pin,frames=34,shrink=-.05,bend=2.5);jk.part='ao';jk.pid=1;n.jk=jk
    cl=[tr,shoe(n,'L'),shoe(n,'R')]
    cl.append(pn(n,jk,[(-.012,nk-.09),(.022,nk-.09),(.022,hip-.58),(-.012,hip-.58)],off=.008,pid=1,h=.014))
    for i in range(6): cl.append(button(n,jk,(.006,nk-.14-.155*i),.010,9,d=.012))
    for sx in(1,-1): cl.append(pn(n,jk,[(.06*sx,hip-.02),(.20*sx,hip-.02),(.20*sx,hip-.09),(.06*sx,hip-.09)][::sx],off=.010,pid=1,h=.014,t=.004))
    t=thick(jk,.012);t.pid=1;t.part='ao';cl.append(t)
    # den bao
    h=(n.P('finger3-1.R')+n.P('finger3-3.R'))/2+np.array([0,-.018,0]);b=h-np.array([0,.36,0]);add=lambda v,f,p:cl.append(rigid(n,v,f,'wrist.R',p,False))
    add(*lathe([(.0001,0),(.062,0),(.066,.006),(.066,.045),(.050,.055),(.034,.062),(.034,.070)],26,b),9);add(*lathe([(.036,.196),(.050,.200),(.054,.210),(.034,.222),(.030,.245),(.038,.250),(.022,.268),(.0001,.270)],26,b),9)
    for i in range(4):
        q=i*math.pi/2+.78;P=[b+np.array([math.sin(q)*r,y,math.cos(q)*r]) for r,y in((.060,.045),(.064,.09),(.064,.16),(.048,.205))];add(*tube(P,.0035,6),9)
    P=[b+np.array([.062*math.cos(q),.05+.30*max(0,math.sin(q)),0]) for q in np.linspace(0,math.pi,24)];P=[b+np.array([.066,.05,0]),b+np.array([.072,.14,0])]+[b+np.array([.074*math.cos(q),.21+.15*math.sin(q),0]) for q in np.linspace(0,math.pi,18)]+[b+np.array([-.072,.14,0]),b+np.array([-.066,.05,0])];add(*tube(P,.0028,6),9)
    bb=b+np.array([0,.125,0])
    finish(n,'gacham',cl,sk=dict(tone=(.004,.004,.004),blot=.05,noface=True,rough=.95,lipc=(.004,)*3,nail=(.01,)*3),ct=dict(pal={1:(.26,.155,.022),10:(.012,.012,.014)},rg={1:.34},dirt=.75,weave=.0,stain=lambda P,pid,c,r:(mix(c,(.03,.022,.010),ss(.50,.72,fbm(P*np.array([1,.35,1],np.float32),13,5,3))*.85*(pid==1)),r+.25*(fbm(P,16,4,9)-.5)*(pid==1))),info=dict(den=[float(x) for x in bb]))
def khachla():
    n=Nguoi('female',weight='min',height=.2);setsc(n);rng=np.random.default_rng(4);ngoi(n,.46,w=.07)
    hy=n.P('lowerleg01.L')[1]+.06;hz=n.P('lowerleg01.L')[2]
    for k,s in(('L',1),('R',-1)): ik(n,k,(.13*s,hy+.09,hz-.13),(s,-.1,-.6));n.aim('wrist.'+k,'finger3-1.'+k,(-.15*s,-.30,1));n.palmto(k,(0,-1,0));n.curl(k,12)
    q=np.array([[x,y,z] for x in(-.6,.6) for y in(.30,.462) for z in(-.35,.42)]);seat=(q,np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]))
    d=dress(n,length=.80,flare=.05,sleeve=-.80,sim=40,seat=seat,wr=-.05);cl=[d];n.jk=d;nk=n.J['neck01'][1]
    cl+=[shoe(n,'L'),shoe(n,'R')]
    # khan do
    v,f=tube([outframe(n,'neck01',(n.J['neck01']+np.array([math.sin(a)*.066,.018-.02*math.cos(a),.004+math.cos(a)*.066]))[None])[0] for a in np.linspace(0,2*math.pi,30)],.017,8,False);v+=(fbm(v,40,3,3)-.5)[:,None]*.012;cl.append(rigid(n,v,f,'neck01',11,False))
    for x,l in((-.022,.24),(.024,.20)): cl.append(pn(n,d,[(x-.010,nk-.02),(x+.012,nk-.02),(x+.034,nk-l),(x-.030,nk-l-.015)],off=.016,pid=11,h=.009,bulge=lambda P:.007*np.sin(P[:,0]*240)))
    v,f=ball(outframe(n,'spine01',np.array([[0,nk-.03,n.J['neck01'][2]+.075]]))[0],.021,14,10,(1.2,1,.8));cl.append(rigid(n,v,f,'spine01',11,False))
    cl.append(collar(n,1,.028,1.1))
    # mat na: ve lai mat bang ellipsoid nhan + mui, moi
    e=n.eye['l'].copy();V0_=n.R.copy();khongmat(n,.55);del n.fixN
    # hoc mat den tron lom vao
    for k in'lr':
        c=n.eye[k]+np.array([0,.0,.0]);d2=np.hypot(n.R[:,0]-c[0],n.R[:,1]-c[1]);m=ss(.021,.011,d2)*(n.R[:,2]>c[2]-.01);n.R[:,2]-=m*.022
    ee=[n.eye[k].astype(np.float32) for k in'lr']
    def holes(q):
        r=np.zeros(q['ao'].shape,np.float32)
        for c in ee: r=np.maximum(r,ss(.0205,.0165,np.hypot(q['R'][...,0]-c[0],q['R'][...,1]-c[1]))*(q['R'][...,2]>c[2]-.03))
        return r
    # mu qua dua
    top=n.R[np.unique(BQ),1].max();y=e[1]+.058;u=n.R[np.unique(BQ)];bb=u[np.abs(u[:,1]-y)<.01];rx=np.abs(bb[:,0]).max()+.010;zc=(bb[:,2].max()+bb[:,2].min())/2;kz=(np.ptp(bb[:,2])/2+.010)/rx
    pr=[(rx*.97,-.01),(rx*1.36,-.004),(rx*1.44,.006),(rx*1.43,.010),(rx*1.34,.004),(rx*1.03,.006),(rx*1.02,.035),(rx*1.0,.07),(rx*.90,.098),(rx*.66,.118),(rx*.35,.126),(.0001,.128)];v,f=lathe(pr,44,(0,y,zc),1,kz);v+=(fbm(v,14,3,2)-.5)[:,None]*.010
    cl.append(rigid(n,v,f,'head',12));v,f=lathe([(rx*1.035,.008),(rx*1.04,.010),(rx*1.03,.034),(rx*1.015,.035)],44,(0,y,zc),1,kz);cl.append(rigid(n,v,f,'head',9))
    S=hair(n,320,.13,rng,col=[(n.pose(n.R),BQ)],width=.013,wild=.3)
    finish(n,'khachla',cl,[S],None,sk={**DEAD,'tone':(.40,.375,.34),'dark':holes,'crack':.45,'lipc':(.17,.08,.07),'rough':.40,'grime':.5},ct=dict(pal={1:(.23,.215,.19),11:(.13,.010,.010),12:(.012,.011,.011)},dirt=.7,stain=bancu(n.P('foot.L')[1]+.2,n.P('neck01')[1],.9)),info=dict(mautoc=0x0c0a09))
def suon(q): return 0
def thanxac(n,q,c,h,r,k=1.):
    """suong suon + gan co ve bang do cao"""
    R=q['R'];y=R[...,1];nk=n.J['neck01'][1];hip=n.J['upperleg01.L'][1];t=(y-hip)/(nk-hip)
    rib=.5+.5*np.sin(y*170-np.abs(R[...,0])*70*np.where(R[...,2]>0,1,-1)+3*fbm(R,9,3,5));m=ss(.38,.5,t)*ss(.95,.8,t)*(np.abs(R[...,0])<.19)*ss(.0,.04,np.abs(R[...,0]))
    f=fbm(R*np.array([3,.6,3],np.float32),20,4,17,1);h=h+.28*(rib-.5)*m*k+.35*(ss(.5,.9,f)-.5)*k;c=c*(1-.22*m*(1-rib)*k)[...,None];c=c*(1-.25*k*(1-ss(.45,.8,f)))[...,None];return c,h,r
def quan_rach(n,to=.55,pid=10,h=.0135):
    J=n.J;hip=J['upperleg01.L'][1];an=J['foot.L'][1];yy=hip-(hip-an)*to
    tr=garment(n,[(TQ,.010)],lambda v:(v[:,1]<hip+.05)&(v[:,1]>yy+.10*(fbm(v,16,3,4)-.5))&(np.abs(v[:,0])<.38),h=h);posed(n,tr);cloth(tr,[(n.pose(n.R),BQ)],ss(hip-.03,hip+.04,tr.rest[:,1]),frames=18,shrink=-.05);t=thick(tr,.004);t.pid=pid;t.part='quan';return t
def bo(n,z=.30,armw=.42,armf=.50,legs=1):
    """tu the bo sat san"""
    n.app('root',np.eye(4));n.rot('root',(1,0,0),78);nguc(n,-26);n.rot('neck01',(1,0,0),-24);n.rot('neck02',(1,0,0),-20);n.rot('head',(1,0,0),-22)
    n.move(np.array([0,z,0])-n.P('root'))
    for k,s in(('L',1),('R',-1)):
        ik(n,k,(armw*s*(1 if s>0 else .86),.055,n.P('upperarm01.'+k)[2]+(armf if s>0 else armf*.55)),(s*.7,1,-.1));n.aim('wrist.'+k,'finger3-1.'+k,(.18*s,-.10,1));n.palmto(k,(0,-1,0));n.curl(k,[10,14,14,10],j=(-.6,2.2,1.4))
        ik(n,k,((.20 if s>0 else .24)*s,.05,n.P('root')[2]-(.45 if s>0 else .72)),(s*1,.1,.5),True);n.aim('foot.'+k,'toe1-1.'+k,(.2*s,-.1,-1))
    return n
def duoighe():
    n=Nguoi('male',weight='min',muscle='min',height=.3,old=.5,mods={'*-hand-fingers-length-incr':1.8,'*-lowerarm-scale-vert-incr':1.5,'*-upperarm-scale-vert-incr':1.2,'cheek/*-cheek-volume-decr':1.,'cheek/*-cheek-bones-incr':.8,'head/head-fat-decr':1});setsc(n);mo(n,'mouth-open',.9);mo(n,'mouth-retraction',.9);mo(n,'nose-compression',1);n.joint();c,lo,hi=mouthc(n);bo(n)
    for k in'lr':
        cc=n.eye[k];d2=np.linalg.norm(n.R-cc,axis=1);n.R[:,2]-=ss(.034,.012,d2)*.010
    cl=[quan_rach(n)];w=(hi[0]-lo[0])/2;cl.append(teeth(n,(0,0,c[2]-.006),w*.95,w*1.1,[(1,hi[1]-.010,13,.017),(0,lo[1]+.012,12,.015)],seed=5,sharp=.75))
    e=n.J['neck01'][1]
    dk=lambda q:np.clip(ss(.16,.34,np.abs(q['R'][...,0])+.12*(fbm(q['R'],14,4,3)-.5))+ss(e-.10,e-.36,q['R'][...,1]+.14*(fbm(q['R'],12,4,6)-.5)),0,1)*.93*(1-.55*ss(.60,.74,np.abs(q['R'][...,0])))
    finish(n,'duoighe',cl,[],eyes(n,.8),sk={**DEAD,'tone':(.17,.125,.105),'lipc':(.03,.01,.01),'sock':1.,'sockr':.036,'crack':.55,'wr':.7,'dark':dk,'rough':.5,'blood':lambda q:.6*ss(.55,.72,fbm(q['R'],19,4,2))*(q['R'][...,1]>e-.06),'extra':lambda q,c,h,r:thanxac(n,q,c,h,r,1.)},ct=dict(pal={10:(.012,.011,.011)},dirt=.6),info=dict(kieumat='den'))
def botruon():
    rng=np.random.default_rng(12);n=Nguoi('female',weight='min',muscle='min',height=.3,mods={'*-hand-fingers-length-incr':1.5,'*-lowerarm-scale-vert-incr':1.});setsc(n);bo(n,.34,.36,.46);n.rot('head',(1,0,0),20)
    d=dress(n,length=.34,flare=.02,sleeve=-.12,sim=26,neck=.05,rag=.08,wr=-.04);cl=[d];col=[(n.pose(n.R),BQ),(d.V,d.F)]
    S=hair(n,700,.62,rng,part=0,face=1.6,col=col,width=.017,wild=.3,grav=.2,stop=.012)
    finish(n,'botruon',cl,[S],eyes(n),sk={**DEAD,'tone':(.29,.225,.195),'sock':1.,'grime':.9,'vein':.8,'extra':lambda q,c,h,r:thanxac(n,q,c,h,r,.55),'blood':lambda q:.5*ss(.56,.72,fbm(q['R'],15,4,2)),'dark':handdark(n,.7)},ct=dict(pal={1:(.045,.028,.026)},dirt=.7,stain=bancu(0,1.,1.,lambda P:.5*ss(.5,.7,fbm(P,10,4,8)))),info=dict(kieumat='trang',mautoc=0x080606))
def matmeo():
    n=Nguoi('male',weight='min',muscle='average',height=1.,old=.8,mods={'*-hand-fingers-length-incr':1.6,'*-lowerarm-scale-vert-incr':1.6,'*-upperarm-scale-vert-incr':1.6,'mouth/mouth-scale-horiz-incr':1.6,'asym/asym-jaw-1-r':1.,'asym/asym-mouth-1-r':1.,'asym/asym-eye-5-r':1.,'cheek/*-cheek-volume-decr':1.});setsc(n);mo(n,'mouth-corner-puller',1.2);mo(n,'mouth-open',.75);mo(n,'mouth-upward-retraction',.7);n.joint();c,lo,hi=mouthc(n)
    for k in'lr':
        d2=np.linalg.norm(n.R-n.eye[k],axis=1);n.R[:,2]-=ss(.036,.012,d2)*.010
    dung_thang(n,w=.12);nguc(n,62);n.rot('neck01',(1,0,0),-14);n.rot('neck03',(1,0,0),-20);n.rot('head',(1,0,0),-12);n.rot('neck02',(0,0,1),16);n.rot('head',(0,0,1),14)
    for k,s in(('L',1),('R',-1)): n.aim('upperleg01.'+k,'lowerleg01.'+k,(.12*s,-1,.34));n.aim('lowerleg01.'+k,'foot.'+k,(.03*s,-1,-.30));n.aim('foot.'+k,'toe1-1.'+k,(.1*s,-.45,1));n.arm(k,(.26*s,-1,.12),(.05*s,-1,.22),curl=16);n.palmto(k,(-s,0,-.2))
    n.ground();cl=[quan_rach(n,.93)];w=(hi[0]-lo[0])/2;cl.append(teeth(n,(0,0,c[2]-.006),w*.95,w*.95,[(1,hi[1]-.012,16,.017),(0,lo[1]+.012,15,.015)],seed=6,sharp=.6,bend=.006))
    dk=lambda q:.8*ss(.50,.66,fbm(q['R'],5,4,22))
    finish(n,'matmeo',cl,[],eyes(n,.85),sk={**DEAD,'tone':(.20,.125,.10),'blot':.34,'sock':1.,'sockr':.036,'crack':.8,'wr':1.,'grime':.6,'dark':dk,'blood':lambda q:.8*ss(.56,.74,fbm(q['R'],16,5,2)),'extra':lambda q,c,h,r:thanxac(n,q,c,h,r,.9)},ct=dict(pal={10:(.010,.010,.011)},dirt=.4),info=dict(kieumat='den'))
def bongden(k=0):
    n=Nguoi('male',weight='min',height=1.,muscle='average',mods={'*-hand-fingers-length-incr':1.6,'*-lowerarm-scale-vert-incr':1.2});setsc(n);dung_thang(n,arm=.2)
    if k:
        n.rot('neck01',(0,0,1),-14);n.rot('head',(0,0,1),-12);ik(n,'L',(.36,1.62,.30),(1,-1,-.1));n.aim('wrist.L','finger3-1.L',(.05,1,.03));n.palmto('L',(0,0,1));n.curl('L',[-3,-3,-3,-3])
        for i,a in((2,-9),(4,8),(5,18)): n.rot('finger%d-1.L'%i,(0,0,-1),a)
        n.rot('finger1-1.L',(0,0,1),24)
    else: n.scale('upperleg01.L','lowerleg01.L',1.1).scale('upperleg01.R','lowerleg01.R',1.1);n.ground()
    finish(n,'bongkinh' if k else 'bongden',[],[],eyes(n),size=512,sk=dict(tone=(.006,.006,.007),blot=.3,lipc=(.004,)*3,nail=(.004,)*3,rough=.7,extra=lambda q,c,h,r:thanxac(n,q,c,h,r,.7)),info=dict(kieumat='trang',sang=.25 if k else 2.5))
def so0():
    n=Nguoi('male',weight='min',muscle='max',height=1.,old=.6,mods={'*-hand-fingers-length-incr':2.2,'torso/torso-scale-vert-incr':.6,'torso/torso-scale-horiz-incr':.4});setsc(n);khongmat(n,.55);del n.fixN;dung_thang(n,w=.13,arm=.20,fwd=.12,curl=20)
    for s in'LR': n.scale('upperarm01.'+s,'lowerarm01.'+s,1.65,.88).scale('lowerarm01.'+s,'wrist.'+s,1.8,.86);n.scale('upperleg01.'+s,'lowerleg01.'+s,1.5,.85).scale('lowerleg01.'+s,'foot.'+s,1.5,.85)
    n.scale('neck01','neck02',1.9,.8);n.scale('spine03','spine02',1.35,.9);nguc(n,16);n.rot('neck02',(1,0,0),10)
    A=np.eye(4)*1.32;A[3,3]=1;n.app('root',A);n.ground()
    finish(n,'so0',[],[],eyes(n,1.05,.004),sk=dict(tone=(.016,.016,.018),blot=.4,vein=0,lipc=(.012,)*3,nail=(.03,.028,.026),rough=.46,wr=.6,extra=lambda q,c,h,r:thanxac(n,q,c,h,r,1.2)),info=dict(kieumat='trang',sang=4))
def thu10():
    """dau TV, bon chan dai"""
    rng=np.random.default_rng(3);n=Nguoi('male',weight='min',height=1.);setsc(n);n.move(np.array([0,1.25,0])-n.P('root'));nguc(n,38)
    n.rot('neck01',(1,0,0),-20);n.scale('neck01','neck02',1.6)
    for s in'LR': n.scale('upperarm01.'+s,'lowerarm01.'+s,2.6).scale('lowerarm01.'+s,'wrist.'+s,3.2);n.scale('upperleg01.'+s,'lowerleg01.'+s,1.45).scale('lowerleg01.'+s,'foot.'+s,1.75)
    for k,s in(('L',1),('R',-1)): ik(n,k,(.78*s,.05,.85),(s*.8,1.6,.1));n.aim('wrist.'+k,'finger3-1.'+k,(.25*s,-.5,1));ik(n,k,(.55*s,.05,-.55),(s*.9,1.2,-.3),True)
    cl=[];P=n.P
    def limb(bs,R,pid=9,amp=.3):
        pts=[];rr=[];bb=[]
        for i in range(len(bs)-1):
            a,b=P(bs[i]),P(bs[i+1]);k=14
            for t in np.linspace(0,1,k,endpoint=i==len(bs)-2): pts.append(a+(b-a)*t);rr.append(R[i]*(1-t)+R[i+1]*t);bb.append((bs[i],bs[max(i-1,0)] if t<.5 else bs[i+1],1-abs(t-.5)*.0-(.5*(1-t*2)**4 if t<.5 else .5*(t*2-1)**4)))
        v,f=tube(pts,np.array(rr),12);v0=v.copy();q=np.repeat(np.array(pts),12,0);q=np.r_[q,pts[:1],pts[-1:]];d=nz(v-q);v=v+d*((fbm(v*np.array([1.,1,1]),26,4,3,1)-.5)*np.repeat(np.r_[np.array(rr)],12)[:len(pts)*12].tolist().__len__()*0)[...,None] if 0 else v+d*((fbm(v,30,4,3,1)-.45)*.022)[:,None]
        L=Luoi(v,f,pid=pid);w=np.zeros((len(v),len(KEEP)));
        for j,(a,b,k) in enumerate(bb): w[j*12:j*12+12,BI[a]]+=k;w[j*12:j*12+12,BI[b]]+=1-k
        w[-2,BI[bs[0]]]=1;w[-1,BI[bs[-2]]]=1;L.W=w;cl.append(L)
        for _ in range(3):   # gan/day quan
            ph=rng.random()*6;c=np.array(pts);tg=nz(np.gradient(c,axis=0));u=nz(np.cross(tg,[.2,.3,1]));vv=np.cross(tg,u);t=np.arange(len(c));o=(u*np.cos(ph+t*.35)[:,None]+vv*np.sin(ph+t*.35)[:,None])*(np.array(rr)*1.02)[:,None];v,f=tube(c+o,.0075,6);L=Luoi(v,f,pid=pid);ww=np.repeat(w[:-2:12],6,0);L.W=np.r_[ww,ww[:1],ww[-1:]];cl.append(L)
    for s in'LR':
        limb(['spine02','clavicle.'+s,'upperarm01.'+s,'lowerarm01.'+s,'wrist.'+s],[.055,.055,.042,.030,.022]);limb(['root','upperleg01.'+s,'lowerleg01.'+s,'foot.'+s],[.06,.045,.030,.022])
        for i in range(1,5):
            for e,bb,ln in(('wrist.','wrist.',.20),('foot.','foot.',.17)):
                a=P(e+s);d=nz(np.array([(1 if s=='L' else -1)*.2+(i-2.5)*.42,-.10,1 if e=='wrist.' else -1]));p=[a,a+d*ln*.5+[0,.02,0],a+d*ln+[0,-.045,0]];v,f=tube(p,[.012,.009,.003],7);cl.append(rigid(n,v,f,bb+s,9,False))
    limb(['root','spine05','spine04','spine03','spine02','spine01','neck01','neck02','head'],[.085,.085,.075,.085,.10,.085,.035,.028,.028])
    # TV
    h=P('head')+np.array([0,.16,.03]);W,H,Dp=.235,.19,.17
    def box(c,w,h_,d,r=.02):
        o=bpy.data.objects;bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);me=bpy.data.meshes.new('b');bm.to_mesh(me);bm.free();b=bpy.data.objects.new('b',me);bpy.context.collection.objects.link(b);b.scale=(w,d,h_);act(b);bpy.ops.object.transform_apply(scale=True);m=b.modifiers.new('v','BEVEL');m.width=r;m.segments=3;v,f=fromb(b,True);bpy.data.objects.remove(b,do_unlink=True);return v+np.array(c),f
    R=np.array([[math.cos(.16),-math.sin(.16),0],[math.sin(.16),math.cos(.16),0],[0,0,1]])
    def tv(v): return (v-h)@R.T+h
    v,f=box(h,W*2,H*2,Dp*2,.022);cl.append(rigid(n,tv(v),f,'head',1,False));v,f=box(h-[0,0,Dp+.05],W*1.4,H*1.4,.12,.03);cl.append(rigid(n,tv(v),f,'head',1,False))
    for x in(.17,): 
        for i in range(2): v,f=lathe([(.0001,.012),(.016,.012),(.019,0)],16);v=np.c_[v[:,0],v[:,2],v[:,1]];cl.append(rigid(n,tv(v+h+[.198,.09-.06*i,Dp]),f[:,::-1],'head',9,False))
    # man hinh loi
    g=np.linspace(-1,1,13);X,Y=np.meshgrid(g,g);sq=1-.04*(X**2+Y**2);v=np.c_[(X*sq*.165-.045).ravel(),(Y*sq*.145).ravel(),(Dp+.004+.016*(1-(X**2+Y**2)/2)).ravel()]+h;f=np.array([[i*13+j,i*13+j+1,(i+1)*13+j+1,(i+1)*13+j] for i in range(12) for j in range(12)]);sc=Luoi(tv(v),f,np.stack([np.c_[X.ravel(),Y.ravel()][f[:,k]]*.5+.5 for k in range(4)],1),mat='mat');w=np.zeros((len(v),len(KEEP)));w[:,BI['head']]=1;sc.W=w
    for i in range(7):
        a=h+[rng.uniform(-.18,.18),-H,rng.uniform(-.1,.1)];b=P('spine02')+rng.normal(0,.05,3);m=(a+b)/2+rng.normal(0,.10,3)+[0,-.06,.05];t=np.linspace(0,1,16)[:,None];pp=a*(1-t)**2+2*m*t*(1-t)+b*t**2;v,f=tube(pp,.006,6);L=Luoi(v,f,pid=9);w=np.zeros((len(v),len(KEEP)));tt=np.r_[np.repeat(t[:,0],6),0,1];w[:,BI['head']]=1-tt;w[:,BI['spine02']]=tt;L.W=w;cl.append(L)
    finish(n,'thu10',cl,showbody=False,eye=[sc],ct=dict(pal={1:(.022,.020,.019),9:(.007,.006,.006)},rg={1:.5,9:.38},dirt=.5,weave=0),info=dict(tv=1))
if __name__=='__main__':
    for x in sys.argv[1:]:
        f,_,a=x.partition(':')
        try: globals()[f](*([int(a)] if a else []))
        except Exception:
            import traceback;print('LOI',x);traceback.print_exc(limit=-3)
