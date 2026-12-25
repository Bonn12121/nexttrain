import numpy as np,cv2
N=1024
def ns(b,seed,n=N,ax=1,ay=1):
    """nhieu tuan hoan pho 1/f^b"""
    r=np.random.default_rng(seed);f=np.fft.fft2(r.normal(size=(n,n)));y=np.fft.fftfreq(n)[:,None]*n*ay;x=np.fft.fftfreq(n)[None]*n*ax;k=np.sqrt(x*x+y*y);k[0,0]=1;g=np.real(np.fft.ifft2(f*k**-b*(k>1.)));g=(g-g.mean())/g.std();return np.clip(.5+g*.2,0,1)
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def sv(n,c,h,r,q=86):
    c=np.clip(c,0,1);c=np.where(c<.0031308,c*12.92,1.055*np.maximum(c,1e-6)**(1/2.4)-.055)
    cv2.imwrite(f'game/canh/{n}_c.jpg',(np.dstack([c[...,2],c[...,1],c[...,0]])*255).astype(np.uint8),[1,q]);cv2.imwrite(f'game/canh/{n}_h.jpg',(np.clip(np.dstack([np.zeros_like(h),r,h]),0,1)*255).astype(np.uint8),[1,q-4])
def col(b,k): return np.array(b)[None,None]*k[...,None]
a,b,c,d=ns(1.1,1),ns(1.6,2),ns(.5,3),ns(2.0,4)
def tile(nx,ny,g=.012,seed=0,off=False):
    y,x=np.mgrid[0:N,0:N]/N;v=y*ny;j=np.floor(v);u=x*nx+(.5*(j%2) if off else 0);i=np.floor(u)%nx;fu,fv=u%1,v%1;e=np.minimum(np.minimum(fu,1-fu)/nx,np.minimum(fv,1-fv)/ny);r=np.random.default_rng(seed).random((ny,nx));return e,r[j.astype(int),i.astype(int)],ss(g*.35,g*.75,e)
# gach men cu 1m = 5x5... (tex = 1.2m)
e,r,m=tile(8,8,.008,1);cr=ss(.47,.5,1-np.abs(ns(1.5,9)-.5)*2)*(r>.86);k=.80+.10*r+.12*(b-.5)
C=col((.44,.43,.37),k);st=ss(.55,.8,a*.5+b*.5+.0);C=C*(1-.35*st[...,None])+col((.16,.11,.06),np.ones_like(k))*.35*st[...,None]
C=C*m[...,None]+col((.075,.066,.055),.7+.6*c)*(1-m[...,None]);sh=((r>.955))*1.;C=C*(1-sh[...,None]*m[...,None]*.75)+col((.17,.155,.135),.6+.8*c)*(sh*m*.75)[...,None]
sv('gachA',C,.35+.5*m*(1-.6*sh)*(1-.0*cr)+.05*(c-.5)+.10*(r-.5)*m,.62-.44*m*(1-sh)+.25*st)
e,r,m=tile(10,10,.007,3);k=.75+.35*r;C=col((.055,.125,.105),k);C=C*m[...,None]+col((.05,.045,.04),.7+.6*c)*(1-m[...,None]);sh=r>.96;C=np.where((sh*m>.5)[...,None],col((.14,.125,.11),.7+.6*c),C);sv('gachB',C,.35+.5*m*(1-.6*sh)+.12*(r-.5)*m,.6-.4*m*(1-sh)+.2*(a-.5))
# be tong
k=.72+.5*(b-.5)+.35*(c-.5)+.25*(d-.5);cra=1-ss(.0,.010,np.abs(ns(1.7,14)-.5))*1;cra=cra*ss(.5,.65,ns(2,15));C=col((.24,.225,.205),k*(1-.6*cra));rs=ss(.62,.8,ns(1.5,16));C=C*(1-.4*rs[...,None])+col((.13,.075,.04),k)*.4*rs[...,None];sv('betong',C,.5+.35*(b-.5)+.25*(c-.5)-.4*cra,.82+.2*(a-.5))
# san da mai, o 60cm (tex=1.8m -> 3x3)
e,r,m=tile(3,3,.0035,5);sp=np.random.default_rng(3).random((N,N)).astype(np.float32);sp=cv2.GaussianBlur(sp,(0,0),1.3);sp=(sp-sp.min())/np.ptp(sp);k=.62+.12*r+.35*ss(.55,.7,sp)-.3*ss(.40,.28,sp)+.25*(b-.5);C=col((.235,.22,.195),k);C=C*m[...,None]+col((.045,.04,.035),np.ones_like(k))*(1-m[...,None]);w=ss(.5,.75,a);C=C*(1-.35*w[...,None]);sv('san',C,.45+.3*m+.12*(sp-.5)+.1*(b-.5),.42+.30*w+.2*(b-.5)+.3*(1-m))
# thep xuoc
br=ns(.7,21,ax=.02,ay=1);br2=ns(1.2,22);k=.85+.35*(br-.5)-.25*ss(.55,.8,br2);C=col((.46,.455,.44),k);ru=ss(.70,.85,ns(1.4,24)*.7+.3*c);C=C*(1-ru[...,None]*.7)+col((.16,.075,.035),.6+.8*c)*ru[...,None]*.7;sv('thep',C,.5+.25*(br-.5)+.1*(br2-.5),.36+.35*(br-.5)+.35*ss(.5,.8,br2)+.4*ru)
# tam nhua/son trong toa
k=.93+.10*(b-.5)+.06*(c-.5);sc=ss(.80,.86,ns(.9,31,ax=.05));C=col((.50,.475,.405),k*(1-.18*sc));y=ss(.55,.85,ns(1.7,33));C=C*(1-.35*y[...,None])+col((.25,.17,.08),k)*.35*y[...,None];sv('nhua',C,.5+.10*(c-.5)-.2*sc,.46+.2*(b-.5)+.15*y)
# gia da ghe
v,_=np.mgrid[0:N,0:N];ce=ns(.35,41);k=.8+.4*(ce-.5)+.35*(b-.5);we=ss(.60,.82,a);cr=ss(.965,.99,1-np.abs(ns(1.35,44)-.5)*2);C=col((.022,.040,.095),k);C=C*(1-.5*we[...,None])+col((.09,.10,.12),k)*.5*we[...,None];C*=(1-.6*cr)[...,None];sv('da',C,.5+.5*(ce-.5)-.5*cr,.50+.25*we-.1*(ce-.5))
# san tau
k=.75+.9*(c-.5)+.4*(b-.5);C=col((.085,.085,.09),k);sv('santau',C,.5+.3*(c-.5),.55+.4*(a-.5))
# ri/toi
k=.6+.9*(b-.5)+.6*(c-.5);C=col((.10,.062,.042),k);sv('ri',C,.5+.5*(b-.5)+.3*(c-.5),.8+.2*(a-.5))
# nhieu ban (R lon, G soc doc, B min)
g=np.dstack([ns(.9,51,512),ns(1.1,52,512,ax=1,ay=.07),ns(1.6,53,512)]);cv2.imwrite('game/canh/ban.png',(np.clip((g-.5)*1.3+.5,0,1)*255).astype(np.uint8))
