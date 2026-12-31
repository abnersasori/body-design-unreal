# La célula del músculo del corazón, a dos escalas y con proporciones reales. Sale: celula.glb (1 µm = 1 mm) y dentro.glb (1 µm = 1 cm).
# Medidas usadas (µm): célula 120 x 25 x 16; sarcómero 2,15; miofibrilla 1,0; mitocondria 1,8 x 0,6; túbulo T 0,25 en cada línea Z;
# retículo 0,06; hendidura con el túbulo 0,015 (aquí pegada); núcleo 14 x 6; capilar 6; glóbulo rojo 7,5 x 2 deformado al pasar.
# El lugar exacto de cada mitocondria y cada tubo es supuesto (azar con semilla fija); el patrón y las medidas no.
import json,struct,numpy as np
rg=np.random.default_rng(4); SL=2.15; norm=lambda a:a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12)
class M:
    def __init__(s): s.V=[];s.F=[];s.U=[];s.W=[];s.n=0
    def mete(s,v,f,k,w=None,i=0): s.V.append(v);s.F.append(f+s.n);s.U.append(np.tile([k,i],(len(v),1)));s.W.append(np.zeros((len(v),2)) if w is None else w);s.n+=len(v)
def rej(a,b,cer=False):   # caras de una rejilla a x b; cer: cierra en b
    I=np.arange(a*b).reshape(a,b); J=np.roll(I,-1,1) if cer else I[:,1:]; K=I if cer else I[:,:-1]; q=lambda x:x.ravel()
    return np.r_[np.c_[q(K[:-1]),q(J[1:]),q(K[1:])],np.c_[q(K[:-1]),q(J[:-1]),q(J[1:])]]
def tubo(P,r,n=8,tapa=True):
    P=np.asarray(P,float); r=np.broadcast_to(r,(len(P),)).astype(float)
    if tapa: P=np.r_[P[:1],P,P[-1:]]; r=np.r_[0,r,0]
    t=norm(np.gradient(P[1:-1] if tapa else P,axis=0)); t=np.r_[t[:1],t,t[-1:]] if tapa else t; u=np.cross(t,[.21,.31,.93]); k=np.linalg.norm(u,axis=1)<.1; u[k]=np.cross(t[k],[0,1,0]); u=norm(u); w=np.cross(t,u); g=np.linspace(0,2*np.pi,n,endpoint=False)
    return (P[:,None]+(u[:,None]*np.cos(g)[None,:,None]+w[:,None]*np.sin(g)[None,:,None])*r[:,None,None]).reshape(-1,3),rej(len(P),n,True)
def bola(c,r,n=14,m=10,ex=1.):
    a=np.linspace(0,np.pi,m); g=np.linspace(0,2*np.pi,n,endpoint=False); x=-np.cos(a); s=np.sin(a)**ex; v=np.stack([np.repeat(x,n),(s[:,None]*np.cos(g)).ravel(),(s[:,None]*np.sin(g)).ravel()],1)*r+c; return v,rej(m,n,True)
def guarda(m,arch,esc):
    v=np.vstack(m.V)*esc; f=np.vstack(m.F); u=np.vstack(m.U); w=np.vstack(m.W); n=np.zeros_like(v); t=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); [np.add.at(n,f[:,k],t) for k in range(3)]; n=norm(n)
    g=lambda a:a[:,[0,2,1]]; b=b'';bv=[];ac=[];AT={}
    for k,a in dict(POSITION=g(v/100),NORMAL=g(n),TEXCOORD_0=u,TEXCOORD_1=w).items():
        a=np.ascontiguousarray(a,'<f4'); AT[k]=len(ac); bv.append(dict(buffer=0,byteOffset=len(b),byteLength=a.nbytes)); q=dict(bufferView=len(bv)-1,componentType=5126,count=len(a),type='VEC%d'%a.shape[1])
        if k=='POSITION': q.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        ac.append(q); b+=a.tobytes()
    ff=np.ascontiguousarray(f[:,::-1],'<u4'); bv.append(dict(buffer=0,byteOffset=len(b),byteLength=ff.nbytes)); ac.append(dict(bufferView=len(bv)-1,componentType=5125,count=ff.size,type='SCALAR')); b+=ff.tobytes(); no=arch[:-4]
    J=json.dumps(dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name=no)],meshes=[dict(name=no,primitives=[dict(attributes=AT,indices=len(ac)-1)])],accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(b))])).encode(); J+=b' '*(-len(J)%4)
    open(arch,'wb').write(struct.pack('<III',0x46546C67,2,28+len(J)+len(b))+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',len(b),0x4E4942)+b); print(arch,len(v),'puntos',len(f),'triangulos, caja cm',v.min(0).round(1),v.max(0).round(1)); return v,f,u,n
# ---------- dentro: 5 sarcómeros ----------
D=M(); NS=5; LX=NS*SL; X0=-LX/2; pas=1.42; fib=[]
for j in range(-3,4):
    for k in range(-2,3): fib.append((j*pas+(k%2)*pas/2,k*pas*.866))
fib=[(y,z) for y,z in fib if abs(y)<4.6]
# corte en escalera: la esquina de delante y arriba se quita por capas
fin=lambda y,z: X0+LX*(1. if z<-.6 or y<-1.2 else .80 if z<.6 else .62 if y<.6 else .42)
for i,(y,z) in enumerate(fib):
    x1=fin(y,z)-.15*(y>0); n=int((x1-X0)/.09); x=np.linspace(X0,x1,n); g=np.linspace(0,2*np.pi,22,endpoint=False); f0=rg.uniform(0,6.3,3)
    r=.5*(1+.07*np.sin(3*g+f0[0])+.05*np.sin(5*g+f0[1]))[None]*(1-.05*np.exp(-((((x-X0)/SL)%1-0)/.05)**2)-.05*np.exp(-((((x-X0)/SL)%1-1)/.05)**2))[:,None]
    v=np.stack([np.repeat(x,22),(y+r*np.cos(g)).ravel(),(z+r*np.sin(g)).ravel()],1); D.mete(v,rej(n,22,True)[:,::-1],0,np.c_[(v[:,0]-X0)/SL,np.ones(len(v))],i)
    for xe,s in ((X0,1),(x1,-1)):   # corte transversal: discos con el punteado de los filamentos
        q=np.linspace(0,1,9); rr=(r[0] if s>0 else r[-1]); v=np.stack([np.full(9*22,xe),(y+q[:,None]*rr*np.cos(g)).ravel(),(z+q[:,None]*rr*np.sin(g)).ravel()],1); D.mete(v,rej(9,22,True)[:,::s],0,np.c_[np.full(len(v),(xe-X0)/SL),np.zeros(len(v))],i)
# mitocondrias: en los huecos entre miofibrillas, más o menos una por sarcómero
hue=[(y+pas/2,z+pas*.29) for y,z in fib]+[(y,z+pas*.577) for y,z in fib]
hue=[h for h in hue if min(np.hypot(h[0]-y,h[1]-z) for y,z in fib)>.7]
def mito(c,L,r,abre=False,i=0):
    a=np.linspace(0,np.pi,26); n=20; x=-np.cos(a)*L/2; s=np.minimum(1,np.sin(a)**.55*1.02); g=np.linspace(0,2*np.pi,n,endpoint=False) if not abre else np.linspace(np.pi*.08,np.pi*1.42,n)
    for q,kk in ((1.,1),(.9,2)) if abre else ((1.,1),):
        rr=r*q*s[:,None]*(1+.06*np.sin(x*3.1+c[0]))[:,None]; v=np.stack([np.repeat(x*q,n),(rr*np.cos(g)).ravel(),(rr*np.sin(g)).ravel()],1)+c; D.mete(v,rej(26,n,not abre)[:,::-1],kk,None,i)
    if abre:   # crestas: láminas plegadas que cruzan casi todo el ancho
        for x_ in np.arange(-L/2+.12,L/2-.08,.105):
            R=r*.88*np.sqrt(max(.05,1-(2*x_/L)**4)); p=np.linspace(-1,1,12); q=np.linspace(-1,1,12); A,B=np.meshgrid(p,q,indexing='ij'); k=np.sqrt(np.clip(1-A**2/2,0,1)); m=np.sqrt(np.clip(1-B**2/2,0,1)); Y=A*m*R; Z=B*k*R; dx=.03*np.sin(4*A+x_*20)
            for s_ in (-1,1): v=np.stack([(x_+dx+s_*.014).ravel(),Y.ravel(),Z.ravel()],1)+c; D.mete(v,rej(12,12)[:,::s_],2,None,i)
cap=0
for y,z in hue:
    for s in range(NS):
        xc=X0+(s+.5)*SL+rg.normal(0,.12); lim=fin(y,z)
        if xc+.9>lim or rg.random()<.12: continue
        mito(np.array([xc,y+rg.normal(0,.03),z+rg.normal(0,.03)]),rg.uniform(1.5,1.95),rg.uniform(.27,.34),False,cap); cap+=1
for c in ((X0+LX*.62+1.15,.72,1.35),(X0+LX*.80+1.0,2.15,.35)): mito(np.array(c),2.1,.42,True,cap); cap+=1
# túbulos T: en cada línea Z entran desde la membrana (arriba) y rodean las miofibrillas
ZT=2.5*pas*.866+.35
for s in range(NS+1):
    x=X0+s*SL
    for j in range(-3,4):
        y=j*pas+pas/2*.98
        if abs(y)>4.4: continue
        pz=np.linspace(ZT,-2.6,26); py=y+.33*np.sin((pz)/(pas*.866)*np.pi+.5)*1.; ok=np.array([x<=fin(yy,zz)+.05 for yy,zz in zip(py,pz)])
        if ok.sum()<6: continue
        P=np.c_[np.full(26,x)+.03*np.sin(pz*2+j),py,pz][ok]; D.mete(*tubo(P,.115,10),3)
        for k in range(-2,3):
            z=(k+.5)*pas*.866
            if x>fin(y+.5,z) or j==3: continue
            q=np.linspace(0,1,10); P=np.c_[np.full(10,x),y+q*pas,z+.22*np.sin(q*np.pi)*(-1)**k]; D.mete(*tubo(P,.075,8),3)
# retículo: red de tubos finos alrededor de las miofibrillas que se ven; cisternas pegadas al túbulo T en cada línea Z
for i,(y,z) in enumerate(fib):
    x1=fin(y,z)
    if not(z>.5 or y>1.5): continue
    for s in range(NS):
        a=X0+s*SL
        if a+SL>x1: continue
        rr=.56; th=np.linspace(0,2*np.pi,9,endpoint=False)+rg.uniform(0,.5)
        for t in th:
            q=np.linspace(0,1,16); w=t+.30*np.sin(q*2*np.pi*rg.choice([1,2])+rg.uniform(0,6)); P=np.c_[a+.13+q*(SL-.26),y+rr*np.cos(w),z+rr*np.sin(w)]; D.mete(*tubo(P,.030,6),4)
        for xq in (.3,.5,.7):
            w=np.linspace(0,2*np.pi,30); P=np.c_[a+SL*xq+.06*np.sin(3*w+s),y+rr*np.cos(w),z+rr*np.sin(w)]; D.mete(*tubo(P,.027,6),4)
        for xq in (a+.14,a+SL-.14):
            for t in th[::2]: v,f=bola(np.zeros(3),1.,12,8); v=v*[.05,.17,.075]; c_,s_=np.cos(t+np.pi/2),np.sin(t+np.pi/2); v=np.c_[v[:,0]+xq,y+rr*np.cos(t)+v[:,1]*c_-v[:,2]*s_,z+rr*np.sin(t)+v[:,1]*s_+v[:,2]*c_]; D.mete(v,f[:,::-1],5)
# membrana: techo con las bocas de los túbulos, recortada para ver
nx,ny=150,90; x=np.linspace(X0,X0+LX*.44,nx); y=np.linspace(-4.9,4.9,ny); A,B=np.meshgrid(x,y,indexing='ij'); hoy=np.zeros_like(A)
for s in range(NS+1):
    for j in range(-3,4):
        d=np.hypot(A-(X0+s*SL),B-(j*pas+pas*.49+.33*np.sin(ZT/(pas*.866)*np.pi+.5))); hoy=np.maximum(hoy,np.exp(-(d/.17)**2))
for s_ in (0,1): v=np.stack([A.ravel(),B.ravel(),(ZT+.10+.05*np.cos((A-X0)/SL*2*np.pi)*-1-.30*hoy-.035*s_).ravel()],1); D.mete(v,rej(nx,ny)[:,::1 if s_ else -1],6)
d=guarda(D,'dentro.glb',1.); print('mitocondrias',cap,'miofibrillas',len(fib))
# ---------- célula entera ----------
C=M(); n=96; g=np.linspace(0,2*np.pi,n,endpoint=False)
def sec(g,a,b,e=.72): return np.sign(np.cos(g))*np.abs(np.cos(g))**e*a,np.sign(np.sin(g))*np.abs(np.sin(g))**e*b
def cel(x0,x1,cy,cz,a,b,i,corta=None,sem=0.):
    x=np.unique(np.r_[np.linspace(0,.1,40),np.linspace(.1,.9,110),np.linspace(.9,1,40)]); m=len(x); Y,Z=sec(g,1,1); f=1+.05*np.sin(5*x+sem)+.035*np.sin(11*x+2*sem); ang=.05*np.sin(3*g+sem)
    A=a*f[:,None]*(1+ang)*(1-.10*np.abs(2*x-1)[:,None]**6); B_=b*f[::-1][:,None]*(1+ang)*(1-.10*np.abs(2*x-1)[:,None]**6)
    yy=A*Y; zz=B_*Z
    # los extremos son escalones: el disco intercalar
    esc0=lambda q:np.floor(q)+.5+.5*np.tanh(((q%1)-.5)*9)/np.tanh(4.5); esc=lambda y,z: 2.4*esc0(1.2*np.sin(y*.30+1)+1.0*np.cos(z*.38)); e0,e1=esc(yy,zz),esc(yy,zz); r0,r1=np.clip(1-x/.09,0,1)[:,None],np.clip(1-(1-x)/.09,0,1)[:,None]; xx=x0+(x1-x0)*x[:,None]+e0[:1]*r0**1.5+e1[-1:]*r1**1.5
    v=np.stack([xx,yy+cy+2.2*np.sin(x*2.4+sem)[:,None]*(sem>0),zz+cz],-1); idx=np.ones((m,n),bool)
    F=rej(m,n,True)[:,::-1]
    if corta:
        k=(x>corta[0])&(x<corta[1]); q=(g<np.pi*.5); quita=(k[:,None]&q[None]).ravel(); F=F[~quita[F].all(1)]
        # caras del corte: planos y=cy y z=cz
        ks=np.where(k)[0]; 
        for pl in (0,1):
            t=np.linspace(0,1,40); j=n//4 if pl==0 else 0; bo=v[ks,j]; ce=np.c_[bo[:,0],np.full(len(ks),cy),np.full(len(ks),cz)]; P=ce[:,None]+(bo-ce)[:,None]*t[None,:,None]; W=np.c_[P.reshape(-1,3)[:,0]/SL,np.linalg.norm((P-ce[:,None]).reshape(-1,3),axis=1)]; C.mete(P.reshape(-1,3),rej(len(ks),40)[:,::1 if pl else -1],8,W,i)
        for ex in (ks[0],ks[-1]):   # las dos paredes que cruzan la célula
            jj=np.arange(0,n//4+1); t=np.linspace(0,1,24); bo=v[ex,jj]; ce=np.array([bo[:,0].mean(),cy,cz]); P=np.stack([np.full((24,len(jj)),ce[0]),cy+(bo[None,:,1]-cy)*t[:,None],cz+(bo[None,:,2]-cz)*t[:,None]],-1); C.mete(P.reshape(-1,3),rej(24,len(jj)),8,np.c_[P.reshape(-1,3)[:,1]*0-9,P.reshape(-1,3)[:,1]],i)
    v=v.reshape(-1,3); C.mete(v,F,12,np.c_[v[:,0]/SL,np.zeros(len(v))],i)
    for e,s_ in ((0,1),(m-1,-1)):   # disco intercalar
        t=np.linspace(0,1,30); bo=np.stack([yy[e],zz[e]],-1); P=bo[None]*t[:,None,None]; sx=(x0 if e==0 else x1)+esc(P[...,0],P[...,1]); V=np.stack([sx,P[...,0]+(v.reshape(m,n,3)[e,:,1]-yy[e])[None],P[...,1]+cz],-1); C.mete(V.reshape(-1,3),rej(30,n,True)[:,::s_],11,None,i)
cel(-60,60,0,0,12.5,8,0,(.30,.72)); cel(-178,-60.8,0,0,11.5,7.5,1,None,1.3); cel(60.8,176,0,0,12,7.6,2,None,2.4); cel(-120,-8,-27,-2,12,8,3,None,3.7); cel(-7,112,-27,-2,11.5,8,4,None,5.2)
C.mete(*[q[:,::-1] if k else q for k,q in enumerate(bola(np.array([0.,1.2,1.0]),np.array([7.,3.2,3.]),40,26))],7,None,0)
# capilar abierto, con los glóbulos en fila y deformados
x=np.linspace(-170,170,120); gg=np.linspace(np.pi*.62,np.pi*2.02,30); cy,cz=17.5,-5.5
for r_,s_ in ((3.0,1),(3.45,-1)): v=np.stack([np.repeat(x,30),(cy+1.2*np.sin(x*.03)[:,None]+r_*np.cos(gg)[None]).ravel(),(cz+r_*np.sin(gg)[None]+0*x[:,None]).ravel()],1); C.mete(v,rej(120,30)[:,::s_],9)
for xc in np.arange(-160,165,17.): 
    xc+=rg.uniform(-3,3); a=np.linspace(0,np.pi,24); r_=2.75*np.sin(a)**.7; xx=np.where(a<np.pi/2,-1.1+2.6*(1-np.sin(a)**2)*-1*.35,3.4*(np.sin(a)**2*-1+1)**.8*1.0)
    xx=np.r_[np.linspace(0,1,12)**2*-3.2+1.8,np.linspace(-1.4,3.2,12)[:12]]; r_=np.r_[np.linspace(0,1,12)*2.1,np.sqrt(np.clip(1-np.linspace(-.65,1,12)**2,0,1))*2.75]
    v=np.stack([np.repeat(xx,20),(r_[:,None]*np.cos(g[:20*4:4]*96/80)).ravel(),(r_[:,None]*np.sin(g[:80:4]*96/80)).ravel()],1)+[xc,cy+1.2*np.sin(xc*.03),cz]; C.mete(v,rej(24,20,True)[:,::-1],10)
c_=guarda(C,'celula.glb',.1)
# vista previa
from PIL import Image,ImageDraw
COL={0:(196,96,88),1:(214,150,70),2:(240,196,110),3:(90,150,215),4:(120,190,150),5:(245,215,90),6:(225,190,170),7:(110,90,170),8:(205,110,100),9:(200,90,90),10:(170,25,30),11:(90,70,60),12:(190,110,100)}
im=Image.new('RGB',(1800,1500),(16,16,20)); dr=ImageDraw.Draw(im)
for (v,f,u,nn),cen,k,alt in ((c_,(-1.,-.2,0),110,350),(c_,(0,-.6,0),75,1130)):
    ya,pa=np.radians(62),np.radians(28); w=np.array([-np.cos(ya)*np.cos(pa),-np.sin(ya)*np.cos(pa),-np.sin(pa)]); ri=norm(np.cross(w,[0,0,1.])); up=np.cross(ri,w); q=v-cen; x_=900+q@ri*k; y_=alt-q@up*k; z_=(q@w)[f].mean(1); N=norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])); s=.3+.7*np.clip(N@norm(np.array([.3,.7,.7])),0,1)
    for i in np.argsort(-z_): 
        if N[i]@w<0.05: dr.polygon([(x_[j],y_[j]) for j in f[i]],fill=tuple(int(c*s[i]) for c in COL[int(u[f[i,0],0])]))
im.save('%USERPROFILE%/AppData/Local/Temp/claude/s/209094506157/scratchpad/est/cel.png')
