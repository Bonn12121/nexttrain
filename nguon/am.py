import numpy as np,subprocess
SR=32000;R=np.random.default_rng(1)
def T(d):return np.arange(int(d*SR))/SR
def nz(n):return R.normal(size=n)
def bp(x,lo,hi,o=3):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);F*=1/np.sqrt(1+(lo/np.maximum(f,.1))**(2*o))/np.sqrt(1+(f/hi)**(2*o));return np.fft.irfft(F,len(x))
def nn(x):return x/(np.abs(x).max()+1e-9)
def rev(x,s=2.5,m=.35,lp=3500):
    n=int(s*SR);ir=bp(nz(n)*np.exp(-np.arange(n)/SR*5/s),80,lp);L=len(x)+n;Y=np.fft.irfft(np.fft.rfft(x,L)*np.fft.rfft(ir,L),L);x=np.r_[x,np.zeros(n)];return x*(1-m)+nn(Y)*np.abs(x).max()*m
def env(t,p):return np.interp(t,[a for a,_ in p],[b for _,b in p])
def sm(n,k):return np.interp(np.arange(n),np.linspace(0,n,k),R.random(k))
def loop(x,c=1.0):
    k=int(c*SR);w=np.linspace(0,1,k);y=x[:-k].copy();y[:k]=y[:k]*np.sqrt(w)+x[-k:]*np.sqrt(1-w);return y
def sv(n,x,g=.9,br='72k'):
    x=nn(x)*g;subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a',br,f'game/am/{n}.mp3'],input=x.astype('<f4').tobytes())
def ph(f):return 2*np.pi*np.cumsum(f)/SR
def saw(f):return ((ph(f)/(2*np.pi))%1)*2-1
def put(x,a,w,g=1):
    i=int(a*SR);w=w[:max(0,len(x)-i)];x[i:i+len(w)]+=w*g
def clack(t,per):
    y=np.zeros(len(t));x=.3
    while x<t[-1]-.3:
        for d in(0,.13): u=T(.09);put(y,x+d,bp(nz(len(u)),90,900)*np.exp(-u*45),1 if d==0 else .7)
        x+=per(x) if callable(per) else per
    return nn(y)
# --- tau
t=T(10);v=env(t,[(0,0),(3,.25),(6,1),(8.4,.6),(9.6,0),(10,0)]);ru=bp(nz(len(t)),25,220)*v+.35*bp(nz(len(t)),200,1400)*v**2;sq=0
for f0,a in((2150,1),(2890,.6),(3420,.45),(1420,.5)):
    f=f0*(1+.012*np.sin(2*np.pi*5.3*t)+.02*(sm(len(t),60)-.5))*env(t,[(0,1),(6,1),(9.5,.9),(10,.88)]);sq=sq+a*np.sin(ph(f)+1.5*np.sin(ph(f*.503)))
sq=sq*env(t,[(0,0),(5.6,0),(6.8,.35),(8.6,1),(9.4,.5),(9.6,0),(10,0)])*(.55+.45*sm(len(t),240))
mo=np.sin(ph(env(t,[(0,50),(6,210),(9.6,30),(10,30)])))*v*.25;h=np.zeros(len(t));u=T(.65);put(h,9.35,bp(nz(len(u)),1500,9000)*np.exp(-u*3.5))
sv('tauden',rev(nn(ru)+nn(sq)*.3+mo+clack(t,lambda x:float(np.interp(x,[0,6,9.5],[.6,.38,1.4])))*.45*v+nn(h)*.22,2.6,.3),br='96k')
t=T(9);v=env(t,[(0,0),(.5,.25),(4,.9),(6.5,.6),(9,0)]);sv('taudi',rev(nn(bp(nz(len(t)),25,240)*v)+np.sin(ph(env(t,[(0,40),(5,260),(9,330)])))*.22*v+.06*np.sin(ph(env(t,[(0,80),(5,522),(9,660)])))*v+clack(t,lambda x:max(.34,1.3-.25*x))*.45*v,2.4,.3),br='80k')
t=T(9);sv('tauchay',loop(nn(bp(nz(len(t)),28,170))*.8+.22*nn(bp(nz(len(t)),180,1200))*(.6+.4*sm(len(t),30))+clack(t,.62)*.42+.05*np.sin(2*np.pi*236*t+2*np.sin(2*np.pi*.4*t)),.8),.9,'80k')
# --- cua
t=T(2.4);x=np.zeros(len(t));u=T(1.6)
for i,f in enumerate((880,698)): put(x,.05+.32*i,(np.sin(2*np.pi*f*u)+.3*np.sin(2*np.pi*f*2.01*u))*np.exp(-u*4)*.4)
x+=nn(bp(nz(len(t)),300,3500))*env(t,[(0,0),(.75,0),(.85,1),(1.55,.8),(1.7,0),(2.4,0)])*.35;u=T(.12);put(x,1.6,nn(bp(nz(len(u)),60,700))*np.exp(-u*40)*.6);sv('cuamo',rev(x,1.4,.25))
t=T(2.2);x=nn(bp(nz(len(t)),1200,8000))*env(t,[(0,0),(.05,1),(.4,.2),(.5,0),(2.2,0)])*.35+nn(bp(nz(len(t)),250,3000))*env(t,[(0,0),(.3,0),(.4,1),(1.0,.8),(1.05,0),(2.2,0)])*.35;u=T(.22);put(x,1.02,nn(bp(nz(len(u)),45,600))*np.exp(-u*22));sv('cuadong',rev(x,1.4,.25))
# --- dien
t=T(6);x=sum(np.sin(2*np.pi*100*k*t+k)*a for k,a in((1,.6),(2,1),(3,.3),(4,.5),(6,.4),(8,.25),(12,.2),(20,.1)))*(.8+.2*sm(len(t),80))+.25*nn(bp(nz(len(t)),3000,9000))*(sm(len(t),200)>.75);sv('denre',loop(x,.5),.5)
t=T(.7);sv('tach',nn(bp(nz(len(t)),400,9000))*np.exp(-t*60)+.4*np.sin(2*np.pi*120*t)*np.exp(-t*12)*(R.random(len(t))>.3),.7)
t=T(3);sv('tatdien',rev(np.sin(ph(env(t,[(0,160),(2.4,22),(3,18)])))*env(t,[(0,1),(2.4,.5),(3,0)])+.3*saw(env(t,[(0,100),(2,18),(3,10)]))*env(t,[(0,1),(2,0),(3,0)])+nn(bp(nz(len(t)),60,2500))*np.exp(-t*22)*1.6,2.4,.4))
# --- nen
t=T(26);x=0
for lo,hi,a,k in((30,110,1,14),(180,420,.42,22),(520,760,.16,30)): x=x+nn(bp(nz(len(t)),lo,hi,4))*a*(.25+sm(len(t),k))
for f in(61,92.3,137): x=x+.06*np.sin(2*np.pi*f*t+3*np.sin(2*np.pi*.07*t))*sm(len(t),12)
sv('nen',loop(x,3),.8,'80k')
def metal(d,f0,seed,dec=3):
    r=np.random.default_rng(seed);t=T(d);return nn(sum(np.sin(2*np.pi*f0*m*t+r.random()*6)*np.exp(-t*(dec+m*1.1*r.random()))*r.random() for m in(1,1.47,2.09,2.56,3.2,4.1,5.43,6.8,8.2))+.5*nn(bp(nz(len(t)),200,5000))*np.exp(-t*60))
sv('va1',rev(metal(2.2,190,3),3.4,.72,1800));sv('va2',rev(np.r_[metal(.5,120,8),metal(2.4,96,9)],3.6,.75,1400))
t=T(2);x=0
for f in(1300,2100): x=x+np.sin(ph(f*(1+.5*np.exp(-t*50))))*np.exp(-t*38)
sv('giot',rev(x,1.8,.55),.6)
for q in range(4):
    t=T(.32);x=nn(bp(nz(len(t)),70+10*q,420))*np.exp(-t*32)+.35*nn(bp(nz(len(t)),1200,4500))*np.exp(-((t-.018)/.012)**2)+.22*nn(bp(nz(len(t)),700,3500))*np.exp(-((t-.10)/.02)**2);sv(f'buoc{q}',rev(x,.7,.16),.7,'56k')
t=T(1.0);x=np.zeros(len(t));u=T(.6)
for a,g in((0,1),(.26,.7)): put(x,a,np.sin(ph(48+26*np.exp(-u*30)))*np.exp(-u*13),g)
sv('tim',x,.95,'56k')
# --- quai
def formant(s,fs):
    F=np.fft.rfft(s);f=np.fft.rfftfreq(len(s),1/SR);return np.fft.irfft(F*sum(a/(1+((f-c)/w)**2) for c,w,a in fs),len(s))
def het(d,f0,f1,seed,rough=.5,fs=((900,130,1),(1500,180,.9),(2900,300,.7),(4100,500,.5))):
    r=np.random.default_rng(seed);t=T(d);n=len(t);k=int(d*70);f=env(t,[(0,f0*.6),(.08,f0),(d*.45,f1),(d*.85,f1*.8),(d,f0*.5)])*(1+.035*np.sin(2*np.pi*(7+3*r.random())*t)+.08*rough*np.interp(np.arange(n),np.linspace(0,n,k),r.normal(size=k)))
    y=formant(saw(f)+.6*saw(f*.5)*rough+.55*nn(nz(n))*rough,fs);return np.tanh(nn(y)*(3+4*rough))*env(t,[(0,0),(.03,1),(d*.8,.9),(d,0)])
def mixn(*a):
    o=np.zeros(max(map(len,a)))
    for x in a:o[:len(x)]+=x
    return o
t=T(2.6);boom=np.sin(ph(34+70*np.exp(-t*9)))*np.exp(-t*2.2)*1.2+nn(bp(nz(len(t)),30,3000))*np.exp(-t*9)*.7
sv('het1',rev(mixn(het(1.9,620,980,1,.8)*.7,het(1.8,470,1310,2,1.)*.6,het(1.9,230,330,3,1.1,((600,120,1),(1100,200,.8),(2500,400,.5)))*.6,boom*.9),1.8,.22,6000),1,'112k')
sv('het2',rev(mixn(het(1.7,300,250,5,1.2,((500,100,1),(950,160,.9),(2300,300,.6))),het(1.7,900,1500,6,.9)*.7,boom),1.8,.22,6000),1,'112k')
sv('het3',rev(mixn(het(2.4,560,900,8,.6)*.8,het(2.,1050,1720,9,.7)*.6,boom*.9),2,.25,7000),1,'112k')
t=T(3.2);x=sum(np.sin(ph(f*(1+.02*np.sin(2*np.pi*q*t))))/(i+1)**.5 for i,(f,q) in enumerate(((1567,6),(1661,7),(1760,5),(2217,8),(784,5),(831,6))))*env(t,[(0,0),(.01,1),(.6,.6),(3.2,0)])
sv('giat',rev(nn(x)*.7+nn(bp(nz(len(t)),40,1200))*np.exp(-t*7)*.8+np.sin(ph(30+60*np.exp(-t*8)))*np.exp(-t*2)*.9,2,.3,7000),.95)
t=T(5);x=np.zeros(len(t));u=T(2.4)
for i in range(2):
    e=env(u,[(0,0),(.7,1),(1,.1),(1.2,.15),(1.7,.8),(2.4,0)]);put(x,i*2.5,(nn(formant(nz(len(u)),((420,120,1),(1200,250,.5),(2600,500,.3))))*.8+nn(bp(saw(38+6*np.sin(u*9))*nz(len(u)),80,900))*.9)*e)
sv('tho',rev(x,.9,.18),.9)
t=T(4.2);x=np.zeros(len(t));r=np.random.default_rng(7);k=.1
while k<3.8:
    d=.06+.14*r.random();u=T(d);c=1+r.integers(0,3);put(x,k,nn(formant(nz(len(u)),((490*c,200,1),(2300,500,.9),(5200,900,.8)))*np.sin(np.pi*np.clip(u/d,0,1))),.4+.6*r.random());k+=d*(.7+r.random()*.8)
sv('thitham',rev(x,1.4,.4),.8)
t=T(3);x=np.zeros(len(t));u=T(.45)
for a in(.1,.75,1.35,1.8,2.3): put(x,a,nn(bp(nz(len(u)),1500,7000))*np.abs(np.sin(u*2*np.pi*(38+20*r.random())))*env(u,[(0,0),(.1,1),(.45,0)]))
sv('cao',rev(x,1.,.25),.8)
t=T(2.8);x=np.zeros(len(t));u=T(.3)
for a in(.05,.45,.85,1.7,1.85): put(x,a,np.sin(ph(110+120*np.exp(-u*70)))*np.exp(-u*24)+.5*nn(bp(nz(len(u)),150,1300))*np.exp(-u*40))
sv('go',rev(x,1.3,.3),.95)
t=T(1.6);x=np.zeros(len(t));u=T(.02)
for a in np.sort(r.random(16))*1.1: put(x,a,nn(bp(nz(len(u)),500,6000))*np.exp(-u*260),.3+.7*r.random())
sv('gay',rev(x,.8,.2),.9)
t=T(5);sv('nhieu',loop(bp(nn(nz(len(t)))*(.5+.5*(sm(len(t),700)>.4))*.5+.35*np.sign(np.sin(2*np.pi*59*t))*sm(len(t),40),300,8000),.4),.7)
t=T(6);sv('gam',rev(nn(bp(saw(env(t,[(0,38),(3,44),(6,31)]))*(1+.7*nn(bp(nz(len(t)),10,60))),40,700))*env(t,[(0,0),(1.5,1),(4.5,.9),(6,0)]),2,.3,1500),.95)
t=T(12);x=sum(np.sin(ph(f*(1+.006*np.sin(2*np.pi*(.11+.03*i)*t))))*(.4+.6*sm(len(t),8)) for i,f in enumerate((55,58.3,82.4,87.3,110.9,164.8,174.6)))
sv('cang',rev(nn(x)*env(t,[(0,.2),(12,1)])+.2*nn(bp(nz(len(t)),200,900))*env(t,[(0,0),(12,.7)]),2,.3),.9,'80k')
t=T(3.5);x=np.zeros(len(t));u=T(2.2)
for i,f in enumerate((659,587,523,440)): put(x,i*.42,(np.sin(2*np.pi*f*u)+.35*np.sin(2*np.pi*f*2.76*u)*np.exp(-u*5))*np.exp(-u*2.2)*.5)
sv('chuong',rev(bp(x,350,3000),2.2,.35),.7)
