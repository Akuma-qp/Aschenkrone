import os;WK=os.environ.get('WK','/tmp/work/');FR=os.environ.get('SEX')=='f'
exec(open('/tmp/work/bl/export.py').read());import os;os.makedirs(OUT,exist_ok=True)
D=pickle.load(open(WK+'hum.pkl','rb'));bpy.ops.wm.open_mainfile(filepath=WK+'hum.blend');J=D['J'];BN=D['BN'];WB=D['WB'];B0=D['B0'];tr=cKDTree(B0);trB=cKDTree(D['B'])
def wfrom(p,k,t=tr):
    d,i=t.query(p,k=max(k,2));w=1/(d+.012)**1.5;w/=w.sum(1,keepdims=True);return (WB[i]*w[...,None]).sum(1)
parts=[];NAME=('kleid' if FR else 'kleid_m') if os.environ.get('KL') else 'frau' if FR else 'mensch'
for n,reg,k in(('head',0,3),('hands',0,2),('eyes',3,1),('tunika',1,24),('hose',2,14),('stiefel',6,10),('guertel',7,60),('schnalle',3,60),('beutel',3,60)):
    if n=='stiefel' and os.environ.get('KL'):   # Schaft unter dem Kleid schlanker, sonst sticht er beim Gehen durch den Saum
        for v_ in bpy.data.objects['stiefel_low'].data.vertices:
            a_=np.array(J['joint-l-ankle'])*[np.sign(v_.co.x),1,1];t_=float(np.clip((v_.co.z+.68)/.08,0,1))*.55;v_.co.x+=(a_[0]-v_.co.x)*t_;v_.co.y+=(a_[1]-v_.co.y)*t_
    vi,p,nr,tg,uv,T=split(bpy.data.objects[n+'_low']);W=wfrom(p,k,trB if n=='hands' else tr)
    if n=='eyes':W=np.zeros((len(p),19));W[:,BN.index('head')]=1
    if n=='hands':
        W=np.where((W[:,11]+W[:,12]>.5)[:,None],W,W)
    if n in('schnalle','beutel'):W[:]=W.mean(0)
    if n=='tunika':  # Saum: Beine ziehen nur teilweise mit
        q=p[:,2]<.17;f=np.clip((.16-p[:,2])/.17,0,1)*.97;W0=W.copy();th=np.zeros_like(W);x=np.clip(p[:,0]/.06,-1,1)*.5+.5;th[:,BN.index('thigh_l')]=x;th[:,BN.index('thigh_r')]=1-x;pe=np.zeros_like(W);pe[:,0]=1
        if os.environ.get('KL'):   # langes Kleid: unterhalb der Knie ziehen die Unterschenkel mit, zur Mitte hin weich gemischt
            ca=np.zeros_like(W);x2=np.clip(p[:,0]/.07,-1,1)*.5+.5;ca[:,BN.index('calf_l')]=x2;ca[:,BN.index('calf_r')]=1-x2;kz=np.clip((-.30-p[:,2])/.25,0,1)[:,None]*.85;th=th*(1-kz)+ca*kz;f=f*.96
        W[q]=(pe*(1-f[:,None])+th*f[:,None])[q]
    r=np.full(len(p),reg)
    if n=='eyes':r=np.where(p[:,0]>0,9,5)   # linkes und rechtes Auge getrennt färbbar
    if n=='hose' and os.environ.get('KL'):continue
    j,w=top4(W);tg2=np.c_[yup(tg[:,:3]),tg[:,3]];parts.append((n,yup(p),yup(nr),tg2,np.c_[uv[:,0],1-uv[:,1]],r,j,w,T))
c=D['cards'];V,N,U,Fc=c['V'],c['N'],c['UV'],c['F'];pt=c['part'];U=np.c_[.75+U[:,0]*.25,1-U[:,1]*.5]
N=N.copy();kb=np.unique(Fc[pt=='bart']).astype(int);N[kb]=N[kb]*[1,1,.4]+[0,-.1,.45];N/=np.linalg.norm(N,axis=1,keepdims=True)
for n in('haar','braue') if FR else ('haar','braue','bart'):
    f=Fc[pt==n];ids,inv=np.unique(f,return_inverse=True);f=inv.reshape(f.shape);T=np.r_[f[:,[0,1,2]],f[:,[0,2,3]]];W=np.zeros((len(ids),19));W[:,BN.index('head')]=1
    if n=='bart':W=wfrom(V[ids],8)
    if n=='haar' and FR:k_=np.clip((V[ids][:,2]-.62)/.09,0,1)[:,None];W=W*k_+wfrom(V[ids],8,trB)*(1-k_)
    j,w=top4(W);tg=np.tile([1.,0,0,1],(len(ids),1));parts.append((n,yup(V[ids]),yup(N[ids]),tg,U[ids],np.full(len(ids),8 if n=='braue' else 4),j,w,T))
bo=pickle.load(open(WK+'borten.pkl','rb'));VV=[];NN=[];UU=[];TT=[];TG=[];b0=0
for p,nn,iw,w,t in bo:
    n=len(p);tgx=np.gradient(p,axis=0);tgx/=np.linalg.norm(tgx,axis=1,keepdims=True)
    for r,(a,h,v) in enumerate([(-.0025,-.002,0),(-.0025,.0035,.06),(w*.5,.0052,.5),(w,.0035,.94),(w,-.002,1)]):
        VV.append(p+iw*a+nn*h);q=nn+iw*[-.9,-.4,0,.4,.9][r];NN.append(q/np.linalg.norm(q,axis=1,keepdims=True));UU.append(np.c_[.5+(.0+(np.abs((t*.5)%2-1)))*.25,np.full(n,.76+v*.05)]);TG.append(np.c_[yup(tgx),np.ones(n)])
    for r in range(4):
        for k in range(n-1):a=b0+r*n+k;c1=a+1;d=a+n;f2=np.array([[a,c1,d+1],[a,d+1,d]]);TT+=f2.tolist()
    b0+=5*n
VV=np.concatenate(VV);NN=np.concatenate(NN);TT=np.array(TT);nf=np.cross(VV[TT[:,1]]-VV[TT[:,0]],VV[TT[:,2]]-VV[TT[:,0]]);bad=(nf*NN[TT[:,0]]).sum(1)<0;TT[bad]=TT[bad][:,[0,2,1]]
W=np.zeros((len(VV),19));tu=[x for x in parts if x[0]=='tunika'][0];kt=cKDTree(tu[1]);dd,ii=kt.query(yup(VV),k=4);full=np.zeros((len(tu[1]),19));np.put_along_axis(full,tu[6],tu[7],1);W=full[ii].mean(1);j,w=top4(W)
parts.insert(4,('borte',yup(VV),yup(NN),np.concatenate(TG),np.concatenate(UU),np.full(len(VV),1),j,w,TT))
base=[x for x in parts if x[0] not in('haar','braue','bart')];
jt=lambda n:yup(J['joint-'+n]).round(4).tolist()
sd=lambda n:{'l':jt('l-'+n),'r':jt('r-'+n)}
low=min(x[1][:,1].min() for x in parts);hpalm={s:yup((J['joint-%s-finger-3-1'%s]*.75+J['joint-%s-hand'%s]*.25)).round(4).tolist() for s in'lr'}
meta=dict(boden=round(float(low),4),j=dict(pelvis=jt('pelvis'),spine=jt('spine-3') if 'joint-spine-3' in J else jt('pelvis'),chest=jt('spine-2') if 'joint-spine-2' in J else jt('neck'),neck=jt('neck'),head=jt('head'),clav=sd('clavicle'),uarm=sd('shoulder'),larm=sd('elbow'),hand=sd('hand'),thigh=sd('upper-leg'),calf=sd('knee'),foot=sd('ankle'),palm=hpalm),auge=yup(D['ey']).round(4).tolist())
pack(OUT+NAME+'.bin',base+[x for x in parts if x[0] in('braue','haar','bart')],BN,meta)
# Texturen: Farbe*Verdeckung, Relief xy + Deckkraft
rng=np.random.default_rng(3)
f=np.array(Image.open(WK+'hum_farbe.png').convert('RGB')).astype(np.float32);ao=np.array(Image.open(WK+'hum_ao.png').convert('L').filter(ImageFilter.GaussianBlur(1.6))).astype(np.float32)/255;n=np.array(Image.open(WK+'hum_normal.png').convert('RGB'))
aos=np.where((np.mgrid[0:1024,0:1024][0]<512)&(np.mgrid[0:1024,0:1024][1]<512),.62+.38*ao,.38+.62*ao);f*=aos[...,None];n[...,2]=255
# Iris
H=1024;ex0,ey0,s=int(.75*H),0,128;yy,xx=np.mgrid[0:s,0:s];x=(xx+.5)/s-.5;y=(yy+.5)/s-.5;r=np.hypot(x,y)/30;an=np.arctan2(y,x)  # Meter
R=.0062;ir=np.clip((R-r)/.0004,0,1);fib=.75+.25*np.sin(an*37+np.sin(an*11)*2)*np.clip(r/R,0,1);cI=np.stack([np.full_like(r,96),np.full_like(r,120),np.full_like(r,140)],-1)*fib[...,None]*(1.25-.75*np.clip((r/R-.72)/.28,0,1))[...,None];pu=np.clip((.0024-r)/.0003,0,1)[...,None];cI=cI*(1-pu)+8*pu
blk=f[ey0:ey0+s,ex0:ex0+s];blk[:]=blk*0+np.array([212,203,194])*np.clip(1.12-r/.016,.45,1)[...,None];blk[:]=blk*(1-ir[...,None])+cI*ir[...,None];gl=np.clip((.0011-np.hypot(x/30+.0017,y/30+.0022))/.0004,0,1)[...,None];blk[:]=blk*(1-gl)+250*gl;blk*=np.clip(.35+(y/30+.0115)/.009,.35,1)[...,None]
# Brettchenborte: gewebtes Rautenmuster
yy,xx=np.mgrid[0:52,0:256];yy=yy/51;u=xx/32.;q=np.abs((u%2)-1)+np.abs(yy-.5)*2;pat=np.where((yy<.14)|(yy>.86),.62,np.where((q>.62)&(q<.95),1.12,np.where(q<.34,1.12,.46)));pat=pat*(.88+.12*np.sin(xx*2.1))*(.9+.1*np.sin(yy*90));f[778:830,512:768]=(pat*200)[...,None];n[778:830,512:768]=[128,128,255]
# Haarsträhnen: 8 Büschel je 32 px breit
x0=768;h=512;A=np.zeros((h,256));Cc=np.full((h,256),70.)
for c in range(8):
    for k in range(46):
        x=c*32+16+rng.normal(0,6.2);dx=rng.normal(0,3.2);ln=h*(.62+.38*rng.random());st=rng.random()*h*.10;br=rng.uniform(120,235);wd=rng.uniform(.8,1.7);ph=rng.random()*6
        for yv in range(int(st),int(min(h,st+ln))):
            t=yv/h;cx=x+dx*t*t*2+np.sin(t*5+ph)*1.1;cx=np.clip(cx,c*32+2,c*32+29.5);w=wd*(1-t**3*.75);i0=int(cx-2);ii=np.arange(max(c*32,i0),min(c*32+32,i0+5));a=np.clip(w-np.abs(ii+.5-cx)+.35,0,1);m=a>A[yv,ii]*.6;Cc[yv,ii]=np.where(m,br*(.62+.38*min(1,t*2.5)),Cc[yv,ii]);A[yv,ii]=np.maximum(A[yv,ii],a)
f[H-h:H,x0:]=Cc[...,None];n[H-h:H,x0:,:2]=128;n[H-h:H,x0:,2]=np.clip(A*255,0,255)
Image.fromarray(np.clip(f,0,255).astype(np.uint8)).save(OUT+NAME+'_f.webp',quality=88,method=6);Image.fromarray(n).save(OUT+NAME+'_n.webp',quality=90,method=6);Image.fromarray(np.clip(f,0,255).astype(np.uint8)).save(WK+'hum_final.png')
