import cairocffi as cairo,numpy as np,cv2,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R=np.random.default_rng(5)
F=lambda k,s:ImageFont.truetype(f'ttf/{k}.ttf',int(s))
hx=lambda h:tuple(int(h[i:i+2],16) for i in(1,3,5))
class P:
    def __init__(s,w,h,bg): s.w,s.h=w,h;s.i=Image.new('RGB',(w,h),bg)
    def ve(s,f):
        sf=cairo.ImageSurface(cairo.FORMAT_ARGB32,s.w,s.h);c=cairo.Context(sf);f(c);a=np.frombuffer(bytes(sf.get_data()),np.uint8).reshape(s.h,s.w,4).astype(np.float32);al=a[...,3:]/255;b=np.asarray(s.i).astype(np.float32);s.i=Image.fromarray((a[...,2::-1]+b*(1-al)).clip(0,255).astype(np.uint8))
    def chu(s,t,x,y,k,size,col,maxw=None,anchor='mm',track=0,sh=None,rot=0):
        f=F(k,size)
        W=lambda f:f.getlength(t)+track*(len(t)-1)
        while maxw and W(f)>maxw: size*=.97;f=F(k,size)
        L=Image.new('L',s.i.size,0);d=ImageDraw.Draw(L)
        if track:
            X=x-(W(f)/2 if anchor[0]=='m' else 0)
            for ch in t: d.text((X,y),ch,255,f,anchor='l'+anchor[1]);X+=f.getlength(ch)+track
        else: d.text((x,y),t,255,f,anchor=anchor)
        if rot: L=L.rotate(rot,center=(x,y),resample=3)
        if sh: s.i.paste(Image.new('RGB',s.i.size,sh[0]),(sh[1],sh[2]),L)
        s.i.paste(Image.new('RGB',s.i.size,col),(0,0),L);return size
    def anh(s,f,box,lo,hi,mode='tram',cut=True,gam=1.,cell=7,crop=None):
        """chan dung 2 mau: tram (cham in) hoac muc"""
        a=cv2.imread(f'pa/{f}.jpg');
        if crop: H,W=a.shape[:2];a=a[int(crop[1]*H):int(crop[3]*H),int(crop[0]*W):int(crop[2]*W)]
        x,y,w,h=box;a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA);g=cv2.cvtColor(a,6).astype(np.float32)/255
        bgm=(np.abs(a.astype(int)-255).max(2)<14).astype(np.uint8);n,l,st,_=cv2.connectedComponentsWithStats(bgm);m=np.zeros((h,w),np.uint8)
        for k in range(1,n):
            if st[k,4]>w*h*.004 and (st[k,1]==0 or st[k,0]==0 or st[k,0]+st[k,2]>=w-1): m[l==k]=1
        # san nha mau xanh xam o hai ben
        fl=((np.abs(a.astype(int)-a[h-3,2].astype(int)).max(2)<26)).astype(np.uint8) if np.abs(a[h-3,2].astype(int)-a[h-3,8].astype(int)).max()<10 and a[h-3,2].max()<110 and f in('hk2','treem','cuoi2') else np.zeros((h,w),np.uint8)
        n,l,st,_=cv2.connectedComponentsWithStats(fl)
        for k in range(1,n):
            if st[k,4]>w*h*.004 and (st[k,0]==0 or st[k,0]+st[k,2]>=w-1): m[l==k]=1
        m=cv2.GaussianBlur(1-m.astype(np.float32),(0,0),1.1);g=cv2.createCLAHE(2.2,(6,6)).apply((g*255).astype(np.uint8)).astype(np.float32)/255;g=g**gam
        if mode=='tram':
            yy,xx=np.mgrid[0:h,0:w];q=math.radians(28);u=(xx*math.cos(q)+yy*math.sin(q))/cell*math.pi;v=(-xx*math.sin(q)+yy*math.cos(q))/cell*math.pi;t=(np.sin(u)*np.sin(v)+1)/2;k=np.clip((g-(t*.86+.07))*4+.5,0,1)
        else: k=np.clip((g-.08)*1.15,0,1)
        c=np.array(lo)*(1-k[...,None])+np.array(hi)*k[...,None];b=np.asarray(s.i).copy().astype(np.float32);y1=min(s.h,y+h);x1=min(s.w,x+w);y0=max(0,y);x0=max(0,x);mm=m[y0-y:y1-y,x0-x:x1-x,None] if cut else 1
        b[y0:y1,x0:x1]=b[y0:y1,x0:x1]*(1-mm)+c[y0-y:y1-y,x0-x:x1-x]*mm;s.i=Image.fromarray(b.astype(np.uint8))
    def cu(s,ten,k=1.,tear=0,fold=True,q=90):
        a=np.asarray(s.i).astype(np.float32)/255;h,w=a.shape[:2]
        def ns(b,seed,ax=1,ay=1):
            r=np.random.default_rng(seed);f=np.fft.fft2(r.normal(size=(h,w)));y=np.fft.fftfreq(h)[:,None]*h*ay;x=np.fft.fftfreq(w)[None]*w*ax;e=np.sqrt(x*x+y*y);e[0,0]=1;g=np.real(np.fft.ifft2(f*e**-b));g=(g-g.mean())/g.std();return g
        sd=sum(map(ord,ten));st=lambda a_,b_,x:(lambda t:t*t*(3-2*t))(np.clip((x-a_)/(b_-a_),0,1))
        a=a*.93+np.array([.075,.058,.032]);g=ns(1.5,sd);a*=(1-.16*k*st(.2,2,g))[...,None];a=a*(1-.30*k*st(1.2,2.4,ns(1.25,sd+1))[...,None])+np.array([.30,.20,.10])*.30*k*st(1.2,2.4,ns(1.25,sd+1))[...,None]
        a*=(1-.22*k*st(1.3,2.8,ns(1.1,sd+2,1,.06)))[...,None];a+=(ns(.3,sd+3)*.018)[...,None]
        yy,xx=np.mgrid[0:h,0:w];ed=np.minimum(np.minimum(xx,w-xx),np.minimum(yy,h-yy))/min(w,h);a*=(.72+.28*st(0,.06,ed+.012*g))[...,None]
        if fold:
            for p,ax in((h*.5,0),(h*.25,0),(h*.76,0),(w*.5,1)):
                d=(yy if ax==0 else xx)-p-ns(1.8,sd+7)*1.5;ln=np.exp(-(d/1.3)**2)*(st(-.6,1,ns(1.,sd+int(p))));a=a*(1-.35*ln[...,None])+.35*ln[...,None]*np.array([.86,.82,.72]);a*=(1+.05*np.exp(-np.abs(d)/22)*np.sign(d))[...,None]
        if tear:
            n1=ns(1.7,sd+9);c=[(0,0),(w,0),(w,h),(0,h)][tear%4];d=np.hypot(xx-c[0],yy-c[1])/min(w,h)+.055*n1;e=st(.21,.20,d);r=st(.24,.22,d);pap=np.array([.62,.58,.50])*(1+.05*ns(.6,sd+4))[...,None];wall=np.array([.20,.18,.15])*(1+.12*ns(.9,sd+5))[...,None];a=a*(1-r[...,None])+pap*r[...,None];a=a*(1-e[...,None])+wall*e[...,None]
        cv2.imwrite(f'game/canh/{ten}.jpg',(a.clip(0,1)*255).astype(np.uint8)[...,::-1],[1,q]);print(ten,w,h)
def rgb(c,h,a=1): r=hx(h);c.set_source_rgba(r[0]/255,r[1]/255,r[2]/255,a)
def tia(c,cx,cy,n,r,col,a=1,ph=0):
    rgb(c,col,a)
    for i in range(n): t=i*2*math.pi/n+ph;c.move_to(cx,cy);c.line_to(cx+r*math.cos(t),cy+r*math.sin(t));c.line_to(cx+r*math.cos(t+math.pi/n),cy+r*math.sin(t+math.pi/n));c.close_path();c.fill()
def rrect(c,x,y,w,h,r): c.new_sub_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
W,H=800,1133
# 1 nha khoa
p=P(W,H,hx('#e9dcc0'))
def f(c): rgb(c,'#0f6b6a');c.rectangle(0,0,W,250);c.fill();rgb(c,'#0f6b6a');c.arc(400,640,352,0,7);c.fill();rgb(c,'#e2b04a');c.set_line_width(10);c.arc(400,640,366,0,7);c.stroke()
p.ve(f);p.anh('cuoi2',(70,300,660,742),hx('#152a2c'),hx('#f3d9b4'),cell=8,gam=.8)
p.ve(lambda c:(rgb(c,'#b3241f'),c.rectangle(0,928,W,205),c.fill(),rgb(c,'#e2b04a'),c.rectangle(0,918,W,10),c.fill()))
p.chu('NỤ CƯỜI',400,82,'ANT',122,hx('#f4e7c8'),720,track=4);p.chu('rạng rỡ suốt đời',400,192,'LOB',84,hx('#f0c25a'),700);p.chu('NHA KHOA HOÀN MỸ',400,990,'ANT',72,hx('#f7ead0'),700,track=3);p.chu('Nhổ một lần. Cười mãi mãi.',400,1070,'PFI',46,hx('#f3cfa0'),700);p.cu('qc0')
# 2 tuyen soat ve
p=P(W,H,hx('#8d1a16'));p.ve(lambda c:tia(c,400,600,18,1200,'#b8352a'));p.anh('soatve',(20,250,760,950),hx('#120b0a'),hx('#ecd9b0'),cell=8,gam=.9)
p.ve(lambda c:(rgb(c,'#ecd9b0'),c.rectangle(0,0,W,232),c.fill(),rgb(c,'#120b0a'),c.rectangle(0,232,W,12),c.fill(),c.rectangle(0,930,W,203),c.fill()))
p.chu('TUYỂN',400,100,'SLAB',92,hx('#8d1a16'),720);p.chu('NHÂN VIÊN SOÁT VÉ',400,188,'ANT',64,hx('#120b0a'),700,track=3);p.chu('Không cần kinh nghiệm.',400,982,'OSW',50,hx('#ecd9b0'),700);p.chu('Không cần khuôn mặt.',400,1048,'OSW',50,hx('#d8503a'),700);p.chu('Nộp hồ sơ tại phòng Trưởng Ga, sau nửa đêm',400,1100,'BC',30,hx('#b9a67f'),720);p.cu('qc1')
# 3 tim nguoi
p=P(W,H,hx('#d9d2c0'));p.chu('TÌM NGƯỜI',400,116,'ANT',140,hx('#1a1816'),720,track=2);p.ve(lambda c:(rgb(c,'#1a1816'),c.rectangle(40,200,720,6),c.fill(),rgb(c,'#bdb6a4'),c.rectangle(150,232,500,520),c.fill()));p.anh('hk2',(150,232,500,520),hx('#171513'),hx('#e6dfcd'),cell=5,gam=.95,crop=(.12,.12,.88,.95),cut=False);p.ve(lambda c:(rgb(c,'#1a1816'),c.set_line_width(5),c.rectangle(150,232,500,520),c.stroke()))
for i,t in enumerate(['Nữ, khoảng 28 tuổi. Tóc dài, áo đỏ.','Lên chuyến 23 giờ 40 và chưa từng xuống.','Nếu thấy cô ấy ngồi trên tàu,']): p.chu(t,400,800+i*50,'BCm',44,hx('#23201c'),700)
p.chu('xin đừng bắt chuyện.',400,962,'HAND',66,hx('#8c1712'),660,rot=2)
def f(c):
    rgb(c,'#1a1816');c.set_line_width(2);c.set_dash([8,6])
    c.move_to(0,1010);c.line_to(W,1010);c.stroke()
    for i in range(1,10): c.move_to(i*80,1010);c.line_to(i*80,H);c.stroke()
    c.set_dash([]);rgb(c,'#4a4438')
    for i in(2,3,6): c.rectangle(i*80+1,1012,78,130);c.fill()
p.ve(f)
for i in(0,1,4,5,7,8,9):
    L=Image.new('RGBA',(118,70),(0,0,0,0));ImageDraw.Draw(L).text((59,35),'Phòng\nTrực ga',(35,32,28,255),F('BCm',26),anchor='mm',align='center',spacing=0);L=L.rotate(90,expand=True);p.i.paste(L,(i*80+5,1014),L)
p.cu('qc2',1.2)
# 4 suyt
p=P(W,H,hx('#c79a2b'));p.ve(lambda c:(rgb(c,'#1c1712'),c.arc(400,592,346,0,7),c.fill()));p.anh('tg',(20,190,760,855),hx('#14100d'),hx('#efd38a'),cell=8,gam=.85)
p.ve(lambda c:(rgb(c,'#1c1712'),c.rectangle(0,905,W,228),c.fill()))
p.chu('SUỴT!',400,112,'SLAB',142,hx('#1c1712'),720);p.chu('GIỮ TRẬT TỰ TRÊN TÀU',400,968,'ANT',76,hx('#efd38a'),710,track=2);p.chu('Có người đang lắng nghe bạn.',400,1052,'PFI',48,hx('#e9e0cc'),700);p.chu('Ban quản lý nhà ga',400,1104,'BC',28,hx('#a58b4c'),track=2);p.cu('qc3')
# 5 bao hiem
p=P(W,H,hx('#dfe0cf'));p.ve(lambda c:(rgb(c,'#27496b'),c.rectangle(0,0,W,700),c.fill(),tia(c,400,520,24,900,'#34608a',.8),rgb(c,'#dfe0cf'),c.move_to(0,760),c.curve_to(200,700,600,820,W,730),c.line_to(W,H),c.line_to(0,H),c.fill()));p.anh('cuoi',(90,120,620,698),hx('#101a26'),hx('#f1dcb6'),cell=7,gam=.8)
p.ve(lambda c:(rgb(c,'#dfe0cf'),c.move_to(0,775),c.curve_to(200,715,600,835,W,745),c.line_to(W,H),c.line_to(0,H),c.fill(),rgb(c,'#b5472c'),c.move_to(0,775),c.curve_to(200,715,600,835,W,745),c.line_to(W,765),c.curve_to(600,855,200,735,0,795),c.fill()))
p.chu('BẢO HIỂM',60,868,'OSW',58,hx('#b5472c'),anchor='lm',track=4);p.chu('An Tâm',54,956,'LOB',136,hx('#27496b'),690,anchor='lm');p.chu('Vì không phải ai cũng về tới nhà.',60,1056,'PFI',46,hx('#2c2a24'),690,anchor='lm');p.cu('qc4',tear=1)
# 6 nuoc mam
p=P(W,H,hx('#e6cf9a'));
def f(c):
    tia(c,400,620,20,1100,'#dcbc78');rgb(c,'#7a2b12')
    # song
    for r in range(5):
        for i in range(-1,10):
            x=i*100+(r%2)*50;y=990+r*36
            for k,q in enumerate((52,38,24,10)): rgb(c,('#7a2b12','#e6cf9a')[k%2]);c.arc(x,y,q,math.pi,2*math.pi);c.fill()
    # chai
    g=cairo.LinearGradient(270,0,530,0);
    for t,h_ in((0,'#3a1206'),(.25,'#a2450f'),(.45,'#d9822a'),(.7,'#8c350c'),(1,'#2e0e05')): r=hx(h_);g.add_color_stop_rgb(t,r[0]/255,r[1]/255,r[2]/255)
    c.move_to(360,330);c.line_to(440,330);c.line_to(440,450);c.curve_to(440,510,535,520,535,610);c.line_to(535,960);c.curve_to(535,990,520,1000,500,1000);c.line_to(300,1000);c.curve_to(280,1000,265,990,265,960);c.line_to(265,610);c.curve_to(265,520,360,510,360,450);c.close_path();c.set_source(g);c.fill()
    rgb(c,'#7c1712');rrect(c,350,282,100,62,10);c.fill();rgb(c,'#b32a20');c.rectangle(350,300,100,8);c.fill();rgb(c,'#fff0d0',.35);rrect(c,288,600,16,330,8);c.fill()
    rgb(c,'#f2e3bd');c.rectangle(265,660,270,240);c.fill();rgb(c,'#7c1712');c.set_line_width(5);c.rectangle(275,670,250,220);c.stroke()
    # ca
    rgb(c,'#7c1712');c.move_to(320,845);c.curve_to(360,805,430,805,470,843);c.line_to(500,820);c.line_to(494,868);c.line_to(470,847);c.curve_to(430,882,360,882,320,845);c.fill();rgb(c,'#f2e3bd');c.arc(348,840,5,0,7);c.fill()
p.ve(f);p.chu('NƯỚC MẮM',400,92,'SLAB',122,hx('#7a1712'),720);p.chu('Bà Tư',400,212,'LOB',132,hx('#b0461a'),600,sh=(hx('#f5e6c0'),4,4));p.chu('BÀ TƯ',400,716,'SLAB',62,hx('#7c1712'),220);p.chu('cá cơm nguyên chất',400,768,'BC',29,hx('#5a2a16'),230);p.ve(lambda c:(rgb(c,'#7a1712'),c.rectangle(0,1032,W,101),c.fill(),rgb(c,'#e6cf9a'),c.rectangle(0,1032,W,5),c.fill()));p.chu('ĐẬM ĐÀ TỪ 1974',400,1088,'ANT',64,hx('#f6e8c6'),700,track=6,sh=(hx('#3a1206'),4,4));p.cu('qc5')
# 7 ve mot chieu
p=P(W,H,hx('#16303f'))
def f(c):
    g=cairo.LinearGradient(0,0,0,720)
    for t,h_ in((0,'#132738'),(.45,'#5b3a4e'),(.75,'#c8603a'),(1,'#f0b25a')): r=hx(h_);g.add_color_stop_rgb(t,r[0]/255,r[1]/255,r[2]/255)
    c.set_source(g);c.rectangle(0,0,W,720);c.fill();rgb(c,'#f7d79a');c.arc(400,640,150,0,7);c.fill();rgb(c,'#17465a');c.rectangle(0,690,W,240);c.fill()
    for i in range(14): rgb(c,'#f0b25a',.75-.045*i);w_=170-9*i+30*(i%2);c.rectangle(400-w_/2,700+i*14,w_,5);c.fill()
    rgb(c,'#0c1c26');c.move_to(0,700);c.line_to(120,560);c.line_to(200,640);c.line_to(290,600);c.line_to(360,700);c.fill();c.move_to(W,700);c.line_to(700,585);c.line_to(620,650);c.line_to(560,700);c.fill()
    # ray + tau
    c.move_to(330,H);c.line_to(470,820);c.line_to(530,820);c.line_to(800,H);c.fill();rgb(c,'#c9b98f');c.set_line_width(6);c.move_to(420,H);c.line_to(488,820);c.stroke();c.move_to(700,H);c.line_to(512,820);c.stroke()
    rgb(c,'#22323a');rrect(c,392,690,216,190,26);c.fill();rgb(c,'#f7d79a');rrect(c,412,722,82,62,10);c.fill();rrect(c,506,722,82,62,10);c.fill();rgb(c,'#fff6da');c.arc(428,838,15,0,7);c.fill();c.arc(572,838,15,0,7);c.fill();rgb(c,'#8f2a1c');c.rectangle(392,800,216,12);c.fill()
p.ve(f);p.chu('TÀU ĐÊM',400,100,'PFSC',150,hx('#f7e3b8'),710);p.chu('ra biển',400,218,'LOB',92,hx('#f0b25a'));p.ve(lambda c:(rgb(c,'#0c1c26'),c.rectangle(0,985,W,148),c.fill()));p.chu('Khởi hành lúc 0 giờ. Chỉ bán vé một chiều.',400,1036,'PF',42,hx('#f7e3b8'),730);p.chu('Hỏi tại quầy số 0',400,1092,'BC',32,hx('#c98a4a'),track=3);p.cu('qc6')
# ---------------- ngang
W,H=1200,600
p=P(W,H,hx('#d98f8a'))
def f(c):
    rgb(c,'#f0c9b8');c.arc(930,330,250,0,7);c.fill();
    for k,(n,r,col) in enumerate(((9,235,'#b8405a'),(8,190,'#d4647a'),(7,145,'#ea93a0'),(5,100,'#f9c9c8'))):
        for i in range(n):
            t=math.pi+(i+.5)*math.pi/n;c.save();c.translate(930,430);c.rotate(t+math.pi/2);rgb(c,col);c.move_to(0,0);c.curve_to(-r*.34,-r*.35,-r*.25,-r*.8,0,-r);c.curve_to(r*.25,-r*.8,r*.34,-r*.35,0,0);c.fill();rgb(c,'#8c2740',.5);c.set_line_width(2);c.move_to(0,-8);c.line_to(0,-r*.86);c.stroke();c.restore()
    rgb(c,'#e2b04a');c.arc(930,418,26,0,7);c.fill();rgb(c,'#2f6f5c');c.save();c.translate(930,470);c.scale(1,.16);c.arc(0,0,250,0,7);c.restore();c.fill();rgb(c,'#24574a');c.save();c.translate(930,500);c.scale(1,.14);c.arc(0,0,200,0,7);c.restore();c.fill()
p.ve(f);p.chu('XÀ PHÒNG',60,128,'OSW',92,hx('#5c1428'),anchor='lm',track=5);p.chu('Hoa Sen',50,268,'LOB',190,hx('#fff3e4'),640,anchor='lm',sh=(hx('#8c2740'),5,5));p.chu('Sạch đến từng kẽ tay.',60,428,'PFI',58,hx('#5c1428'),600,anchor='lm');p.chu('Kể cả những vết không ai nhìn thấy.',60,500,'BCm',40,hx('#5c1428'),600,anchor='lm');p.cu('qn0')
p=P(W,H,hx('#e4d6b0'))
def f(c):
    rgb(c,'#17191c');c.rectangle(0,0,560,H);c.fill();c.save();c.rectangle(0,0,560,H);c.clip();tia(c,280,300,26,420,'#23272b')
    rgb(c,'#efe6cc');c.move_to(40,300);c.curve_to(160,120,400,120,520,300);c.curve_to(400,480,160,480,40,300);c.fill();rgb(c,'#a4211b');c.arc(280,300,122,0,7);c.fill();rgb(c,'#17191c');c.arc(280,300,88,0,7);c.fill()
    rgb(c,'#e4d6b0');rrect(c,234,262,92,78,12);c.fill();rgb(c,'#17191c');rrect(c,243,274,34,26,4);c.fill();rrect(c,283,274,34,26,4);c.fill();rgb(c,'#a4211b');c.rectangle(234,308,92,6);c.fill();rgb(c,'#fff4cf');c.arc(250,326,7,0,7);c.fill();c.arc(310,326,7,0,7);c.fill()
    rgb(c,'#17191c');c.set_line_width(12)
    for i in range(9): t=math.pi*(1.2+.6*i/8);c.move_to(280+252*math.cos(t),330+205*math.sin(t));c.line_to(280+300*math.cos(t),330+255*math.sin(t));
    rgb(c,'#efe6cc');c.stroke();c.restore()
p.ve(f);p.chu('NHÌN KỸ',596,150,'ANT',168,hx('#a4211b'),570,anchor='lm',track=2);p.chu('TRƯỚC KHI LÊN',596,306,'ANT',98,hx('#17191c'),570,anchor='lm',track=1);p.chu('Nếu có gì khác thường, đứng lại.',598,424,'BC',46,hx('#2c2a26'),570,anchor='lm');p.chu('Nếu nó nhìn lại bạn, đã muộn.',598,488,'PFI',42,hx('#a4211b'),570,anchor='lm');p.cu('qn1')
p=P(W,H,hx('#d8d3c2'));GA='Khởi Hành,Ngầm,Bỏ Hoang,Mất Điện,Ngập Nước,Cũ,Tối,Bảo Trì,Đỏ,Trung Tâm,Hành Lang,Điện,Trống,Sương,Hỏng,Tắt,Sâu,Lạ,Cuối,Thoát'.split(',')
xy=[(90+i*113,250) for i in range(10)]+[(90+(9-i)*113,440) for i in range(10)]
def f(c):
    rgb(c,'#12302b');c.rectangle(0,0,W,112);c.fill();rgb(c,'#a4211b');c.set_line_width(16);c.move_to(*xy[0]);c.line_to(*xy[9]);c.curve_to(1200,250,1200,440,*xy[10]);c.line_to(*xy[19]);c.stroke()
    for i,(x,y) in enumerate(xy): rgb(c,'#17191c');c.arc(x,y,17,0,7);c.fill();rgb(c,'#f4efe0');c.arc(x,y,10,0,7);c.fill()
    rgb(c,'#17191c');c.set_line_width(5)
    for k in range(26): x,y=xy[19];c.line_to(x+R.normal(0,28),y+R.normal(0,24))
    c.stroke()
p.ve(f);p.chu('SƠ ĐỒ TUYẾN',36,56,'ANT',66,hx('#e6dfc6'),anchor='lm',track=3);p.chu('20 ga. Một chiều.',1164,58,'PFI',46,hx('#e2b04a'),anchor='rm')
for i,(x,y) in enumerate(xy): p.chu(GA[i],x,(y-42 if i<10 else y+44)+(14 if i==19 else 0),'BC',27,hx('#23211d'),108)
p.chu('không có ga này',225,546,'HAND',44,hx('#a4211b'),rot=3);p.cu('qn2')
p=P(W,H,hx('#2a1a12'))
def f(c):
    tia(c,320,330,22,900,'#38241a');rgb(c,'#efe2c4');c.save();c.translate(320,490);c.scale(1,.17);c.arc(0,0,250,0,7);c.restore();c.fill();c.move_to(140,280);c.curve_to(150,480,240,500,320,500);c.curve_to(400,500,490,480,500,280);c.fill();c.set_line_width(26);c.arc(500,350,62,-1.3,1.6);c.stroke();rgb(c,'#efe2c4');c.save();c.translate(320,280);c.scale(1,.24);c.arc(0,0,180,0,7);c.restore();c.fill();rgb(c,'#160b06');c.save();c.translate(320,282);c.scale(1,.22);c.arc(0,0,162,0,7);c.restore();c.fill()
    rgb(c,'#efe2c4',.85);c.set_line_width(13);c.set_line_cap(1)
    for x in(240,320,400): c.move_to(x,205);c.curve_to(x-46,160,x+46,130,x,60);c.stroke()
    rgb(c,'#a4211b');c.save();c.translate(320,385);c.scale(1,.6);c.arc(0,0,46,0,7);c.restore();c.fill();rgb(c,'#efe2c4');c.arc(320,385,14,0,7);c.fill()
p.ve(f);p.chu('CÀ PHÊ',620,120,'OSW',96,hx('#d9a24a'),anchor='lm',track=6);p.chu('Thức Trắng',612,258,'LOB',160,hx('#f4e7c8'),560,anchor='lm');p.chu('Đừng ngủ quên trên chuyến cuối.',620,402,'PFI',50,hx('#efe2c4'),550,anchor='lm');p.chu('Bán tại mọi ga, trừ ga cuối',620,480,'BC',38,hx('#b58a52'),550,anchor='lm');p.cu('qn3')
# ---------------- dai trong toa 6:1
W,H=1200,200
D=[('#27496b','#efe6cc','#e2b04a','Bảo hiểm An Tâm','Vì không phải ai cũng về tới nhà.','LOB'),('#8d1a16','#f1dfb6','#f1c66a','KHÔNG TỰA VÀO CỬA','Và đừng nhìn ra cửa sổ khi tàu đang chạy.','ANT'),('#c79a2b','#1c1712','#7a1712','NHƯỜNG GHẾ','cho người già, trẻ em và người không có bóng.','SLAB'),('#1f4b41','#eee3c4','#d98f8a','Xà phòng Hoa Sen','Sạch đến từng kẽ tay.','LOB')]
for i,(b,t,ac,a_,s_,fo) in enumerate(D):
    p=P(W,H,hx(b));p.ve(lambda c:(rgb(c,ac),c.set_line_width(5),c.rectangle(12,12,W-24,H-24),c.stroke(),c.arc(92,100,46,0,7),c.fill(),rgb(c,b),c.arc(92,100,30,0,7),c.fill(),rgb(c,ac),c.arc(92,100,13,0,7),c.fill()));p.chu(a_,168,78,fo,82,hx(t),970,anchor='lm',track=0 if fo=='LOB' else 2);p.chu(s_,170,146,'BC',43,hx(ac if i!=2 else '#1c1712'),970,anchor='lm');p.cu(f'qt{i}',.8,fold=False)
