from nguoi import *
import time
TQ,TT=faces('helper-tights');SQ,_=faces('helper-skirt');BQ,BT=faces('body')
_h=sum(WT[:,BI[b]] for b in KEEP if b[:5] in('wrist','finge','lower') and b[:8]!='lowerleg');KT=_h[BQ].max(1)<.4
MK={}
for m in'lips eyelids fingernails toenails ears inside-mouth face'.split():
    i=cv2.imread(f'/home/claude/src/mpfb/src/mpfb/data/textures/mpfb_{m}.jpg',0);MK[m]=i
def bd(n,Fq): return n.pose(n.R),Fq
def closed(V,Fq):
    e={}
    for q in Fq:
        q=list(dict.fromkeys(q.tolist()))
        for a,b in zip(q,q[1:]+q[:1]): e[(a,b)]=1
    nx={b:a for a,b in e if (b,a) not in e};V=V.copy();F2=[];VV=[]
    while nx:
        a0=next(iter(nx));lp=[a0];b=nx.pop(a0)
        while b!=a0 and b in nx: lp.append(b);b=nx.pop(b)
        c=len(V)+len(VV);VV.append(V[lp].mean(0));F2+=[[x,y,c,c] for x,y in zip(lp,lp[1:]+lp[:1])]
    return (np.r_[V,VV],np.r_[Fq,F2]) if VV else (V,Fq)
def garment(n,parts,keep,h=.0125,smooth=6,ex=None):
    """khoi vai o the nghi -> cat -> gan trong so"""
    A=[]
    for Fq,off in parts:
        V,Fc=closed(n.R,Fq);f,_=tris(Fc);P=V[f];N=normals(V,Fc);w=[(1,0,0),(0,1,0),(0,0,1),(1/3,)*3,(.5,.5,0),(0,.5,.5),(.5,0,.5),(.66,.17,.17),(.17,.66,.17),(.17,.17,.66)]
        S=np.concatenate([P[:,0]*a+P[:,1]*b+P[:,2]*c for a,b,c in w]);M=np.concatenate([nz(N[f[:,0]]*a+N[f[:,1]]*b+N[f[:,2]]*c) for a,b,c in w])
        o=np.full(len(S),off) if np.isscalar(off) else off(S);A.append((cKDTree(S),S,M,o))
    al=np.concatenate([a[1] for a in A]);lo=al.min(0)-.12;hi=al.max(0)+.12
    def fn(X):
        r=None
        for t,S,M,o in A:
            d,i=t.query(X,k=1,workers=-1);sg=np.einsum('ij,ij->i',X-S[i],M[i]);q=np.where((sg<0)&(d<.135*n.sc),-d,d)-o[i];e=((X<lo+.02)|(X>hi-.02)).any(1);q[e]=np.abs(q[e])+.01
            if r is None:r=q
            else:
                k=.03;hh=np.clip(.5+.5*(q-r)/k,0,1);r=q*(1-hh)+r*hh-k*hh*(1-hh)
        return r if ex is None else ex(X,r)
    v,f=sdfmesh(fn,lo,hi,h)
    o=tob(v,f,'vol');md=o.modifiers.new('r','REMESH');md.mode='VOXEL';md.voxel_size=h*1.1;m2=o.modifiers.new('s','SMOOTH');m2.iterations=smooth;m2.factor=.5
    v,f=fromb(o,True);bpy.data.objects.remove(o,do_unlink=True)
    if normals(v,f)[v[:,1].argmax()][1]<0: f=f[:,::-1]
    L=smoothborder(cut(v,f,keep(v)));u=np.unique(np.concatenate([p[0].ravel() for p in parts]));L.W=transfer(L.V,n.R[u],WT[u],8);L.rest=L.V.copy();return L
def posed(n,L): L.V=n.pose(L.V,L.W);return L
def armcut(n,frac=1.0):
    def k(v):
        r=np.ones(len(v),bool)
        for s in'LR':
            a=n.J['lowerarm01.'+s];b=n.J['wrist.'+s];d=nz(b-a);L=np.linalg.norm(b-a);sg=1 if s=='L' else -1
            c=n.J['upperarm01.'+s]
            t=(v-a)@d
            if frac>0: far=t>L*frac
            else:
                d2=nz(a-c);far=(v-c)@d2>np.linalg.norm(a-c)*(-frac)
            r&=~(far&(v[:,0]*sg>.22*n.sc)&(v[:,1]>.3*n.sc))
        return r
    return k
def neckcut(n,dy=0.,tilt=.35):
    c=(n.J['neck01']+np.array([0,.012+dy,0]));ax=nz(np.array([0,1,tilt]))
    return lambda v:((v-c)@ax<0)|(np.abs(v[:,0])>.13*n.sc)
def V_open(n,yb,w=.075,top=None):
    top=top or n.J['neck01'][1]+.03
    return lambda v: ~((v[:,2]>n.J['neck01'][2]-.0)&(v[:,1]>yb)&(np.abs(v[:,0])<w*np.clip((v[:,1]-yb)/(top-yb),0,1.2)))
def setsc(n): n.sc=n.J['head'][1]/1.55 if n.J['head'][1]<1.4 else 1.0
class Ao:pass
def inframe(n,bone,Vv): M=np.linalg.inv(n.M[bone]);return (np.c_[Vv,np.ones(len(Vv))]@M.T)[:,:3]
def outframe(n,bone,Vv): return (np.c_[Vv,np.ones(len(Vv))]@n.M[bone].T)[:,:3]
def pn(n,L,poly,off=.004,pid=0,bone='spine01',h=.009,bulge=None,t=0):
    if L is getattr(n,'jk',None) or getattr(L,'part','')=='ao':
        bv=n.pose(n.R);bv=bv+normals(bv,TQ)*.012;s=(np.r_[inframe(n,bone,L.V),inframe(n,bone,bv)],np.r_[L.F,TQ+len(L.V)]);L=Luoi(s[0],s[1],W=np.r_[L.W,WT])
    s=(inframe(n,bone,L.V),L.F);p=panel(poly,s,L.W,off=off,h=h,pid=pid,bulge=bulge,t=t);p.V=outframe(n,bone,p.V);return p
def mir(p): return [(-x,y) for x,y in p][::-1]
def suit(n,sim=26,tie=True,vy=.27,hem=-.10,open_=True,double=False,shirtpid=2,tiepid=3,loose=.0,wr=-.055,legs=True,shoes=True,armfrac=.97):
    """vest: pid 1 vai ao, 2 so mi, 3 ca vat, 4 kim loai, 5 giay"""
    J=n.J;out=[];col=[(n.pose(n.R),BQ)]
    hip=J['upperleg01.L'][1];nk=J['neck01'][1];yb=nk-vy
    if legs:
        an=J['foot.L'][1]
        off=lambda S:np.where(S[:,1]>hip-.05,.012,.012+.016*ss(hip-.1,an,S[:,1])+loose)
        tr=garment(n,[(TQ,off)],lambda v:(v[:,1]<hip+.09)&(v[:,1]>an+.012)&(np.abs(v[:,0])<.36*n.sc),h=.0135)
        posed(n,tr);pin=ss(hip-.02,hip+.05,tr.rest[:,1]);cloth(tr,col,pin,frames=sim,shrink=wr*.8,bend=.8);tr.pid=1;tr.part='quan';out.append(tr);col.append((tr.V.copy(),tr.F))
    if shoes:
        for s in'LR':
            sh=shoe(n,s);out.append(sh)
    pad=lambda S:.016+loose+.012*ss(J['upperarm01.L'][0]-.05,J['upperarm01.L'][0]+.01,np.abs(S[:,0]))*ss(nk-.16,nk-.08,S[:,1])
    sk=lambda S:np.where(S[:,1]>hip-.25,.022+loose,-.05)
    a=armcut(n,armfrac);b=neckcut(n);vo=V_open(n,yb) if open_ else (lambda v:np.ones(len(v),bool))
    jk=garment(n,[(TQ,pad),(SQ,sk)],lambda v:a(v)&b(v)&vo(v)&(v[:,1]>hip+hem),h=.0125)
    posed(n,jk);y=jk.rest[:,1];pin=np.maximum(ss(nk-.10,nk-.045,y)*(np.abs(jk.rest[:,0])<J['upperarm01.L'][0]+.02),0)
    cloth(jk,col,pin,frames=sim,shrink=wr,bend=1.2);jk.pid=1;jk.part='ao'
    # so mi + ca vat
    bodyL=Luoi(col[0][0],TQ,W=WT)
    nz0=J['neck01'][2]
    if open_:
        w=.074;p=[(-w,nk-.035),(-.05,nk-.022),(0,nk-.035),(.05,nk-.022),(w,nk-.035),(w*.8,nk-.1),(.012,yb-.05),(-.012,yb-.05),(-w*.8,nk-.1)]
        sh=pn(n,bodyL,p,off=.012,pid=shirtpid);out.append(sh)
        if tie:
            k=nk-.028;t=[(-.017,k),(.017,k),(.013,k-.035),(.032,yb+.02),(.034,yb-.06),(-.034,yb-.06),(-.032,yb+.02),(-.013,k-.035)]
            out.append(pn(n,bodyL,t,off=.020,pid=tiepid,h=.007,bulge=lambda P:.006*np.cos(np.clip(P[:,0]/.03,-1,1)*1.5)+.008*ss(k-.045,k-.01,P[:,1])))
        # co so mi
        out.append(collar(n,shirtpid,.030))
        # ve ao
        x0=.074
        lp=[(x0*.94,nk+.012),(x0+.028,nk-.018),(x0+.052,nk-.075),(x0+.022,nk-.088),(x0+.046,nk-.11),(.055,yb+.06),(.006,yb-.005),(.022,yb+.06),(x0*.72,nk-.09)]
        for q in(lp,mir(lp)): out.append(pn(n,jk,q,off=.007,pid=1,h=.009,t=.004))
    # mep than truoc + tui + cuc
    n.jk=jk
    e=[(.004,yb),(.016,yb-.01),(.014,hip+hem+.03),(.002,hip+hem+.012)];out.append(pn(n,jk,e,off=.0045,pid=1,h=.012))
    for sx in(1,-1):
        c=.115*sx;yy=hip+.035;q=[(c-.06,yy),(c+.06,yy+.004),(c+.06,yy-.045),(c-.06,yy-.049)];out.append(pn(n,jk,q,off=.006,pid=1,h=.012,t=.003))
    q=[(.075,nk-.205),(.15,nk-.198),(.15,nk-.225),(.075,nk-.232)];out.append(pn(n,jk,q,off=.006,pid=1,h=.01))
    n.jk=jk;n.yb=yb
    for i in range(3): out.append(button(n,jk,(-.012,yb-.045-.1*i),.0085,4 if n.sex=='x' else 6))
    jk2=thick(jk,.008);jk2.pid=1;jk2.part='ao';out.append(jk2);return out
def button(n,L,xy,r,pid,bone='spine01',d=.004):
    s=inframe(n,bone,L.V);bv=BVHTree.FromPolygons(s.tolist(),[list(dict.fromkeys(q.tolist())) for q in L.F]);h=bv.ray_cast(Vector((xy[0],xy[1],2)),Vector((0,0,-1)))
    c=np.array(h[0]) if h[0] else np.array([xy[0],xy[1],.12]);v,f=lathe([(0.0001,d*1.3),(r*.6,d*1.3),(r*.85,d),(r,d*.4),(r,-.004)],14);v=np.c_[v[:,0],v[:,2],v[:,1]]+c;f=f[:,::-1]
    o=Luoi(v,f,pid=pid);o.W=np.repeat(transfer(c[None],s,L.W,3),len(v),0);o.V=outframe(n,bone,v);return o
def collar(n,pid,h=.03,r=1.0,gap=.35):
    """co ao: vong quanh co, mo phia truoc"""
    J=n.J;v=n.R;u=np.unique(BQ);b=v[u];yc=J['neck01'][1];Vv=[];Ff=[];m=34;R=[]
    ang=np.linspace(gap*.35,2*np.pi-gap*.35,m)
    tilt=-.30
    c=np.array([0,yc+.012,J['neck01'][2]-.004])
    bv=BVHTree.FromPolygons(v.tolist(),[list(dict.fromkeys(q.tolist())) for q in BQ])
    rows=[(-.018,.012),(0.004,.009),(h*.8,.010),(h,.013),(h*.55,.021),(-.012,.032),(-.014,.028)]
    for hh,o in rows:
        for a in ang:
            d=np.array([math.sin(a),0,math.cos(a)]);z=d[2];p=c+np.array([0,hh+tilt*z*.07-.012*max(0,z)**2,0]);q=bv.ray_cast(Vector(p),Vector(d),.3);rr=q[3] if q[0] else .07
            Vv.append(p+d*(min(rr,.105)+o*r))
    for i in range(len(rows)-1):
        for j in range(m-1): Ff.append([i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j])
    L=Luoi(np.array(Vv),np.array(Ff),pid=pid);w=np.zeros((len(L.V),len(KEEP)));w[:,BI['neck01']]=.35;w[:,BI['spine01']]=.65;L.W=w;L.rest=L.V.copy();return posed(n,L)
def shoe(n,s,pid=5):
    u=np.unique(BQ);y0=n.J['foot.'+s][1]+.035;sg=1 if s=='L' else -1
    fl=BQ[(n.R[BQ][:,:,1]<y0+.05).all(1)&(n.R[BQ][:,:,0]*sg>0).all(1)&(np.abs(n.R[BQ][:,:,0])<.45).all(1)]
    fl=fl[WT[fl][:,:,[BI['foot.'+s],BI['toe1-1.'+s],BI['lowerleg01.'+s]]].sum(2).min(1)>.8]
    def ex(X,r):
        return np.maximum(r,-(X[:,1]+.012))
    L=garment(n,[(fl,.013)],lambda v:v[:,1]<y0+.01,h=.0085,smooth=5,ex=ex);k=L.V[:,1]<.008;L.V[k,1]=-.012;posed(n,L);L.pid=pid;return L
def hullout(V,q,H,d):
    E=H.equations;s=V@E[:,:3].T+E[:,3];m=s.max(1);i=s.argmax(1);k=m<d;V=V.copy();V[k]+=E[i[k],:3]*(d-m[k])[:,None];return V
def dress(n,length=.62,flare=.10,sleeve=-.75,sim=50,low=.0,wr=-.06,rag=.0,pid=1,waist=True,seat=None,neck=.02,loose=0,tay=False):
    J=n.J;hip=J['upperleg01.L'][1];nk=J['neck01'][1];hem=hip-length;wa=hip+.12
    off=lambda S:.012+loose+.012*ss(nk-.1,wa,S[:,1])
    def sk(S): return .014+loose+flare*ss(wa,hem,S[:,1])
    a=armcut(n,sleeve);b=neckcut(n,-neck,.5)
    def kp(v):
        r=a(v)&b(v)&(v[:,1]>hem)
        if rag: r&=v[:,1]>hem+rag*fbm(v*np.array([1,.2,1]),14,3,5)*1.5
        return r
    parts=[(TQ[(n.R[TQ][:,:,1]>hip-.05).all(1)],off),(SQ,sk)]
    L=garment(n,parts,kp,h=.0125)
    L.pid=pid;posed(n,L);y=L.rest[:,1]
    pin=ss(nk-.09,nk-.04,y);col=[(n.pose(n.R),BQ)]
    if seat: col.append(seat)
    if seat:
        from scipy.spatial import ConvexHull
        v=col[0][0];wl=WT[:,[BI['upperleg01.L'],BI['upperleg01.R']]].sum(1);wk=WT[:,[BI['lowerleg01.L'],BI['lowerleg01.R']]].sum(1);bb=np.zeros(len(v),bool);bb[np.unique(BQ)]=1
        for w in(wl,wk):
            q=v[bb&(w>.55)];q=q+nz(q-q.mean(0))*.004;H=ConvexHull(q);ff=H.simplices.copy();a=q[ff];nn=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);fl=np.einsum('ij,ij->i',nn,a.mean(1)-q.mean(0))<0;ff[fl]=ff[fl][:,::-1];col.append((q,np.c_[ff,ff[:,2]]));L.V=pushout(L.V,q,col[-1][1],.008,3) if 0 else hullout(L.V,q,H,.008)
    cloth(L,col,pin,frames=sim,shrink=wr,bend=.25,stiff=12,mass=.35);n.chan=(L.V.copy(),L.F) if seat else None;n.jk=L;L.part='vay';r=thick(L,.004);r.pid=pid;r.part='vay';return r
def dauden(n,front=0.,low=0.):
    e=n.eye['l'];top=n.R[np.unique(BQ),1].max();H=top-e[1];hz=n.J['head'][2];line=e[1]+H*(.52+front)
    def f(q):
        R=q['R'];z=R[...,2]-hz;x=np.abs(R[...,0]);lim=np.where(z>.03,line-2.2*x**1.5,np.where(z>-.02,e[1]+.6*(z+.02)*H*10,e[1]-.075+low));j=.006*(fbm(R,90,3,3)-.5)*2
        return ss(-.004,.012,R[...,1]-lim+j)*(x<.12)*(R[...,1]>e[1]-.09)
    return f
def scalp(n,cnt,rng,front=.0,low=.0):
    """goc toc tren da dau"""
    f,_=tris(BQ);V=n.R;c=V[f].mean(1);e=n.eye['l'];hd=np.array([0,e[1]+.02,n.J['head'][2]+.0]);top=V[np.unique(BQ),1].max();H=top-e[1]
    N=normals(V,BQ);k=(c[:,1]>e[1]-.02+low)&(np.abs(c[:,0])<.12)
    line=e[1]+H*(.52+front);zz=c[:,2]-hd[2]
    # vien toc: tran cao, thai duong, sau gay
    lim=np.where(zz>.03,line-2.2*np.abs(c[:,0])**1.5+0*zz,np.where(zz>-.02,e[1]+.0+.6*(zz+.02)*H*10,e[1]-.075+low))
    k=(c[:,1]>lim)&(np.abs(c[:,0])<.12)&(WT[f].mean(1)[:,BI['head']]>.5)&(c[:,1]>e[1]-.09)
    f=f[k];P=V[f];ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1);i=rng.choice(len(f),cnt,p=ar/ar.sum());w=rng.dirichlet((1,1,1),cnt)
    p=(P[i]*w[:,:,None]).sum(1);nn=nz((N[f[i]]*w[:,:,None]).sum(1));return p,nn,f
def hair(n,cnt,L,rng,part=0.,face=0.,front=0,col=None,width=.014,grav=.14,wild=.2,offs=.006,shorten=None,short=False,flow=None,stop=None,low=0,step=.016):
    """toc: L=chieu dai. face>0: phan toc phu mat"""
    p,nn,f=scalp(n,cnt,rng,front,low);e=n.eye['l'];top=n.R[np.unique(BQ),1].max();c0=np.array([part,top,n.J['head'][2]+.01])
    d=p-c0;d[:,1]*=.3;d=nz(d)
    sx=np.sign(p[:,0]-part);fr=ss(-.01,.06,p[:,2]-n.J['head'][2])
    d[:,0]+=sx*fr*(1-face)*1.6
    if face>0: d[:,2]+=fr*face*.8
    d=nz(d-nn*(np.einsum('ij,ij->i',d,nn)[:,None])*.85+nn*.15)
    P=n.M['head'];pp=outframe(n,'head',p);dd=d@P[:3,:3].T
    ln=np.full(cnt,L)*(.75+.35*rng.random(cnt)) if np.isscalar(L) else L(p,rng)
    w=np.zeros((cnt,len(KEEP)));w[:,BI['head']]=1
    n.toc_=dauden(n,front,low)
    S=strips(pp,dd,ln,w,None,col or [(n.pose(n.R),BQ)],rng,width=width,grav=grav,wild=wild,offs=offs,flow=flow,stop=stop,step=step,stick=n.P('head')[1]-(.0 if not short else 9))
    return S
def hairw(n,S,soft=.35):
    """phan toc dai di theo co/vai nhe"""
    y=S.V[:,1];h=n.P('head')[1];k=ss(h-.05,h-.35,y)[:,None]*soft*2;k=np.clip(k,0,.85);w=np.zeros_like(S.W);w[:,BI['head']]=1-k[:,0];w[:,BI['spine01']]=k[:,0];S.W=w;return S
def eyes(n,sc=1.0,fwd=0.):
    o=[]
    for k in'lr':
        v,f=ball((0,0,0),1,24,16);v2=np.c_[v[:,0],-v[:,2],v[:,1]]  # cuc huong +z
        r=n.er[k]*sc;bul=1+.05*ss(.80,.98,v2[:,2]);uv=np.c_[.5+v2[:,0]*.5,.5+v2[:,1]*.5];b=v2[:,2]<0
        uv[b]=.5+(uv[b]-.5)/np.maximum(1e-3,np.linalg.norm(uv[b]-.5,axis=1,keepdims=True))*.5
        p=v2*r*bul[:,None]+n.eye[k]+np.array([0,0,fwd]);L=Luoi(outframe(n,'head',p),f,uv[f],mat='mat');w=np.zeros((len(v),len(KEEP)));w[:,BI['head']]=1;L.W=w;o.append(L)
    return o
def teeth(n,c,w,d,rows,jaw=True,seed=0,sharp=.5,pid=7,size=1.,gum=True,bend=0):
    """ham rang vong cung: c tam (the nghi), w nua rong, d sau"""
    rg=np.random.default_rng(seed);VV=[];FF=[];W=[];k=0;pd=[]
    for up,y,cnt,len_ in rows:
        for i in range(cnt):
            a=(i+.5)/cnt*2-1;th=a*1.35;x=w*math.sin(th)/math.sin(1.35);z=d*(math.cos(th)-1)*1.0;tw=w*2.1/cnt*(.45+.1*rg.random())*math.cos(th*.55);l=len_*(.75+.5*rg.random());sh=sharp*(.6+.8*rg.random())
            s=-1 if up else 1;pr=[(1.0,0),(1.02,.35),(.9,.7),(max(.1,.75*(1-sh)),.95),(.05,1.05)];ex=rg.normal(0,.12)
            vv=[]
            for q,t in pr:
                for aa in np.linspace(0,2*np.pi,8,endpoint=False): vv.append([math.sin(aa)*tw*q+ex*l*t*.4,s*l*t,math.cos(aa)*tw*.55*q])
            vv=np.array(vv);ca,sa=math.cos(th),math.sin(th);vv=np.c_[vv[:,0]*ca+vv[:,2]*sa,vv[:,1],-vv[:,0]*sa+vv[:,2]*ca]+np.array([x,y+bend*a*a,z])+np.array(c)
            ff=[[r*8+j,r*8+(j+1)%8,(r+1)*8+(j+1)%8,(r+1)*8+j] for r in range(4) for j in range(8)];VV.append(vv);FF.append(np.array(ff)[:, ::-1 if up else 1]+k);k+=40
            ww=np.zeros((40,len(KEEP)));ww[:,BI['jaw' if (jaw and not up) else 'head']]=1;W.append(ww);pd+= [pid]*40
        if gum:
            th=np.linspace(-1.35,1.35,20);P=np.c_[w*np.sin(th)/math.sin(1.35),np.full(20,y+(.004 if up else -.004)*size)+bend*(th/1.35)**2,d*(np.cos(th)-1)]+np.array(c);v,f=tube(P,.0062*size,8);VV.append(v);FF.append(f+k);k+=len(v);ww=np.zeros((len(v),len(KEEP)));ww[:,BI['jaw' if (jaw and not up) else 'head']]=1;W.append(ww);pd+=[8]*len(v)
    L=Luoi(np.concatenate(VV),np.concatenate(FF),pid=pid);L.W=np.concatenate(W);L.at['pid']=np.array(pd,float);L.rest=L.V.copy();return posed(n,L)
def rigid(n,v,f,bone,pid,rest=True):
    L=Luoi(v,f,pid=pid);w=np.zeros((len(v),len(KEEP)));w[:,BI[bone]]=1;L.W=w;L.rest=L.V.copy();return posed(n,L) if rest else L
def cap(n,pid=1,s=1.0,tilt=0):
    """mu luoi trai can bo ga"""
    e=n.eye['l'];top=n.R[np.unique(BQ),1].max();y=e[1]+.052;u=n.R[np.unique(BQ)];b=u[np.abs(u[:,1]-y-.01)<.012];rx=np.abs(b[:,0]).max()+.007;zc=(b[:,2].max()+b[:,2].min())/2;rz=np.ptp(b[:,2])/2+.009
    o=[];m=48
    def ring(rr,yy,fz=0,ov=1): a=np.linspace(0,2*np.pi,m,endpoint=False);return np.c_[np.sin(a)*rx*rr,yy+fz*np.cos(a),zc+np.cos(a)*rz*rr*ov]
    pr=[ring(.98,y-.012),ring(1.0,y-.014),ring(1.01,y+.0),ring(1.015,y+.028,.004)]
    V=np.concatenate(pr);F_=np.array([[i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j] for i in range(len(pr)-1) for j in range(m)]);o.append(rigid(n,V,F_,'head',9))
    pr=[ring(1.02,y+.026,.004),ring(1.03,y+.031,.005),ring(1.18,y+.047,.018,1.03),ring(1.29,y+.060,.022,1.05),ring(1.31,y+.066,.024,1.05),ring(1.26,y+.073,.025,1.05),ring(.95,y+.079,.022),ring(.5,y+.081,.012),ring(.02,y+.082,0)]
    V=np.concatenate(pr);w=fbm(V,16,3,4)-.5;V[:,1]+=w*.012;F_=np.array([[i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j] for i in range(len(pr)-1) for j in range(m)]);o.append(rigid(n,V,F_,'head',1))
    # luoi trai
    a=np.linspace(-1.12,1.12,26);R=[]
    for q,(dr,dy) in enumerate([(0,0),(.02,-.006),(.042,-.017),(.056,-.029),(.056,-.032),(.04,-.020),(.0,-.005)]):
        k=np.cos(a/1.12*np.pi/2)**.6;R.append(np.c_[np.sin(a)*(rx*1.0+dr*k*.6),y-.008+dy*k-.0*np.abs(a),zc+np.cos(a)*rz*1.0+dr*k])
    V=np.concatenate(R);M_=26;F_=np.array([[i*M_+j,(i+1)*M_+j,(i+1)*M_+j+1,i*M_+j+1] for i in range(6) for j in range(M_-1)]);o.append(rigid(n,V,F_,'head',9))
    # phu hieu + day
    v,f=lathe([(.0001,.006),(.008,.006),(.012,.004),(.016,.003),(.017,0),(.017,-.004)],20);v=np.c_[v[:,0],v[:,2]*1.25,v[:,1]];v+=np.array([0,y+.044,zc+rz*1.10+.004]);v[:,2]+=(v[:,1]-y-.044)*.5
    o.append(rigid(n,v,f[:,::-1],'head',4));th=np.linspace(-1.2,1.2,24);P=np.c_[np.sin(th)*(rx*1.02+.003),y+.004-.004*np.cos(th),zc+np.cos(th)*(rz*1.02+.003)];v,f=tube(P,.0032,6);o.append(rigid(n,v,f,'head',4));return o
def neckfix(n):pass
# ------------- gom, ve mau, xuat
def hide(n,Ls,keepfn=None,margin=0.):
    """xoa mat da bi quan ao che"""
    V=n.pose(n.R);N=normals(V,BQ);fc=V[BQ].mean(1);cv=[(L.V,L.F) for L in Ls]
    if not cv: return np.ones(len(BQ),bool)
    t=BVHTree.FromPolygons(np.concatenate([c[0] for c in cv]).tolist(),sum([[ [x+o for x in dict.fromkeys(q.tolist())] for q in f] for (v,f),o in zip(cv,np.cumsum([0]+[len(c[0]) for c in cv]))],[]))
    h=np.zeros(len(V),bool);u=np.unique(BQ);rg=np.random.default_rng(1);R=nz(rg.normal(size=(10,3)))
    for i in u:
        c=0;p=Vector(V[i]+N[i]*.001)
        for d in [N[i]]+[nz(N[i]*1.1+r) for r in R[:6]]:
            if t.ray_cast(p,Vector(d),.09)[0] is not None: c+=1
        h[i]=c>=7
    return ~h[BQ].all(1)
def skinmaps(n,L,size,aov):
    vl=n.R;dl=np.linalg.norm(vl-n.eye['l'],axis=1);dr=np.linalg.norm(vl-n.eye['r'],axis=1)
    a,m=atlas([L],size,lambda L:np.c_[L.rest,L.V,aov,getattr(L,'N',normals(L.V,L.F))])
    q={'R':a[...,:3],'P':a[...,3:6],'ao':a[...,6],'N':a[...,7:10],'m':m}
    for k,i in MK.items(): q[k]=cv2.resize(i,(size,size),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    q['de']=np.minimum(np.linalg.norm(q['R']-n.eye['l'].astype(np.float32),axis=-1),np.linalg.norm(q['R']-n.eye['r'].astype(np.float32),axis=-1));return q
def mix(a,b,k): return a*(1-k[...,None])+np.array(b,np.float32)*k[...,None]
def skin(n,L,aov,size=1024,tone=(.36,.25,.19),blot=.12,vein=0.,sock=.0,sockr=.030,sockc=(.010,.007,.008),grime=0.,blood=None,crack=0.,lipc=(.24,.11,.10),nail=(.34,.24,.20),dark=None,wr=0.,extra=None,rough=.62,noface=False,toc_=None,brow=0,browc=(.02,.014,.010)):
    q=skinmaps(n,L,size,aov);R=q['R'];c=np.ones(R.shape,np.float32)*np.array(tone,np.float32)
    f1=fbm(R,9,4,1)-.5;f2=fbm(R,38,4,7)-.5;f3=fbm(R,190,3,3)-.5;po,_=worley(R,620,2)
    c*=(1+blot*2.2*f1+blot*1.6*f2+.10*f3)[...,None];c[...,0]*=1+.10*(fbm(R,22,3,11)-.5);c[...,1:]*=(1-.10*ss(.0,.25,fbm(R,14,3,21)-.45))[...,None]
    h=.5+.18*f3+.16*(po-.5)+.12*f2
    if vein:
        v=fbm(R+.02*(fbm(R,18,2,5)[...,None]),16,3,31,1);v=ss(.80,.93,v);c=mix(c,np.array(tone)*np.array([.45,.42,.55]),v*vein);h+=v*.12*vein
    if wr: w=fbm(R*np.array([1,2.6,1],np.float32),46,3,41,1);w=ss(.62,.95,w);c*=(1-.38*wr*w)[...,None];h-=.5*wr*w
    if not noface:
        c=mix(c,lipc,ss(.25,.8,q['lips'])*.8);c=mix(c,(.022,.006,.006),ss(.3,.7,q['inside-mouth']))
        if sock: d=q['de']+.012*f2+.010*f1;c=mix(c,sockc,(1-ss(sockr*.62,sockr*1.75,d))*sock)
    c=mix(c,nail,ss(.4,.8,q['fingernails'])*.8)
    r=np.full(h.shape,rough,np.float32)+.18*f2-.25*ss(.4,.8,q['fingernails'])
    if crack: a,b=worley(R+.012*fbm(R,40,3,9)[...,None],34,8);k=(1-ss(.0,.055,b-a))*ss(.40,.62,fbm(R,8,3,77));c=mix(c,(.06,.03,.03),k*crack);h-=.6*k*crack
    if brow:
        for k in'lr':
            e=n.eye[k];sg=1 if k=='l' else -1;x=(R[...,0]-e[0])*sg;y=R[...,1]-e[1]-.0205-.004*np.cos(np.clip((x-.004)/.024,-1,1)*1.6)+.0;b=ss(.0052,.0018,np.abs(y))*ss(.026,.017,np.abs(x-.003))*(R[...,2]>e[2]-.03);b=b*(.55+.9*(fbm(R*np.array([1,.25,1],np.float32),420,2,5)));c=mix(c,browc,np.clip(b*brow,0,1))
            d=np.linalg.norm(R-e.astype(np.float32),axis=-1);c=mix(c,(.05,.025,.02),ss(.4,.9,q['eyelids'])*.35*brow)
    if toc_ is not None: c=mix(c,(.012,.010,.009),toc_(q)*.93)
    if grime: g=ss(.42,.72,fbm(R,7,5,51)+.18*f2)*grime;c=mix(c,(.075,.06,.05),g*.85);r+=.1*g
    if dark is not None: k=dark(q);c=mix(c,(.018,.017,.019),k)
    if blood is not None: k=blood(q);c=mix(c,(.16,.012,.010),np.clip(k,0,1));r=r*(1-.45*np.clip(k,0,1))
    if extra: c,h,r=extra(q,c,h,r)
    c*=(.30+.70*np.clip(q['ao'],0,1)**1.1)[...,None];return np.clip(c,0,1),np.clip(h,0,1),np.clip(r,.08,1)
PAL={1:(.014,.015,.019),2:(.20,.20,.205),3:(.018,.018,.022),4:(.50,.44,.30),5:(.022,.020,.020),6:(.02,.02,.022),7:(.52,.46,.33),8:(.05,.012,.012),9:(.012,.012,.014)}
RGH={1:.88,2:.85,3:.6,4:.32,5:.35,6:.35,7:.32,8:.3,9:.28}
def clothtex(Ls,aos,size=1024,pal={},rg={},dirt=.12,stain=None,weave=1,pat=None,wear=.5):
    pal={**PAL,**pal};rg={**RGH,**rg};i=iter(aos)
    a,m=atlas(Ls,size,lambda L:np.c_[L.V,normals(L.V,L.F),next(i),L.at.get('pid',np.full(len(L.V),L.pid))]);P=a[...,:3];pid=np.round(a[...,7]).astype(int);A=a[...,6]
    c=np.zeros(P.shape,np.float32);r=np.full(P.shape[:2],.8,np.float32)
    for k in np.unique(pid):
        if k in pal: c[pid==k]=pal[k];r[pid==k]=rg.get(k,.85)
    f1=fbm(P,6,5,3);f2=fbm(P,34,4,8);f3=fbm(P,240,2,1)
    soft=np.isin(pid,[1,2,3,10,11,12])
    if pat: c=pat(P,pid,c)
    we=(np.sin(P[...,0]*2600+P[...,2]*2600)*.5+np.sin(P[...,1]*2600)*.5)
    h=.5+soft*(.10*we*weave+.22*(f3-.5)+.30*(f2-.5))+(~soft)*.15*(f3-.5)
    c*=(1+.35*(f2-.5)+soft*.25*(f3-.5)+.25*(f1-.5))[...,None]
    g=ss(.45,.75,f1+.25*(f2-.5))*dirt;c=mix(c,(.085,.070,.052),g*.8*soft);r+=.05*g
    if stain is not None: c,r=stain(P,pid,c,r)
    c*=(.25+.75*np.clip(A,0,1)**1.15)[...,None];return np.clip(c,0,1),np.clip(h,0,1),np.clip(r,.06,1)
def save(name,c,h,r,q=88):
    s=lambda x:np.clip(np.where(x<.0031308,x*12.92,1.055*np.maximum(x,1e-6)**(1/2.4)-.055)*255,0,255).astype(np.uint8)
    cv2.imwrite(f'tex/{name}_c.jpg',s(c)[...,::-1],[1,q]);hr=np.stack([np.zeros_like(h),r,h],-1);cv2.imwrite(f'tex/{name}_h.jpg',(hr*255).astype(np.uint8),[1,84])
def pack(n,name,parts,info={}):
    """parts: list (ten vat lieu, [Luoi]) -> file nhi phan nho cho web"""
    H={'ten':name,'xuong':[[b,-1 if PAR[b] is None else BI[PAR[b]],*[round(float(x),5) for x in n.P(b)]] for b in KEEP],'mat':[[round(float(x),5) for x in outframe(n,'head',n.eye[k][None])[0]] for k in'lr'],'luoi':[],**info};B=b'';tt=0
    for mat,Ls in parts:
        P=[];N=[];U=[];Wi=[];Ww=[];I=[];k=0
        for L in Ls:
            f,u=tris(L.F,L.UV);nr=getattr(L,'N',None);nr=normals(L.V,L.F) if nr is None else nr;key=np.c_[f.reshape(-1),np.round(u.reshape(-1,2)*16384).astype(np.int64)];q,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);vi=q[:,0]
            P.append(L.V[vi]);N.append(nr[vi]);U.append(u.reshape(-1,2)[ix]);i,w=top4(L.W);Wi.append(i[vi]);Ww.append(w[vi]);I.append(inv.reshape(-1)+k);k+=len(q)
        P,N,U,Wi,Ww,I=map(np.concatenate,(P,N,U,Wi,Ww,I));lo=P.min(0);sz=float((P.max(0)-lo).max()) or 1;w=np.round(Ww*255).astype(int);w[:,0]+=255-w.sum(1)
        big=len(P)>65535;bl=[np.c_[np.round((P-lo)/sz*65535),np.zeros(len(P))].astype('<u2'),np.c_[np.round(N*127),np.zeros(len(P))].astype(np.int8),np.round(np.clip(U,0,1)*65535).astype('<u2'),Wi.astype(np.uint8),w.astype(np.uint8),I.astype('<u4' if big else '<u2')]
        H['luoi'].append({'m':mat,'n':len(P),'i':len(I),'b':int(big),'lo':[round(float(x),5) for x in lo],'s':round(sz,5),'o':len(B)});tt+=len(I)//3
        for x in bl: B+=x.tobytes();B+=b'\0'*(-len(B)%4)
    h=json.dumps(H,separators=(',',':')).encode();h+=b' '*(-len(h)%4);open(f'glb/{name}.bin','wb').write(np.array([len(h)],'<u4').tobytes()+h+B);print(name,tt,'tris',(len(h)+len(B))//1024,'KB',flush=True)
def finish(n,name,cl0=[],hairs=[],eye=None,sk={},ct={},bodykeep=None,showbody=True,size=1024,csize=1024,aodist=.3,info={},hideby=None,noskin=False):
    cl=[L for L in cl0 if L.V[:,2].min()>-5]
    t=time.time();V=n.pose(n.R);parts=[];col=[(L.V,L.F) for L in cl]
    if showbody:
        k=hide(n,[L for L in cl if getattr(L,'part',0)] if hideby is None else hideby)
        if getattr(n,'chan',None):
            w=WT[:,[BI[a+c] for a in('upperleg01.','lowerleg01.') for c in'LR']].sum(1);k&=~((w[BQ].min(1)>.5)&(n.R[BQ][:,:,1].min(1)>n.J['foot.L'][1]+.10))
        if bodykeep is not None:k&=bodykeep
        b=Luoi(V,BQ[k],VT[BT[k]],WT,rest=n.R.copy());b.used();col.append((b.V,b.F));N=normals(b.V,b.F)
        if hasattr(n,'fixN'):
            g,m=n.fixN;uu=np.unique(BQ[k]);g=g[uu]@n.M['head'][:3,:3].T;mm=ss(.55,.95,m[uu])[:,None];b.N=N=nz(N*(1-mm)+g*mm)
        A=ao(b.V,N,col,24,aodist);c,h,r=skin(n,b,A,size,**{'toc_':getattr(n,'toc_',None),**sk});save(name+'_da',c,h,r);parts.append(('da',[b]))
    if cl:
        unwrap(cl);A=[ao(L.V,normals(L.V,L.F),col,20,aodist) for L in cl];c,h,r=clothtex(cl,A,csize,**ct);save(name+'_vai',c,h,r);parts.append(('vai',cl))
    if eye: parts.append(('mat',eye))
    if hairs: parts.append(('toc',hairs))
    pack(n,name,parts,info);print('  %.0fs'%(time.time()-t));n.col=col;return n

def hw(n,b='head'): return WT[:,BI[b]]
def khongmat(n,k=1.0):
    """xoa mat: keo ve mat ellipsoid nhan"""
    V=n.R;u=np.unique(BQ);e=n.eye['l'];top=V[u,1].max();h=V[u][(np.abs(V[u,1]-e[1])<.01)];zc=(h[:,2].max()+h[:,2].min())/2;rz=np.ptp(h[:,2])/2-.012;rx=np.abs(h[:,0]).max()-.012
    h2=V[u][(WT[u][:,BI['head']]+WT[u][:,BI['jaw']]>.6)];ch=h2[h2[:,2]>zc+.02][:,1].min();cy=e[1]-.012;ry=cy-ch+.006
    c=np.array([0,cy,zc]);d=V-c;z=d[:,2]
    ryy=np.where(d[:,1]>0,(top-cy)*1.04,ry*1.10);q=d/np.c_[np.full(len(V),rx*1.0),ryy,np.full(len(V),rz*.985)];t=c+d/np.linalg.norm(q,axis=1,keepdims=True)
    xl=ss(rx*1.02,rx*.80,np.abs(d[:,0]));m=ss(-.0,.035,z)*xl*ss(ch-.012,ch+.02,V[:,1])*np.clip((hw(n)+hw(n,'jaw'))*1.5,0,1)*k
    # hoi lom hoc mat, song mui mo ho
    im=MK['inside-mouth'];ii=np.zeros(len(V));uvv=VT[BT].reshape(-1,2);h_,w_=im.shape;val=im[np.clip(((1-uvv[:,1])*h_).astype(int),0,h_-1),np.clip((uvv[:,0]*w_).astype(int),0,w_-1)]/255.;np.maximum.at(ii,BQ.reshape(-1),val)
    lp=MK['lips'];val=lp[np.clip(((1-uvv[:,1])*lp.shape[0]).astype(int),0,lp.shape[0]-1),np.clip((uvv[:,0]*lp.shape[1]).astype(int),0,lp.shape[1]-1)]/255.;l2=np.zeros(len(V));np.maximum.at(l2,BQ.reshape(-1),val);inn=ss(.3,.6,ii)*(1-ss(.3,.7,l2))
    if k>=1: t=c+(t-c)*(1-.10*inn[:,None])
    n.R=V+(t-V)*m[:,None];g=nz((t-c)/np.c_[np.full(len(V),rx**2),ryy**2,np.full(len(V),rz**2)]);n.fixN=(g,m);return n
def mo(n,name,k):
    q=[name.replace('*',c) for c in('left','right')] if name.startswith(('eye-','eyebrows-')) else [name.replace('*',c) for c in 'lr'] if '*' in name else [name]
    for x in q:
        i,d=tgt('expression/units/asian/'+x if os.path.exists(T+'expression/units/asian/'+x+'.target') else x);n.R[i]+=d*k*.1
    return n
def ham(n,dy,dz=0.,wide=0.):
    """ha ham (keo dai mieng)"""
    w=np.clip(hw(n,'jaw')+hw(n)*0,0,1);V=n.R;n.R=V+np.c_[V[:,0]*wide*w,-dy*w,dz*w];return n
def mouthc(n):
    f=BQ[(MK['lips'][np.clip(((1-VT[BT][:,:,1])*MK['lips'].shape[0]).astype(int),0,MK['lips'].shape[0]-1),np.clip((VT[BT][:,:,0]*MK['lips'].shape[1]).astype(int),0,MK['lips'].shape[1]-1)]>120).all(1)];v=n.R[np.unique(f)];return v.mean(0),v.min(0),v.max(0)
def dung_thang(n,w=.06,arm=.16,fwd=.08,curl=14):
    for k,s in(('L',1),('R',-1)):
        n.aim('upperleg01.'+k,'lowerleg01.'+k,(w*s,-1,0));n.aim('lowerleg01.'+k,'foot.'+k,(w*.3*s,-1,-.03));n.arm(k,(arm*s,-1,-.02),(arm*.4*s,-1,fwd),curl=curl);n.palmto(k,(-s,0,-.1))
    return n.ground()
def ngoi(n,seat=.46,w=.10,knee=0.,hands='dui'):
    """ngoi ghe: hong cao = seat+"""
    for k,s in(('L',1),('R',-1)):
        n.aim('upperleg01.'+k,'lowerleg01.'+k,(w*s,-.03+knee,1));n.aim('lowerleg01.'+k,'foot.'+k,(w*.2*s,-1,.02))
        n.aim('foot.'+k,'toe1-1.'+k,(.12*s,-.42,1))
    v=n.pose(n.R);b=np.unique(BQ);g=b[(np.abs(v[b,0])<.17)&(v[b,2]<n.P('root')[2]+.10)&(v[b,1]>n.P('root')[1]-.25)];n.move([0,seat-v[g,1].min()+.0,0]);f=n.pose(n.R)[b,1].min()
    # chan cham san: gap/duoi cang chan
    for k,s in(('L',1),('R',-1)):
        kn=n.P('lowerleg01.'+k);ft=n.P('foot.'+k);h=(kn[1]-ft[1])+0;need=kn[1]-(ft[1]-f);c=np.clip(need/max(h,.01),-1,1)
        if f<0: a=math.acos(np.clip((h+f)/h,-1,1));n.aim('lowerleg01.'+k,'foot.'+k,(w*.2*s,-math.cos(a),math.sin(a)));n.aim('foot.'+k,'toe1-1.'+k,(.1*s,-.42,1))
    return n
def ik(n,k,tg,pole=(0,-1,0),leg=False):
    """tay/chan cham diem tg"""
    a,b,c=(('upperleg01.','lowerleg01.','foot.') if leg else('upperarm01.','lowerarm01.','wrist.'));a+=k;b+=k;c+=k;A=n.P(a);l1=np.linalg.norm(n.P(b)-A);l2=np.linalg.norm(n.P(c)-n.P(b));t=np.array(tg,float)-A;d=np.linalg.norm(t);d2=min(d,(l1+l2)*.999);u=t/d;p=np.array(pole,float);p=nz(p-u*(p@u));x=(l1*l1+d2*d2-l2*l2)/(2*d2);y=math.sqrt(max(0,l1*l1-x*x));K=A+u*x+p*y;n.aim(a,b,K-A);n.aim(b,c,A+u*d2-n.P(b));return n
def nguc(n,deg,ax=(1,0,0),bs=('spine05','spine04','spine03','spine02','spine01')):
    for b in bs:n.rot(b,ax,deg/len(bs))
    return n
