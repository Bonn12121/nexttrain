"""Khung nguoi: luoi MakeHuman (CC0) + nan hinh + tao dang + may do + vai Blender. Toa do y-up, met, mat huong +z."""
import numpy as np, json, os, glob, ctypes, sys, math
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
import cv2
D='/home/claude/src/mh/makehuman/data/'; T=D+'targets/'
C=ctypes.CDLL('/home/claude/w/c.so'); fp=ctypes.POINTER(ctypes.c_float); up=ctypes.POINTER(ctypes.c_uint8)
def F(a): return a.ctypes.data_as(fp)
def fbm(p,f,o=4,s=0,ridged=0):
    p=np.ascontiguousarray(p,np.float32);r=np.zeros(p.shape[:-1],np.float32);C.fbm(F(p),ctypes.c_long(r.size),ctypes.c_float(f),o,s,ridged,F(r));return r
def worley(p,f,s=0):
    p=np.ascontiguousarray(p,np.float32);a=np.zeros(p.shape[:-1],np.float32);b=a.copy();C.worley(F(p),ctypes.c_long(a.size),ctypes.c_float(f),s,F(a),F(b));return a,b
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def nz(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def load():
    V=[];VT=[];G={};g=None
    for l in open(D+'3dobjs/base.obj'):
        if l[:2]=='v ':V.append([float(x) for x in l.split()[1:4]])
        elif l[:3]=='vt ':VT.append([float(x) for x in l.split()[1:3]])
        elif l[:2]=='g ':g=l.split()[1]
        elif l[:2]=='f ':G.setdefault(g,[]).append([[int(y) if y else 1 for y in x.split('/')[:2]] for x in l.split()[1:]])
    return np.array(V),np.array(VT),G
V0,VT,G0=load()
def faces(g):
    f=[[c[0]-1 for c in q] for q in G0[g]];t=[[(c[1]-1 if len(c)>1 else 0) for c in q] for q in G0[g]]
    f=[q if len(q)==4 else q+[q[-1]] for q in f];t=[q if len(q)==4 else q+[q[-1]] for q in t];return np.array(f),np.array(t)
SK=json.load(open(D+'rigs/default.mhskel'));W0=json.load(open(D+'rigs/default_weights.mhw'))['weights']
KEEP=['root']+['spine0%d'%i for i in(5,4,3,2,1)]+['neck01','neck02','neck03','head','jaw']
for s in'LR':
    KEEP+=[b+'.'+s for b in['clavicle','upperarm01','lowerarm01','wrist']+['finger%d-%d'%(i,j) for i in range(1,6) for j in(1,2,3)]+['upperleg01','lowerleg01','foot','toe1-1']]
def anc(b):
    while b not in KEEP:
        if b and b.startswith('toe') and b[-2:] in('.L','.R'): return 'toe1-1'+b[-2:]
        b=SK['bones'][b]['parent'] or 'root'
    return b
PAR={b:(anc(SK['bones'][b]['parent']) if SK['bones'][b]['parent'] else None) for b in KEEP}
BI={b:i for i,b in enumerate(KEEP)}
WT=np.zeros((len(V0),len(KEEP)),np.float32)
for b,l in W0.items():
    j=BI[anc(b)]
    for i,w in l: WT[i,j]+=w
s=WT.sum(1);WT[s<1e-6,0]=1;WT/=WT.sum(1,keepdims=True)
_tc={}
def tgt(n):
    if n not in _tc:
        p=T+n+'.target'
        if not os.path.exists(p):
            c=glob.glob(T+'**/'+n+'.target',recursive=True)
            if not c: raise KeyError(n)
            p=c[0]
        a=[l.split() for l in open(p) if l.strip() and l[0]!='#'];_tc[n]=(np.array([int(x[0]) for x in a],int),np.array([[float(y) for y in x[1:4]] for x in a]).reshape(-1,3))
    return _tc[n]
class Nguoi:
    def __init__(s,sex='male',age='young',muscle='average',weight='average',race='asian',old=0,height=0,ideal=0,mods={}):
        V=V0.copy()
        def ad(n,k):
            i,d=tgt(n);V[i]+=d*k
        for ag,k in((age,1-old),('old',old)):
            if k:
                ad(f'macrodetails/{race}-{sex}-{ag}',k);ad(f'macrodetails/universal-{sex}-{ag}-{muscle}muscle-{weight}weight',k)
                if height: ad(f'macrodetails/height/{sex}-{ag}-{muscle}muscle-{weight}weight-{"max" if height>0 else "min"}height',abs(height)*k)
                if ideal: ad(f'macrodetails/proportions/{sex}-{ag}-{muscle}muscle-{weight}weight-{"ideal" if ideal>0 else "uncommon"}proportions',abs(ideal)*k)
        mods={'mouth/mouth-lowerlip-volume-decr':.8,'mouth/mouth-upperlip-volume-decr':.6,**mods}
        for n,k in mods.items():
            for q in ([n.replace('*',c) for c in(('l','r') if n.startswith('*') or '/*' in n else ('left','right'))] if '*' in n else [n]):
                if 'expression/' in q: q=q.replace('expression/','expression/units/asian/')
                ad(q,k)
        V*=.1;b=faces('body')[0];V[:,1]-=V[np.unique(b),1].min()
        s.R=V;s.joint();s.M={b:np.eye(4) for b in KEEP};s.sex=sex
    def joint(s):
        J=lambda n:s.R[SK['joints'][n]].mean(0)
        s.J={b:J(SK['bones'][b]['head']) for b in KEEP};s.Tl={b:J(SK['bones'][b]['tail']) for b in KEEP}
        ee=lambda k:s.R[np.unique(faces(f'helper-{k}-eye')[0])]
        s.eye={k:ee(k).mean(0) for k in'lr'};s.er={k:np.ptp(ee(k)[:,1])/2 for k in'lr'}
    def sub(s,b):
        o=[b];i=0
        while i<len(o): o+=[c for c in KEEP if PAR[c]==o[i]];i+=1
        return o
    def P(s,b): return (s.M[b]@np.r_[s.J[b],1])[:3]
    def app(s,b,A):
        for c in s.sub(b): s.M[c]=A@s.M[c]
    def rot(s,b,ax,deg):
        ax=nz(np.array(ax,float));a=math.radians(deg);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]])
        R=np.eye(4);R[:3,:3]=np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K;p=s.P(b);R[:3,3]=p-R[:3,:3]@p;s.app(b,R);return s
    def aim(s,b,child,d):
        """xoay xuong b sao cho b->child huong theo d"""
        a=nz(s.P(child)-s.P(b));d=nz(np.array(d,float));c=np.cross(a,d);n=np.linalg.norm(c)
        if n>1e-6: s.rot(b,c/n,math.degrees(math.atan2(n,a@d)))
        return s
    def twist(s,b,child,deg): return s.rot(b,s.P(child)-s.P(b),deg)
    def scale(s,b,child,k,thin=1):
        """keo dai xuong b (dich con)"""
        a=s.P(b);ax=nz(s.P(child)-a);S=np.eye(4);S[:3,:3]=np.eye(3)*thin+(k-thin)*np.outer(ax,ax);S[:3,3]=a-S[:3,:3]@a
        e0=s.P(child);s.M[b]=S@s.M[b];e1=(S@np.r_[e0,1])[:3];Tm=np.eye(4);Tm[:3,3]=e1-e0
        for c in KEEP:
            if PAR[c]==b: s.app(c,Tm)
        return s
    def move(s,d):
        A=np.eye(4);A[:3,3]=d;s.app('root',A);return s
    def arm(s,k,up,lo,hand=None,twist=0,curl=12,spread=0,thumb=0):
        """up/lo/hand: huong the gioi"""
        s.aim('upperarm01.'+k,'lowerarm01.'+k,up);s.aim('lowerarm01.'+k,'wrist.'+k,lo)
        if twist: s.twist('lowerarm01.'+k,'wrist.'+k,twist)
        if hand is not None: s.aim('wrist.'+k,'finger3-1.'+k,hand)
        s.curl(k,curl)
        return s
    def palm(s,k):
        a=s.P('wrist.'+k);x=s.P('finger2-1.'+k)-a;y=s.P('finger5-1.'+k)-a;n=nz(np.cross(x,y));return -n if k=='L' else n
    def palmto(s,k,d):
        """xoan cang tay de long ban tay huong d"""
        ax=nz(s.P('finger3-1.'+k)-s.P('wrist.'+k));n=s.palm(k);d=np.array(d,float);d=nz(d-ax*(d@ax));n=nz(n-ax*(n@ax))
        a=math.degrees(math.atan2(np.cross(n,d)@ax,n@d));s.rot('lowerarm01.'+k,s.P('wrist.'+k)-s.P('lowerarm01.'+k),a*.6)
        n=s.palm(k);ax=nz(s.P('finger3-1.'+k)-s.P('wrist.'+k));d=nz(d-ax*(d@ax));n=nz(n-ax*(n@ax));s.rot('wrist.'+k,ax,math.degrees(math.atan2(np.cross(n,d)@ax,n@d)));return s
    def curl(s,k,deg,fs=(2,3,4,5),j=(1,1.2,.9)):
        deg=[deg]*len(fs) if np.isscalar(deg) else deg
        for f,g in zip(fs,deg):
            for q in(1,2,3):
                b='finger%d-%d.%s'%(f,q,k);n=s.palm(k);d=s.Tl[b]-s.J[b];d=s.M[b][:3,:3]@d
                s.rot(b,np.cross(nz(d),n),g*j[q-1])
        return s
    def ground(s,y=0):
        v=s.pose(s.R);b=np.unique(faces('body')[0]);s.move([0,y-v[b,1].min(),0]);return s
    def pose(s,P,W=None):
        W=WT if W is None else W;A=np.stack([s.M[b] for b in KEEP]);H=np.c_[P,np.ones(len(P))]
        return np.einsum('vb,bij,vj->vi',W,A[:,:3],H,optimize=True)
# ---------------- luoi
class Luoi:
    """V, tri faces, uv per corner, W weights"""
    def __init__(s,V,Fq,UV=None,W=None,mat='da',rest=None,pid=0):
        s.V=np.asarray(V,float);s.F=np.asarray(Fq);s.UV=UV;s.W=W;s.mat=mat;s.rest=s.V if rest is None else rest;s.pid=pid;s.at={}
    def used(s):
        u,i=np.unique(s.F,return_inverse=True);s.F=i.reshape(s.F.shape);s.V=s.V[u];s.rest=s.rest[u]
        if s.W is not None: s.W=s.W[u]
        for k in s.at: s.at[k]=s.at[k][u]
        return s
def tris(Fq,UV=None):
    if Fq.shape[1]==3: return Fq,UV
    a=Fq[:,[0,1,2]];b=Fq[:,[0,2,3]];k=(Fq[:,2]!=Fq[:,3])
    f=np.concatenate([a,b[k]]);
    return f,(None if UV is None else np.concatenate([UV[:,[0,1,2]],UV[:,[0,2,3]][k]]))
def normals(V,Fq):
    f,_=tris(Fq);n=np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]]);N=np.zeros_like(V)
    for i in range(3): np.add.at(N,f[:,i],n)
    return nz(N)
def b2(v): v=np.asarray(v);return np.stack([v[:,0],-v[:,2],v[:,1]],1)
def b2i(v): v=np.asarray(v);return np.stack([v[:,0],v[:,2],-v[:,1]],1)
def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
    for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)
def tob(V,Fq,name='o'):
    me=bpy.data.meshes.new(name);fl=[list(dict.fromkeys(q.tolist())) for q in Fq];fl=[q for q in fl if len(q)>2]
    me.from_pydata(b2(V).tolist(),[],fl);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);return o
def fromb(o,ev=False):
    if ev: o=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me=o.data if not ev else o.to_mesh();v=np.zeros(len(me.vertices)*3);me.vertices.foreach_get('co',v)
    f=[list(p.vertices) for p in me.polygons];f=[q if len(q)==4 else (q+[q[-1]] if len(q)==3 else q[:4]) for q in f]
    return b2i(v.reshape(-1,3)),np.array(f)
def act(o):
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def sdfmesh(fn,lo,hi,h):
    """marching cubes tu ham mat do"""
    from skimage.measure import marching_cubes
    g=[np.arange(a,b+h,h) for a,b in zip(lo,hi)];X=np.stack(np.meshgrid(*g,indexing='ij'),-1).astype(np.float32);d=fn(X.reshape(-1,3)).reshape(X.shape[:3])
    v,f,_,_=marching_cubes(d,0);return v*h+np.array(lo),f[:,::-1]
def vol(V,Fq,off,h=.012,smooth=8,quads=True):
    """vo trom quanh luoi kin/ho: khoang cach toi mat (co dau) - off"""
    f,_=tris(Fq);P=V[f];m=P.mean(1);n=normals(V,Fq);lo=V.min(0)-.1;hi=V.max(0)+.1
    # diem mau day tren mat
    w=[(1,0,0),(0,1,0),(0,0,1),(1/3,)*3,(.5,.5,0),(0,.5,.5),(.5,0,.5),(.66,.17,.17),(.17,.66,.17),(.17,.17,.66)]
    S=np.concatenate([P[:,0]*a+P[:,1]*b+P[:,2]*c for a,b,c in w]);N=np.concatenate([nz(n[f[:,0]]*a+n[f[:,1]]*b+n[f[:,2]]*c) for a,b,c in w])
    O=off if np.isscalar(off) else np.concatenate([off[f[:,0]]*a+off[f[:,1]]*b+off[f[:,2]]*c for a,b,c in w])
    t=cKDTree(S)
    def fn(X):
        d,i=t.query(X,k=1,workers=-1);sg=np.einsum('ij,ij->i',X-S[i],N[i]);o=O if np.isscalar(O) else O[i]
        return np.where((sg<0),-d,d)-o
    v,f=sdfmesh(fn,lo,hi,h)
    o=tob(v,f,'vol');act(o)
    md=o.modifiers.new('r','REMESH');md.mode='VOXEL';md.voxel_size=h*1.05;md2=o.modifiers.new('s','SMOOTH');md2.iterations=smooth;md2.factor=.5
    r=fromb(o,True);bpy.data.objects.remove(o,do_unlink=True);return r
def cut(V,Fq,keep):
    k=keep[Fq].all(1);L=Luoi(V,Fq[k]).used()
    # giu manh lon nhat
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    a=L.F[:,[0,1,2,3]].ravel();b=L.F[:,[1,2,3,0]].ravel();n,l=connected_components(coo_matrix((np.ones(len(a)),(a,b)),(len(L.V),)*2),False)
    c=np.bincount(l);g=l[L.F[:,0]]==c.argmax();return Luoi(L.V,L.F[g]).used()
def smoothborder(L,it=12):
    f=L.F;e={}
    for q in f:
        q=list(dict.fromkeys(q.tolist()))
        for a,b in zip(q,q[1:]+q[:1]): e[(min(a,b),max(a,b))]=e.get((min(a,b),max(a,b)),0)+1
    E=np.array([k for k,c in e.items() if c==1])
    if len(E)==0: return L
    for _ in range(it):
        A=np.zeros_like(L.V);c=np.zeros(len(L.V))
        for i,j in((0,1),(1,0)): np.add.at(A,E[:,i],L.V[E[:,j]]);np.add.at(c,E[:,i],1)
        k=c>0;L.V[k]=L.V[k]*.5+.5*A[k]/c[k][:,None]
    L.border=np.unique(E);return L
def transfer(P,src,W,k=6):
    d,i=cKDTree(src).query(P,k=k);w=1/(d+.004)**2;w/=w.sum(1,keepdims=True);o=np.einsum('vk,vkb->vb',w,W[i]);return o/o.sum(1,keepdims=True)
def top4(W):
    i=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,i,1);return i,w/w.sum(1,keepdims=True)
def cloth(L,col,pin=None,frames=30,shrink=-.05,stiff=15,mass=.3,grav=1,bend=.5,thick=.004,press=0,sew=False):
    """mo phong vai Blender: L (Luoi) roi/nhan tren vat can col=[(V,F)]"""
    sc=bpy.context.scene;sc.gravity=(0,0,-9.81*grav);sc.frame_start=1;sc.frame_end=frames+1
    obs=[]
    for v,f in col:
        o=tob(v,f,'col');o.modifiers.new('c','COLLISION');o.collision.thickness_outer=thick;o.collision.cloth_friction=20;obs.append(o)
    o=tob(L.V,L.F,'cl')
    m=o.modifiers.new('cloth','CLOTH');S=m.settings;S.quality=6;S.mass=mass;S.tension_stiffness=stiff;S.compression_stiffness=stiff;S.shear_stiffness=stiff*.4;S.bending_stiffness=bend;S.shrink_min=shrink
    S.air_damping=2;S.tension_damping=8;S.compression_damping=8
    if press: S.use_pressure=True;S.uniform_pressure_force=press
    c=m.collision_settings;c.collision_quality=3;c.distance_min=thick;c.use_self_collision=False
    if pin is not None:
        g=o.vertex_groups.new(name='pin')
        for i in np.nonzero(pin>.01)[0]: g.add([int(i)],float(pin[i]),'REPLACE')
        S.vertex_group_mass='pin';S.pin_stiffness=1
    m.point_cache.frame_start=1;m.point_cache.frame_end=frames+1
    for fr in range(1,frames+2): sc.frame_set(fr)
    v,_=fromb(o,True);sc.frame_set(1)
    for q in obs+[o]: bpy.data.objects.remove(q,do_unlink=True)
    if not np.isfinite(v).all() or np.abs(v-L.V).max()>1.2: print('  !! vai no',np.abs(v-L.V).max());return L
    L.V=v;return L
def pushout(V,cv,cf,d=.004,it=2):
    t=BVHTree.FromPolygons(cv.tolist(),[list(dict.fromkeys(q.tolist())) for q in cf])
    for _ in range(it):
        for i,p in enumerate(V):
            h=t.find_nearest(p)
            if h[0] is None: continue
            n=np.array(h[1]);q=np.array(h[0]);s=(p-q)@n
            if s<d and np.linalg.norm(p-q)<.08: V[i]=q+n*d
    return V
def subdiv(L,n=1,simple=False):
    o=tob(L.V,L.F,'s');m=o.modifiers.new('s','SUBSURF');m.levels=n;m.subdivision_type='SIMPLE' if simple else 'CATMULL_CLARK';v,f=fromb(o,True);bpy.data.objects.remove(o,do_unlink=True)
    r=Luoi(v,f,mat=L.mat,pid=L.pid)
    if L.W is not None:r.W=transfer(v,L.V,L.W,4)
    return r
def deci(L,ratio):
    o=tob(L.V,L.F,'d');m=o.modifiers.new('d','DECIMATE');m.ratio=ratio;v,f=fromb(o,True);bpy.data.objects.remove(o,do_unlink=True)
    r=Luoi(v,f,mat=L.mat,pid=L.pid);r.W=transfer(v,L.V,L.W,4) if L.W is not None else None;return r
def thick(L,d=.006):
    """gap mep vao trong 2 lop o vien"""
    o=tob(L.V,L.F,'t');bm=bmesh.new();bm.from_mesh(o.data);E=[e for e in bm.edges if e.is_boundary]
    n=normals(L.V,L.F);r=bmesh.ops.extrude_edge_only(bm,edges=E);vs=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)]
    bm.verts.index_update();t=cKDTree(b2(L.V));nb=b2(n)
    for v in vs:
        _,i=t.query(v.co);v.co=v.co-Vector(nb[i]*d)
    r=bmesh.ops.extrude_edge_only(bm,edges=[e for e in r['geom'] if isinstance(e,bmesh.types.BMEdge)]);
    for v in [v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)]:
        nn=[e.other_vert(v) for e in v.link_edges if e.other_vert(v) not in r['geom']]
        _,i=t.query(v.co);
        ce=Vector(nb[i]);v.co=v.co-ce*d*1.5
    bm.to_mesh(o.data);bm.free();v,f=fromb(o);bpy.data.objects.remove(o,do_unlink=True);q=Luoi(v,f,mat=L.mat,pid=L.pid)
    if L.W is not None:q.W=transfer(v,L.V,L.W,3)
    return q
def panel(poly,surf,W,off=.004,h=.008,dir=(0,0,1),z0=1.0,t=.0,pid=0,bulge=None):
    """manh 2D (x,y) chieu len mat truoc cua surf(V,F)"""
    poly=np.array(poly,float);lo=poly.min(0);hi=poly.max(0);S=1/h;n=((hi-lo)*S).astype(int)+3
    # luoi tam giac trong da giac (Delaunay rang buoc don gian)
    import cv2 as cv
    ed=[]
    for a,b in zip(poly,np.roll(poly,-1,0)):
        k=max(1,int(np.linalg.norm(b-a)/h));ed+=[a+(b-a)*i/k for i in range(k)]
    ed=np.array(ed);gx,gy=np.meshgrid(np.arange(lo[0],hi[0],h),np.arange(lo[1],hi[1],h));g=np.c_[gx.ravel(),gy.ravel()]
    pf=poly.astype(np.float32).reshape(-1,1,2);ins=np.array([cv.pointPolygonTest(pf*1000,(float(p[0]*1000),float(p[1]*1000)),True) for p in g])
    P=np.r_[ed,g[ins>h*450]];from scipy.spatial import Delaunay
    tr=Delaunay(P).simplices;ce=P[tr].mean(1);k=np.array([cv.pointPolygonTest(pf*1000,(float(p[0]*1000),float(p[1]*1000)),False) for p in ce])>=0;tr=tr[k]
    a=P[tr];cr=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,2,0]-a[:,0,0])*(a[:,1,1]-a[:,0,1]);tr[cr<0]=tr[cr<0][:,::-1]
    bv=BVHTree.FromPolygons(surf[0].tolist(),[list(dict.fromkeys(q.tolist())) for q in surf[1]]);O=[];last=0
    for p in P:
        r=bv.ray_cast(Vector((p[0],p[1],z0+surf[0][:,2].max())),Vector((0,0,-1)));z=r[0][2] if r[0] else None;O.append(z)
    zz=np.array([np.nan if z is None else z for z in O]);bad=np.isnan(zz);
    if bad.all(): print('  bo manh');zz[:]=0;bad[:]=False;off=-9
    if bad.any() and not bad.all(): _,i=cKDTree(P[~bad]).query(P[bad]);zz[bad]=zz[~bad][i]
    ed=np.r_[tr[:,[0,1]],tr[:,[1,2]],tr[:,[2,0]]]
    for _ in range(6):
        a_=np.zeros(len(P));b_=np.zeros(len(P))
        for i,j in((0,1),(1,0)): np.add.at(a_,ed[:,i],zz[ed[:,j]]);np.add.at(b_,ed[:,i],1)
        zz=np.maximum(zz-.002,.5*zz+.5*a_/np.maximum(b_,1))
    o=off if bulge is None else off+bulge(P)
    v=np.c_[P,zz+o];L=Luoi(v,np.c_[tr,tr[:,2]],pid=pid);L.W=transfer(v,surf[0],W,4)
    # mep xuong
    return thick(L,max(off,.004)+t)
def ao(V,N,col,n=28,dist=.35,seed=0):
    """AO theo dinh bang BVH Blender"""
    t=BVHTree.FromPolygons(np.concatenate([c[0] for c in col]).tolist(),sum([[ [x+o for x in dict.fromkeys(q.tolist())] for q in f] for (v,f),o in zip(col,np.cumsum([0]+[len(c[0]) for c in col]))],[]))
    rg=np.random.default_rng(seed);R=nz(rg.normal(size=(n,3)));o=np.zeros(len(V))
    for i in range(len(V)):
        nn=N[i];p=Vector(V[i]+nn*.002);s=0;w=0
        for r in R:
            c=r@nn
            d=r if c>0 else -r;c=abs(c);w+=c;h=t.ray_cast(p,Vector(d),dist)
            if h[0] is not None: s+=c*(1-(h[3]/dist)**.7)
        o[i]=1-s/w
    return o
def unwrap(Ls,angle=66,margin=.004):
    """mo UV chung cho nhieu luoi -> 1 atlas"""
    o=[tob(L.V,L.F,'u%d'%i) for i,L in enumerate(Ls)]
    bpy.ops.object.select_all(action='DESELECT')
    for q in o: q.select_set(True);q.data.uv_layers.new(name='uv')
    bpy.context.view_layer.objects.active=o[0];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle),island_margin=margin,area_weight=0.,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT')
    for q,L in zip(o,Ls):
        me=q.data;uv=np.zeros(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);U=[];FF=[]
        for p in me.polygons:
            li=list(p.loop_indices);vi=[me.loops[i].vertex_index for i in li]
            if len(li)==3: li.append(li[-1]);vi.append(vi[-1])
            U.append(uv[li[:4]]);FF.append(vi[:4])
        L.UV=np.array(U);L.F=np.array(FF);bpy.data.objects.remove(q,do_unlink=True)
def atlas(Ls,size,extra):
    """ban do vi tri theo texel: tra ve mang H,W,K va mat na; extra(L)->V x K"""
    U=[];A=[]
    for L in Ls:
        f,u=tris(L.F,L.UV);a=extra(L);U.append(u);A.append(a[f])
    U=np.ascontiguousarray(np.concatenate(U),np.float32);A=np.ascontiguousarray(np.concatenate(A),np.float32);K=A.shape[2];o=np.zeros((size,size,K),np.float32);m=np.zeros((size,size),np.uint8)
    C.raster(F(U),F(A),ctypes.c_long(len(U)),K,size,size,F(o),m.ctypes.data_as(up));mm=m.copy();C.dilate(F(o),m.ctypes.data_as(up),K,size,size,10);return o,mm
def strips(roots,dirs,length,W,N,col,rng,step=.016,width=.014,grav=.12,offs=.006,wild=.15,flow=None,stop=None,stick=1e9):
    """toc: dai giay moc tu da dau, roi xuong, khong xuyen nguoi"""
    t=BVHTree.FromPolygons(np.concatenate([c[0] for c in col]).tolist(),sum([[ [x+o for x in dict.fromkeys(q.tolist())] for q in f] for (v,f),o in zip(col,np.cumsum([0]+[len(c[0]) for c in col]))],[]))
    VV=[];FF=[];UU=[];WW=[];n0=0
    for r,d0,L,w0 in zip(roots,dirs,length,W):
        n=max(4,int(L/step));p=r.copy();d=nz(d0);pts=[p.copy()];ns=[];o=offs*(.5+1.3*rng.random());wv=nz(rng.normal(size=3))*wild
        lay=rng.random()
        for i in range(n):
            g=np.array([0,-1,0.])
            if flow is not None: g=g+flow(p,i/n)
            d=nz(d*(1-grav)+grav*g+wv*.12*math.sin(i*.7+lay*6));q=p+d*step
            h=t.find_nearest(Vector(q))
            if h[0] is not None:
                a=np.array(h[0]);nn=np.array(h[1]);s=(q-a)@nn;oo=o+.012*lay*min(1,i/6)
                if (s<oo and np.linalg.norm(q-a)<.12) or (p[1]>stick-(.0 if lay<.8 else -.05) and np.linalg.norm(q-a)<.06): q=a+nn*oo;d=nz(q-p)
            ns.append(nn if h[0] is not None else ns[-1]);p=q;pts.append(p.copy())
            if stop is not None and p[1]<stop+rng.random()*.03: break
        pts=np.array(pts);m=len(pts);tg=nz(np.gradient(pts,axis=0));ns=np.array([ns[0]]+ns);sd=nz(np.cross(tg,ns));u=np.linspace(0,1,m)
        for k in range(3): sd=nz(np.r_[sd[:1],(sd[:-2]+sd[1:-1]*2+sd[2:])/4,sd[-1:]])
        ww=width*(.6+.8*rng.random())*(1-.55*u**2)*np.minimum(1,.55+u*5)
        VV+= [pts-sd*ww[:,None]/2,pts+sd*ww[:,None]/2];c=rng.integers(0,8)/8
        for i in range(m-1):
            a=n0+i;FF.append([a,n0+m+i,n0+m+i+1,a+1]);UU.append([[c+.004,1-u[i]],[c+.121,1-u[i]],[c+.121,1-u[i+1]],[c+.004,1-u[i+1]]])
        WW+=[np.repeat(w0[None],m,0)]*2;n0+=2*m
    L=Luoi(np.concatenate(VV),np.array(FF),np.array(UU),None,'toc');L.W=np.concatenate(WW);return L
def ball(c,r,n=20,m=14,sc=(1,1,1),half=None):
    a=np.linspace(0,2*np.pi,n,endpoint=False);b=np.linspace(0,np.pi,m)
    V=np.array([[math.sin(y)*math.sin(x)*sc[0],math.sin(y)*math.cos(x)*0+math.cos(y)*sc[1],math.sin(y)*math.cos(x)*sc[2]] for y in b for x in a])*r+np.array(c)
    f=[[i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n] for i in range(m-1) for j in range(n)];return V,np.array(f)
def lathe(pr,n=40,c=(0,0,0),sx=1,sz=1):
    """quay (r,y) quanh truc y"""
    a=np.linspace(0,2*np.pi,n,endpoint=False);V=np.array([[r*math.sin(x)*sx,y,r*math.cos(x)*sz] for r,y in pr for x in a])+np.array(c)
    f=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(len(pr)-1) for j in range(n)];return V,np.array(f)
def tube(P,R,n=10,cap=True):
    P=np.array(P,float);R=np.broadcast_to(np.array(R,float),(len(P),));tg=nz(np.gradient(P,axis=0));u=nz(np.cross(tg[0],[.3,.9,.2]));V=[]
    for p,t,r in zip(P,tg,R):
        u=nz(u-t*(u@t));w=np.cross(t,u);V+=[p+r*(math.cos(a)*u+math.sin(a)*w) for a in np.linspace(0,2*np.pi,n,endpoint=False)]
    f=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(len(P)-1) for j in range(n)];m=len(V)
    if cap: V+=[P[0]-tg[0]*R[0]*.4,P[-1]+tg[-1]*R[-1]*.6];f+=[[m,(j+1)%n,j,j] for j in range(n)]+[[m+1,m-n+j,m-n+(j+1)%n,m-n+(j+1)%n] for j in range(n)]
    return np.array(V),np.array(f)
