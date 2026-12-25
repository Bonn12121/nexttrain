"""Nha ga + toa tau: dung hinh va nuong anh sang bang Blender Cycles. y-up, met. Ray theo truc x; mep san z=0; san cho z>0."""
from nguoi import *
import time
OBJ={}
def add(m,V,Fq,uv=None):
    V=np.asarray(V,float);Fq=np.asarray(Fq);Fq=Fq if Fq.shape[1]==4 else np.c_[Fq,Fq[:,2]];OBJ.setdefault(m,[]).append((V,Fq,uv))
def box(m,c,s,skip='',T=None):
    c=np.array(c,float);s=np.array(s,float)/2;V=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)])*s+c
    f={'x-':[0,1,3,2],'x+':[4,6,7,5],'y-':[0,4,5,1],'y+':[2,3,7,6],'z-':[0,2,6,4],'z+':[1,5,7,3]};V=V if T is None else T(V);add(m,V,[q for k,q in f.items() if k not in skip.split()])
_rb={}
def rbox(m,c,s,r=.03,seg=3,T=None):
    k=(tuple(s),r,seg)
    if k not in _rb:
        bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);me=bpy.data.meshes.new('b');bm.to_mesh(me);bm.free();b=bpy.data.objects.new('b',me);bpy.context.collection.objects.link(b);b.scale=(s[0],s[2],s[1]);act(b);bpy.ops.object.transform_apply(scale=True);md=b.modifiers.new('v','BEVEL');md.width=r;md.segments=seg;md.limit_method='NONE';_rb[k]=fromb(b,True);bpy.data.objects.remove(b,do_unlink=True)
    v,f=_rb[k];v=v+np.array(c);add(m,v if T is None else T(v),f)
def cyl(m,P,R,n=10,T=None): v,f=tube(P,R,n);add(m,v if T is None else T(v),f)
def rr(x0,x1,y0,y1,r,n=5):
    o=[]
    for cx,cy,a in((x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180),(x1-r,y0+r,270)): o+=[(cx+r*math.cos(math.radians(a+90*i/n)),cy+r*math.sin(math.radians(a+90*i/n))) for i in range(n+1)]
    return np.array(o)
def hole(m,X,Y,win,z,r=.08,T=None,front=1,n=5):
    """tam phang X x Y co lo cua so bo tron"""
    i=rr(*win,r,n);k=len(i);c=np.array([(win[0]+win[1])/2,(win[2]+win[3])/2]);o=[]
    for j,p in enumerate(i):
        q=j//(n+1);t=(j%(n+1))/n;cn=[(X[1],Y[1]),(X[0],Y[1]),(X[0],Y[0]),(X[1],Y[0])][q];a=[(X[1],win[3]-r),(win[0]+r,Y[1]),(X[0],win[2]+r),(win[1]-r,Y[0])][q];b=[(win[1]-r,Y[1]),(X[0],win[3]-r),(win[0]+r,Y[0]),(X[1],win[2]+r)][q]
        a,b,cn=map(np.array,(a,b,cn));o.append(a+(cn-a)*min(1,2*t) if t<=.5 else cn+(b-cn)*(2*t-1))
    V=np.r_[np.c_[i,np.full(k,z)],np.c_[np.array(o),np.full(k,z)]];f=[[a,k+a,k+(a+1)%k,(a+1)%k] for a in range(k)];f=np.array(f);f=f if front>0 else f[:,::-1];add(m,V if T is None else T(V),f);return i
def ring(m,win,r,z0,z1,w,T=None,n=5):
    """gioang + thanh day cua lo"""
    a=rr(*win,r,n);b=rr(win[0]-w,win[1]+w,win[2]-w,win[3]+w,r+w,n);k=len(a);lv=[(b,z0),(b,z0+.010),(a,z0+.010),(a,z1-.010),(b,z1-.010),(b,z1)];V=np.concatenate([np.c_[p,np.full(k,z)] for p,z in lv]);f=np.array([[i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j] for i in range(5) for j in range(k)]);add(m,V if T is None else T(V),f)
def pane(m,win,z,r=.08,T=None,n=5):
    a=rr(*win,r,n);k=len(a);c=np.array([(win[0]+win[1])/2,(win[2]+win[3])/2]);V=np.r_[np.c_[a,np.full(k,z)],[[c[0],c[1],z]]];uv=np.array([[[*( (V[i,:2]-[win[0],win[2]])/[win[1]-win[0],win[3]-win[2]])] for i in(j,(j+1)%k,k,k)] for j in range(k)]);add(m,V if T is None else T(V),[[j,(j+1)%k,k,k] for j in range(k)],uv)
def quad(m,c,u,v,w,h,flipuv=False):
    c,u,v=np.array(c,float),nz(np.array(u,float)),nz(np.array(v,float));V=[c-u*w/2-v*h/2,c+u*w/2-v*h/2,c+u*w/2+v*h/2,c-u*w/2+v*h/2];add(m,V,[[0,1,2,3]],np.array([[[0,0],[1,0],[1,1],[0,1]]],float))
# ------------------------------------------------------------- NHA GA
LEN=34.;ZB=8.4;HC=3.9
def ga():
    X0,X1=-LEN,LEN
    box('san',(0,-.10,(ZB+.62)/2+.0),(2*LEN,.20,ZB-.62),'y- x- x+ z+')          # san (bat dau z=.62.. )
    box('vien',(0,-.10,.15),(2*LEN,.20,.42),'y- x- x+');box('gach_noi',(0,-.098,.49),(2*LEN,.204,.26),'y- x- x+ z- z+')
    box('betong',(0,-.72,.22),(2*LEN,1.04,.24),'y- x- x+ z+ y+')
    box('betong',(0,-1.30,-2.1),(2*LEN,.12,4.7),'y- x- x+ z- z+')
    for z in(-1.05,-2.50):
        P=[(-LEN-26,-1.09,z),(LEN+26,-1.09,z)];box('ray',(0,-1.045,z),(2*LEN+60,.05,.07),'x- x+');box('ray',(0,-1.12,z),(2*LEN+60,.12,.022),'x- x+ y- y+');box('ray',(0,-1.20,z),(2*LEN+60,.03,.14),'x- x+ y-')
    for i in range(int(2*LEN/.75)): box('go',(-LEN+.4+i*.75,-1.225,-1.78),(.24,.10,2.35),'y-')
    # tuong ben kia
    zf=-4.4
    box('gachB',(0,1.0,zf-.1),(2*LEN,4.4,.2),'x- x+ y- y+ z-');box('betong',(0,3.55,zf-.06),(2*LEN,.7,.30),'x- x+ z- y+')
    for i in range(-4,5): box('betong',(i*8.,1.0,zf+.10),(.5,4.5,.26),'y- y+ z-')
    # tuong sau
    box('gachA',(0,1.40,ZB+.1),(2*LEN,2.8,.2),'x- x+ y- y+ z+');box('gachB',(0,.16,ZB-.012),(2*LEN,.32,.03),'x- x+ y- z+');box('betong',(0,3.35,ZB+.08),(2*LEN,1.1,.3),'x- x+ y+ z+')
    # hai dau
    for s in(-1,1):
        x=s*LEN;box('gachA',(x+s*.1,1.95,ZB/2),(.2,3.9,ZB),'y- y+ z- z+ '+('x+' if s>0 else 'x-'))
        # mieng ham
        box('betong',(x+s*.25,3.42,-2.2),(.5,1.0,4.6),'z- z+ '+('x+' if s>0 else 'x-'));box('betong',(x+s*.25,.9,-4.25),(.5,4.4,.5),('x+' if s>0 else 'x-')+' z-');box('betong',(x+s*.25,.9,.06),(.5,4.4,.36),('x+' if s>0 else 'x-'))
    # tran + dam
    box('tran',(0,HC+.05,(ZB-4.4)/2),(2*LEN,.1,ZB+4.4),'x- x+ y+ z- z+')
    for i in range(-8,9): box('betong',(i*4.,HC-.17,(ZB-4.4)/2),(.34,.36,ZB+4.4),'y+ z- z+')
    box('betong',(0,HC-.22,3.6),(2*LEN,.46,.42),'x- x+ y+')
    # cot
    for i in range(-4,4):
        x=i*8.+4;rbox('gachA',(x,1.35,3.6),(.62,2.7,.62),.05,2);box('gachB',(x,.15,3.6),(.66,.3,.66),'y-');rbox('betong',(x,3.25,3.6),(.72,1.15,.72),.03,1)
        for q in(.34,-.34): box('khung',(x,1.86,3.6+q),(.56,.20,.02))
    # ong + khay cap
    for z,r,y in((7.7,.09,3.45),(7.45,.055,3.42),(7.27,.055,3.42),(-3.9,.08,3.2),(-3.7,.05,3.2)): cyl('ong',[(-LEN,y,z),(LEN,y,z)],r,12)
    for i in range(-16,17,2): box('khung',(i*2.+.6,3.6,7.5),(.05,.5,.7));box('khung',(i*2.+.6,3.35,-3.8),(.05,.5,.5))
    box('khung',(0,3.38,1.55),(2*LEN,.03,.24));box('khung',(0,3.43,1.43),(2*LEN,.1,.012));box('khung',(0,3.43,1.67),(2*LEN,.1,.012))
    rg=np.random.default_rng(2)
    for k in range(6): xs=np.linspace(-LEN,LEN,90);cyl('capden',[(x,3.41+.012*k%.03+.01*math.sin(x*3+k),1.47+.032*k+.01*math.sin(x*1.7+k*2)) for x in xs],.011,5)
    # den huynh quang
    global DEN;DEN=[]
    for z in(2.2,5.6):
        for i in range(-8,8):
            x=i*4.+2;y=HC-.40;box('khungden',(x,y+.05,z),(1.32,.06,.20));
            for q in(-.045,.045): cyl('den',[(x-.60,y-.0,z+q),(x+.60,y-.0,z+q)],.016,8)
            for q in(-.55,.55): cyl('khung',[(x+q,y+.06,z),(x+q,HC,z)],.008,5)
            DEN.append((x,y-.02,z,i))
    # den do khan cap
    global DO;DO=[]
    for x in(-26.,-12.,4.,20.):
        box('khung',(x,2.72,ZB-.05),(.24,.24,.08));v,f=ball((x,2.72,ZB-.12),.075,14,8,(1.2,1,.9));add('dendo',v,f);DO.append((x,2.72,ZB-.22))
    # ghe cho
    for x in(-20.,-8.,8.5,20.):
        for q in range(4):
            c=x-.84+.56*q;rbox('nhua',(c,.455,7.55),(.48,.045,.46),.02,3);rbox('nhua',(c,.72,7.80),(.48,.46,.04),.018,3)
        box('khung',(x,.40,7.62),(2.24,.05,.08))
        for q in(-.9,.9): box('khung',(x+q,.19,7.62),(.06,.38,.06));box('khung',(x+q,.02,7.60),(.09,.04,.50))
    # bien quang cao (khung + mat ang rieng)
    for i,x in enumerate((-29.,-14.5,-1.5,14.2,26.6)):
        rbox('khung',(x,1.62,ZB-.03),(1.36,1.86,.06),.012,1);quad('bia%d'%i,(x,1.62,ZB-.064),(-1,0,0),(0,1,0),1.20,1.70)
    for i,x in enumerate((-20.,-4.,12.,28.)):
        box('khung',(x,.95,zf+.04),(3.2,1.7,.08));quad('to%d'%i,(x,.95,zf+.085),(1,0,0),(0,1,0),3.0,1.5)
    # bien ten ga (tuong ben kia + treo)
    for x in(-12.,4.+.0,20.): box('khung',(x,2.28,zf+.05),(3.6,.52,.08));quad('tenga',(x,2.28,zf+.095),(1,0,0),(0,1,0),3.5,.44)
    for x in(-16.,0.,16.):
        box('khung',(x,2.86,2.9),(3.0,.44,.12))
        for q in(-1.3,1.3): cyl('khung',[(x+q,3.0,2.9),(x+q,HC,2.9)],.014,6)
        quad('tenga',(x,2.86,2.835),(-1,0,0),(0,1,0),2.9,.38);quad('tenga',(x,2.86,2.965),(1,0,0),(0,1,0),2.9,.38)
    # dong ho treo
    cyl('khung',[(6.2,HC,2.9),(6.2,3.05,2.9)],.02,8);v,f=lathe([(.0001,.07),(.235,.07),(.26,.05),(.26,-.05),(.235,-.07),(.0001,-.07)],32);v=np.c_[v[:,0],v[:,2],-v[:,1]];add('khung',v+[6.2,2.82,2.9],f[:, ::1])
    # loa
    global LOA;LOA=[]
    for x in(-22.,-10.,2.,14.,26.):
        for z,s in((3.22,-1),):
            c=np.array([x,2.98,z]);v,f=lathe([(.030,.0),(.04,.06),(.055,.12),(.09,.18),(.15,.225),(.155,.235),(.145,.232),(.085,.185),(.045,.12),(.0001,.07)],22);v=np.c_[v[:,0],v[:,2]*.75,-v[:,1]];add('loa',v+c,f);v,f=lathe([(.0001,-.10),(.06,-.10),(.065,-.08),(.065,.02),(.0001,.03)],16);v=np.c_[v[:,0],v[:,2],-v[:,1]];add('loa',v+c,f);box('khung',c+[0,.12,.05],(.03,.24,.03));LOA.append(list(c))
    # thung rac, tu dien, may ban ve
    for x in(-12.6,12.4): v,f=lathe([(.0001,.02),(.19,.02),(.20,.0),(.21,.72),(.225,.74),(.225,.80),(.13,.86),(.12,.80),(.0001,.80)],22);add('sonxanh',v+[x,0,7.9],f)
    for x in(-24.,24.): rbox('sonxam',(x,.95,ZB-.16),(.9,1.9,.32),.015,2);box('khung',(x+.38,.95,ZB-.33),(.03,.22,.03));quad('bdien',(x-.05,1.45,ZB-.325),(-1,0,0),(0,1,0),.24,.24)
    # cau thang bi khoa cua cuon (giua tuong sau)
    x=-4.6+0;rbox('khung',(31.0,1.30,ZB-.02),(1.6,2.62,.10),.01,1);box('cuathoat',(31.0,1.24,ZB-.08),(1.24,2.36,.05));box('khung',(30.52,1.1,ZB-.14),(.05,.05,.12));box('khung',(30.52,1.1,ZB-.19),(.30,.035,.03));rbox('khung',(31.,2.82,ZB-.10),(1.0,.30,.12),.02,2);quad('loira',(31.,2.82,ZB-.165),(-1,0,0),(0,1,0),.94,.25)
    for i in range(42): cyl('cuon',[(-33.0+.0,.06+i*.066,2.6),(-33.0,.06+i*.066,6.6)],.030,6)
    box('khung',(-33.0,2.95,4.6),(.32,.42,4.3));box('khung',(-33.,1.4,2.5),(.2,2.9,.12));box('khung',(-33.,1.4,6.7),(.2,2.9,.12));box('gachA',(-33.5,1.95,1.3),(1.0,3.9,2.3),'x- y- y+ z-');box('gachA',(-33.5,1.95,7.6),(1.0,3.9,1.7),'x- y- y+ z+');box('betong',(-33.5,3.55,4.6),(1.0,.8,4.5),'x- y+ z- z+')
def ham():
    """ham: 1 dot 8m lap lai"""
    a=np.linspace(-.28,math.pi+.28,26);r=2.55;c=np.array([-1.78,.85]);P=np.array([[c[0]+r*math.cos(t),c[1]+r*1.02*math.sin(t)] for t in a]);n=len(P)
    for k in range(8):
        V=np.r_[np.c_[np.full(n,k*1.),P[:,1],P[:,0]],np.c_[np.full(n,k+1.),P[:,1],P[:,0]]];add('betong2',V,[[i,i+1,n+i+1,n+i] for i in range(n-1)])
    q=c+(P-c)*.955;V=np.concatenate([np.c_[np.full(n,x),p[:,1],p[:,0]] for x,p in((.0,P),(.0,q),(.34,q),(.34,P))]);add('betong2',V,[[j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i] for j in range(3) for i in range(n-1)])
    box('betong2',(4,-1.32,-1.78),(8,.14,4.6),'x- x+ y- z- z+');box('betong2',(4,-.85,.35),(8,.9,.55),'x- x+ y-')
    for i in range(10): box('go2',(.4+i*.8,-1.225,-1.78),(.24,.10,2.35),'y-')
    for y,z,rr_ in((1.4,.50,.035),(1.6,.48,.035),(1.8,.43,.025),(2.4,-3.72,.05)): cyl('ong2',[(0,y,z),(8,y,z)],rr_,7)
    box('khung2',(4,2.45,.05),(.5,.10,.10));cyl('den2',[(3.8,2.38,.0),(4.2,2.38,.0)],.02,7)
# ------------------------------------------------------------- TOA TAU
CL=18.0;ZW=1.42;DX=(-6.6,-2.2,2.2,6.6);DW=.70;HT=2.18
def ltum(v): v=np.array(v,float);k=np.clip((v[:,1]-1.0)/1.3,0,1.2);v[:,2]*=1-.045*k**2;return v
def toa():
    T=ltum;out=lambda v:T(v)
    box('i_san',(0,-.02,0),(CL,.04,2*ZW),'x- x+ y- z- z+')
    bays=[];e=[-CL/2]+[x for d in DX for x in(d-DW,d+DW)]+[CL/2]
    for i in range(0,len(e),2): bays.append((e[i],e[i+1]))
    zi,zo=ZW-.05,ZW+.055
    for s in(1,-1):
        Ts=(lambda v,s=s:T(np.c_[v[:,0]*s,v[:,1],v[:,2]*s]))
        for a,b in bays:
            w=b-a;W=[(a+.18,(a+b)/2-.05),((a+b)/2+.05,b-.18)] if w>2.5 else [(a+.42,b-.30) if a<0 else (a+.30,b-.42)]
            xs=[a]+[(W[i][1]+W[i+1][0])/2 for i in range(len(W)-1)]+[b]
            for i,(p,q) in enumerate(W):
                win=(p,q,.92,1.72);hole('i_thanh',(xs[i],xs[i+1]),(.80,1.90),win,zi,.11,Ts,-1);hole('o_thep',(xs[i],xs[i+1]),(.80,2.02),win,zo,.11,Ts,1);ring('i_gioang',win,.11,zi-.012,zo+.008,.028,Ts);pane('kinh',win,ZW,.11,Ts)
                box('i_crom',((p+q)/2,1.50,zi-.004),(q-p,.022,.02),T=Ts)
            # duoi cua so
            v=np.array([[a,0,zi],[b,0,zi],[b,.80,zi],[a,.80,zi]]);add('i_thanh',Ts(v),[[3,2,1,0]]);
            pr=[(-.16,zo-.02),(-.12,zo)];y=0.02
            for k in range(11): pr+=[(y,zo),(y+.012,zo+.010),(y+.036,zo+.010),(y+.048,zo)];y+=.066
            pr+=[(.80,zo)];m=len(pr);V=np.array([[a,y_,z_] for y_,z_ in pr]+[[b,y_,z_] for y_,z_ in pr]);add('o_thep',Ts(V),[[j,m+j,m+j+1,j+1] for j in range(m-1)])
            # ghe dai xanh
            if w>2.5:
                n=5;ww=(w-.10)/n
                for j in range(n):
                    c=a+.05+ww*(j+.5);rbox('i_ghe',(c,.415,zi-.29),(ww-.008,.095,.50),.035,3,Ts);v0=(c,.70,zi-.075);rbox('i_ghe',v0,(ww-.008,.42,.085),.035,3,Ts)
                box('i_crom',((a+b)/2,.36,zi-.53),(w-.08,.035,.025),T=Ts);box('i_toi',((a+b)/2,.35,zi-.28),(w-.1,.02,.48),T=Ts)
                for q in(a+.04,b-.04):
                    cyl('i_crom',[(q,.36,zi-.02),(q,.36,zi-.50),(q,.44,zi-.535),(q,.95,zi-.535),(q,1.02,zi-.50),(q,1.02,zi-.02)],.016,8,Ts);cyl('i_crom',[(q,1.0,zi-.52),(q,HT-.02,zi-.42)],.016,8,Ts);v=np.array([[q,.42,zi-.50],[q,.42,zi-.02],[q,.98,zi-.02],[q,.98,zi-.50]]);add('i_thanh',Ts(v),[[0,1,2,3]]);add('i_thanh',Ts(v),[[3,2,1,0]])
        # tren cua
        for d in DX: v=np.array([[d-DW,1.95,zi],[d+DW,1.95,zi],[d+DW,1.905,zi],[d-DW,1.905,zi]]);
        # nep tran + bang quang cao
        pr=[(1.90,zi),(1.915,zi-.02),(2.10,zi-.17),(2.15,zi-.30),(HT,zi-.42)]
        for y0 in(0,):
            m=len(pr);V=np.array([[-CL/2,y,z] for y,z in pr]+[[CL/2,y,z] for y,z in pr]);add('i_tran',Ts(V),[[j,j+1,m+j+1,m+j] for j in range(m-1)])
        for k,x in enumerate(np.arange(-7.9,8.,1.32)):
            c=np.array([x,2.0,zi-.095]);u=np.array([-1.,0,0]);vv=nz(np.array([0,.185,-.15]));cc=T(np.array([c]))[0]+np.array([0,0,-.006]);cc=cc*[s,1,s] if s<0 else cc
            quad('i_qc%d'%(k%4),(cc[0],cc[1],cc[2]),u*s,vv*[1,1,s],1.20,.20)
        # khung cua ra vao
        for d in DX:
            for q in(d-DW,d+DW): box('i_thanh',(q,.95,ZW),(.05,1.92,.115),T=Ts)
            box('i_thanh',(d,1.92,ZW),(1.45,.05,.115),T=Ts);box('i_crom',(d,.004,ZW-.02),(1.40,.012,.12),T=Ts);v=np.array([[d-DW,1.94,zo],[d+DW,1.94,zo],[d+DW,2.02,zo],[d-DW,2.02,zo]]);add('o_thep',Ts(v),[[0,1,2,3]])
            v=np.array([[d-DW,-.16,zo-.02],[d+DW,-.16,zo-.02],[d+DW,.0,zo],[d-DW,.0,zo]]);add('o_thep',Ts(v),[[0,1,2,3]]);box('i_son',(d,2.06,zi-.10),(.50,.05,.03),T=Ts)
        # mai ngoai
        pr=[(2.02,zo),(2.05,zo+.012),(2.07,zo),(2.25,zo-.06),(2.40,zo-.22),(2.50,zo-.55),(2.55,0)];m=len(pr);V=np.array([[-CL/2,y,z] for y,z in pr]+[[CL/2,y,z] for y,z in pr]);add('o_mai',Ts(V),[[j,m+j,m+j+1,j+1] for j in range(m-1)])
        # gam
        box('o_gam',(0,-.42,ZW-.25),(CL-1,.50,.06),T=Ts)
        # thanh vin doc tran + quai
        cyl('i_crom',[(-CL/2+.5,1.92,.72),(CL/2-.5,1.92,.72)],.014,8,Ts)
        for x in np.arange(-8.2,8.3,.42):
            if min(abs(x-d) for d in DX)<.62: continue
            box('i_day',(x,1.82,.72),(.026,.20,.006),T=Ts);a=np.linspace(0,2*math.pi,13);cyl('i_quai',[(x,1.665+.052*math.cos(t),.72+.052*math.sin(t)) for t in a],.0075,5,Ts)
    # tran giua + mang den
    box('i_tran',(0,HT+.02,0),(CL,.04,1.72),'x- x+ y+ z- z+')
    global DT;DT=[]
    for z in(-.50,.50):
        for i in range(9): x=-8.+i*2.;rbox('i_den',(x,HT-.018,z),(1.78,.05,.17),.02,2);box('i_crom',(x-1.,HT-.014,z),(.12,.05,.20));DT.append((x,HT-.06,z))
    for i in range(6): x=-7.5+i*3.;box('i_luoi',(x,HT-.005,0),(1.5,.02,.42))
    # cot giua
    for x in(-4.4,0,4.4): cyl('i_crom',[(x,0,0),(x,HT,0)],.0175,10);v,f=lathe([(.05,0),(.05,.01),(.022,.035)],12,(x,0,0));add('i_crom',v,f)
    # vach dau toa co cua thong
    for s in(1,-1):
        Te=(lambda v,s=s:np.c_[(CL/2-.03)*s+0*v[:,0]+(v[:,2])*s*-1,v[:,1],v[:,0]*s*1.])
        for a,b in((-1.40,-.42),(.42,1.40)): hole('i_thanh',(a,b),(0,HT+.02),(a+.22,b-.18,1.0,1.68),0,.09,Te,1);ring('i_gioang',(a+.22,b-.18,1.0,1.68),.09,-.03,.012,.024,Te);pane('kinh',(a+.22,b-.18,1.0,1.68),-.01,.09,Te)
        v=np.array([[-.42,2.0,0],[.42,2.0,0],[.42,HT+.02,0],[-.42,HT+.02,0]]);add('i_thanh',Te(v),[[0,1,2,3]])
        for q in(-.42,.42): box('i_crom',((CL/2-.03)*s,1.0,q),(.10,2.0,.03))
        # ong noi xep
        pr=[];
        for k in range(8):
            x=CL/2+.0+k*.05;r=.0 if k%2 else .05;pr.append((x,r))
        R0=np.array([[-.50,-.02],[.50,-.02],[.50,2.06],[-.50,2.06]]);V=[]
        for x,r in pr: V+=[[x*s,y+(r if y>1 else -r*0),z+math.copysign(r,z)] for z,y in R0]
        f=[]
        for k in range(7):
            for j in range(4): f.append([k*4+j,k*4+(j+1)%4,(k+1)*4+(j+1)%4,(k+1)*4+j])
        add('i_toi',V,f)
        # mat ngoai dau toa
        for a,b in((-1.36,-.50),(.50,1.36)): v=np.array([[a,-.16,0],[b,-.16,0],[b,2.2,0],[a,2.2,0]]);add('o_gam',np.c_[np.full(4,(CL/2)*s),v[:,1],v[:,0]],[[0,1,2,3] if s<0 else [3,2,1,0]])
def cua():
    """1 canh cua (rong .70) goc o giua mep trong; ve tai z=0 mat trong -z"""
    W=(.14,.56,.90,1.66);T=lambda v:v
    hole('c_thep',(0,.70),(.015,1.90),W,.018,.08,None,1);hole('c_trong',(0,.70),(.015,1.90),W,-.018,.08,None,-1);ring('c_gioang',W,.08,-.026,.026,.024);pane('c_kinh',W,0,.08);box('c_gioang',(.006,.95,0),(.024,1.88,.05));box('c_thep',(.69,.95,0),(.02,1.88,.034))
def dau():
    """mat truoc dau tau: x=0 la mep toa, nhin ra +x"""
    n=22;pr=lambda z:.62-.30*abs(z/1.47)**3.2
    def T(v): v=np.array(v,float);z=v[:,0];y=v[:,1];zz=z*(1-.045*np.clip((y-1)/1.3,0,1.2)**2);return np.c_[pr(z)+v[:,2]-.16*np.clip((y-.95)/1.5,0,1)**1.6,y,-zz]
    def sub(m,X,Y,win,r=.10,k=8):
        hole(m,X,Y,win,0,r,T,1,8)
    Y=(.90,1.98);wins=[((-1.47,-.46),(-1.30,-.56,1.02,1.86)),((-.46,.46),(-.34,.34,.80+.22,1.86)),((.46,1.47),(.56,1.30,1.02,1.86))]
    for X,w in wins: sub('d_thep',X,Y,w);ring('d_gioang',w,.10,-.05,.012,.035,T,8);pane('d_kinh',w,-.02,.10,T,8)
    def grid(m,X,Yy,nx=18,ny=4,off=0):
        xs=np.linspace(*X,nx);ys=np.linspace(*Yy,ny);V=np.array([[x,y,off] for y in ys for x in xs]);add(m,T(V),[[j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i] for j in range(ny-1) for i in range(nx-1)])
    grid('d_thep',(-1.47,1.47),(-.16,.90));grid('d_son',(-1.47,1.47),(.52,.74),18,2,.006);grid('d_thep',(-1.47,1.47),(1.98,2.40),18,5);grid('d_led',(-.62,.62),(2.05,2.27),12,2,.02);
    for x0,x1,y0,y1 in((-.66,.66,2.02,2.05),(-.66,.66,2.27,2.30)): grid('d_gioang',(x0,x1),(y0,y1),12,2,.022)
    # vat mep noi vao than + mai
    zs=np.linspace(-1.475,1.475,18);
    for y0,y1 in((-.16,.9),(.9,2.05)):
        for s in(1,-1):
            a=T(np.array([[s*1.47,y0,0],[s*1.47,y1,0]]));V=np.r_[a,[[-.0,y1,a[1][2]],[-.0,y0,a[0][2]]]];add('d_thep',V,[[0,1,2,3] if s<0 else [3,2,1,0]])
    top=T(np.array([[z,2.40,0] for z in zs]));bk=np.array([[0,2.55-.30*abs(z/1.47)**3,-z*.955] for z in zs]);k=len(zs);add('d_mai',np.r_[top,bk],[[i,i+1,k+i+1,k+i] for i in range(k-1)])
    for z in(-1.02,1.02):
        for dz,m in((.0,'d_den'),(.19*np.sign(z),'d_dendo')):
            c=T(np.array([[z+dz*1,.36,.02]]))[0];rr_=.105 if m=='d_den' else .06;v,f=lathe([(.0001,.035),(rr_*.6,.03),(rr_,.01),(rr_,-.03)],22);v=np.c_[v[:,1],v[:,0],v[:,2]];add(m,v+c,f);v,f=lathe([(rr_,.02),(rr_+.02,.02),(rr_+.024,-.03)],22);v=np.c_[v[:,1],v[:,0],v[:,2]];add('d_gioang',v+c,f)
    rbox('d_gam',(.55,-.55,0),(.7,.30,.32),.03,2);box('d_gam',(.30,-.45,0),(.5,.5,2.5));cyl('d_crom',[(.68,.95,-1.36),(.70,1.3,-1.36)],.012,6)
    for z in(-.40,.40): cyl('d_crom',[T(np.array([[z,1.0,.05]]))[0],T(np.array([[z,1.75,.05]]))[0]],.012,6)
# ------------------------------------------------------------- nuong
MATC={'san':(.20,.19,.175),'vien':(.33,.32,.30),'gach_noi':(.42,.30,.05),'betong':(.22,.21,.20),'betong2':(.16,.155,.15),'ray':(.15,.12,.10),'go':(.07,.055,.045),'gachA':(.42,.41,.36),'gachB':(.10,.17,.155),'tran':(.26,.25,.235),'khung':(.09,.09,.09),'ong':(.17,.10,.07),'nhua':(.30,.12,.04),'i_san':(.10,.10,.105),'i_thanh':(.42,.41,.37),'i_ghe':(.018,.032,.085),'i_crom':(.5,.5,.5),'i_tran':(.55,.54,.50),'i_toi':(.02,.02,.02),'i_gioang':(.03,.03,.03)}
def build(mats,angle=35):
    o={}
    for m in mats:
        V=[];Fa=[];U=[];k=0
        for v,f,uv in OBJ[m]:
            V.append(v);Fa.append(f+k);k+=len(v)
            if uv is None:
                a=v[f];n=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])+np.cross(a[:,2]-a[:,0],a[:,3]-a[:,0]);ax=np.abs(n).argmax(1);u=np.where((ax==0)[:,None],a[:,:,2],a[:,:,0]);w=np.where((ax==1)[:,None],a[:,:,2],a[:,:,1]);uv=np.stack([u,w],-1)
            U.append(uv)
        V=np.concatenate(V);Fa=np.concatenate(Fa);U=np.concatenate(U);me=bpy.data.meshes.new(m);fl=[];ul=[]
        for q,u in zip(Fa.tolist(),U):
            if q[2]==q[3]: q=q[:3];u=u[:3]
            if len(set(q))<3: continue
            fl.append(q);ul.append(u)
        me.from_pydata(b2(V).tolist(),[],fl);l=me.uv_layers.new(name='uv');l2=me.uv_layers.new(name='lm');l.data.foreach_set('uv',np.concatenate(ul).ravel().astype(np.float32));me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(angle));ob=bpy.data.objects.new(m,me);bpy.context.collection.objects.link(ob);o[m]=ob
    return o
def lmuv(obs,margin=.0015):
    bpy.ops.object.select_all(action='DESELECT')
    for q in obs: q.select_set(True);q.data.uv_layers.active=q.data.uv_layers['lm']
    bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=margin,area_weight=0,scale_to_bounds=False);bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(margin=margin,rotate=True);bpy.ops.object.mode_set(mode='OBJECT')
def matbake(ob,img,emit=None):
    m=bpy.data.materials.new(ob.name);m.use_nodes=True;nt=m.node_tree;b=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0];b.inputs['Base Color'].default_value=(*MATC.get(ob.name,(.2,.2,.2)),1);b.inputs['Roughness'].default_value=.8
    t=nt.nodes.new('ShaderNodeTexImage');t.image=img;nt.nodes.active=t;t.select=True;ob.data.materials.clear();ob.data.materials.append(m)
def bake(obs,lights,name,size,samples,MAX,off=()):
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=samples;sc.cycles.max_bounces=6;sc.cycles.diffuse_bounces=5;sc.cycles.use_denoising=False;sc.cycles.sample_clamp_indirect=4;sc.world=sc.world or bpy.data.worlds.new('w');sc.world.color=(0,0,0)
    if sc.world.use_nodes or 1: sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[1].default_value=0
    img=bpy.data.images.new(name,size,size,float_buffer=True)
    for q in obs: matbake(q,img)
    ls=[]
    for (p,sz,pw,rot) in lights:
        l=bpy.data.lights.new('l','AREA');l.shape='RECTANGLE';l.size=sz[0];l.size_y=sz[1];l.energy=pw;o=bpy.data.objects.new('l',l);o.location=(p[0],-p[2],p[1]);o.rotation_euler=rot;bpy.context.collection.objects.link(o);ls.append(o)
    bpy.ops.object.select_all(action='DESELECT')
    for q in obs: q.select_set(True);q.data.uv_layers.active=q.data.uv_layers['lm']
    bpy.context.view_layer.objects.active=obs[0];t=time.time();bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=6,use_clear=True)
    a=np.zeros(size*size*4,np.float32);img.pixels.foreach_get(a);a=a.reshape(size,size,4)[::-1,:,:3].copy();print(name,'%.0fs'%(time.time()-t),'max',np.percentile(a,[50,95,99.5]))
    g=np.log1p(a*8);g=cv2.bilateralFilter(g,7,.18,3);g=cv2.bilateralFilter(g,5,.10,2);a=np.expm1(g)/8
    np.save(f'tex/{name}.npy',a.astype(np.float16));e=np.clip(a/MAX,0,1);e=np.where(e<.0031308,e*12.92,1.055*np.maximum(e,1e-6)**(1/2.4)-.055);cv2.imwrite(f'tex/{name}.jpg',(e[...,::-1]*255+np.random.default_rng(0).random(e.shape)*.8).astype(np.uint8),[1,92])
    for o in ls: bpy.data.objects.remove(o,do_unlink=True)
def out(name,obs,info={}):
    H={'luoi':[],**info};B=b'';tt=0
    for ob in obs:
        me=ob.data;me.calc_loop_triangles();n=len(me.loops);co=np.zeros(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=b2i(co.reshape(-1,3));vi=np.zeros(n,np.int32);me.loops.foreach_get('vertex_index',vi);cn=np.zeros(n*3,np.float32);me.corner_normals.foreach_get('vector',cn);cn=b2i(cn.reshape(-1,3));u=np.zeros(n*2,np.float32);me.uv_layers['uv'].data.foreach_get('uv',u);l=np.zeros(n*2,np.float32);me.uv_layers['lm'].data.foreach_get('uv',l);u=u.reshape(-1,2);l=l.reshape(-1,2);t=np.zeros(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('loops',t)
        key=np.c_[np.round(co[vi]*2000),np.round(cn*60),np.round(u*1000),np.round(l*16384)].astype(np.int64);q,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.reshape(-1);P=co[vi][ix];I=inv[t];big=len(P)>65535
        bl=[P.astype('<f4'),np.c_[np.round(cn[ix]*127),np.zeros(len(P))].astype(np.int8),u[ix].astype('<f4'),np.round(np.clip(l[ix],0,1)*65535).astype('<u2'),I.astype('<u4' if big else '<u2')];H['luoi'].append({'m':ob.name,'n':len(P),'i':len(I),'b':int(big),'o':len(B)});tt+=len(I)//3
        for x in bl: B+=x.tobytes();B+=b'\0'*(-len(B)%4)
    h=json.dumps(H,separators=(',',':')).encode();h+=b' '*(-len(h)%4);open(f'glb/{name}.bin','wb').write(np.array([len(h)],'<u4').tobytes()+h+B);print(name,tt,'tris',(len(h)+len(B))//1024,'KB')
if __name__=='__main__':
    clear();ps=set(sys.argv[1:]);S=int(os.environ.get('S','48'));dn=(0,0,0)
    if 'ga' in ps:
        ga();o=build(list(OBJ));L=[q for m,q in o.items()];lmuv(L);SZ=int(os.environ.get('Z','1536'))
        A=[((x,y-.03,z),(1.2,.16),34,dn) for x,y,z,i in DEN];Bz=[((x,y-.03,z),(1.2,.16),46,dn) for x,y,z,i in DEN if (i%4==1 and z<4) or (i%8==3 and z>4)]
        Cc=[((x,y,z-.12),(.9,.5),60,(-math.pi/2*.72,0,0)) for x,y,z in DO]
        out('ga',L,dict(den=[d[:3] for d in DEN],do=DO,loa=LOA))
        if 'c' not in ps: bake(L,A,'lm_a',SZ,S,1.);bake(L,Bz,'lm_b',SZ,S,1.)
        bake(L,Cc,'lm_c',SZ,S*2,1.)
    if 'tau' in ps:
        OBJ.clear();toa();o=build(list(OBJ));I=[q for m,q in o.items() if m[:2]=='i_'];E_=[q for m,q in o.items() if m[:2]!='i_'];lmuv(I);
        for q in E_: lmuv([q])
        out('toa',I+E_,dict(den=DT))
        for q in E_: 
            if q.name!='kinh': q.hide_render=False
            else: q.hide_render=True
        for q in E_: matbake(q,None) if 0 else None
        if 'k' not in ps: bake(I,[((x,y-.02,z),(1.7,.15),13,dn) for x,y,z in DT],'lm_t',int(os.environ.get('Z','1024')),S*2,4.)
        for f_,nm in((cua,'cua'),(dau,'dau'),(ham,'ham')):
            for q in list(bpy.data.objects): bpy.data.objects.remove(q,do_unlink=True)
            OBJ.clear();f_();o=build(list(OBJ));
            for q in o.values(): lmuv([q])
            out(nm,list(o.values()))
