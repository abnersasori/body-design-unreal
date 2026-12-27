from malla import *
import zlib
H=np.array([-2.1,3.1]); Kn=np.array([-3.4,-39.2]); An=np.array([-2.,-79.2])
FE=(586,691); TI=(587,609,692,713); RO=(602,707)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def R(p,a): return np.stack([p[...,0]*np.cos(a)-p[...,1]*np.sin(a),p[...,0]*np.sin(a)+p[...,1]*np.cos(a)],-1)
def cadena(t,m,c,f):
    k=H+R(Kn-H,m); a=k+R(An-Kn,c); return k,a
def pose(p,k,s,q):   # q: tronco, muslo I, caña I, pie I, muslo D, caña D, pie D (rad)
    x,y,z=p.T; iz=x>0; T=q[0]; m,c,f=[np.where(iz,q[1+i],q[4+i]) for i in range(3)]; ax=abs(x)
    wh=1-ss(-5,5,z-(-8+(ax-2)*1.45)); wh=np.where((ax>19)|(s=='viscera'),0,wh); wk=ss(-35,-43.5,z); wa=ss(-75,-81,z)
    if s=='hueso':
        fe=np.isin(k,FE); ti=np.isin(k,TI); ro=np.isin(k,RO); pie=(z<-70)&~ti; pie=np.isin(k,np.unique(k[pie])); wh=np.where(fe|ti|ro|pie,1,0); wk=np.where(ti|pie,1,np.where(ro,.6,0)); wa=np.where(pie,1,0)
    g=p[:,1:]; kI,aI=cadena(T,q[1],q[2],q[3]); kD,aD=cadena(T,q[4],q[5],q[6]); K=np.where(iz[:,None],kI,kD); A=np.where(iz[:,None],aI,aD)
    r=H+R(g-H,T+(m-T)*wh); r=np.where((wk>0)[:,None],K+R(g-Kn,m+(c-m)*wk),r); r=np.where((wa>0)[:,None],A+R(g-An,c+(f-c)*wa),r)
    return np.c_[x,r]
BO=[('p',0,(-7.5,-85.8)),('p',0,(13,-85.8))]
def apoya(q):  # sube o baja todo hasta que lo más bajo toque el suelo
    lo=[]
    for i in (1,4):
        k,a=cadena(q[0],*q[i:i+3]); lo+= [ (k+R(np.array([3.,0.]),q[i]))[1]-5.5] + [ (a+R(np.array(b)-An,q[i+2]))[1] for b in ((-8.5,-85.8),(13.5,-85.8)) ]
    for c,r in (((-2.5,2.),11.5),((-1.,48.),12.5),((-1.,76.),10.5)): lo.append((H+R(np.array(c)-H,q[0]))[1]-r)
    return -85.8-min(lo)
def png(n,a):
    a=(np.clip(a,0,1)*255).astype(np.uint8); h,w,_=a.shape; r=b''.join(b'\0'+a[i].tobytes() for i in range(h)); c=lambda t,d: struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    open(n,'wb').write(b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+c(b'IDAT',zlib.compress(r))+c(b'IEND',b''))
def pinta(sis,q,giro,W=520):
    q=np.radians(q); dz=apoya(q); Z=np.full((W,W),-1e9); I=np.zeros((W,W,3)); mn=1e9
    for s,col in sis:
        p,k,t=carga(s); d=pose(p,k,s,q); d[:,2]+=dz; mn=min(mn,d[:,2].min()); a=np.radians(giro); 
        for rep in range(6 if s!='piel' else 14):
            w=np.random.default_rng(rep).dirichlet([1,1,1],len(t))[:,:,None]; P=(d[t]*w).sum(1); n=np.cross(d[t[:,1]]-d[t[:,0]],d[t[:,2]]-d[t[:,0]]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
            u=P[:,1]*np.cos(a)+P[:,0]*np.sin(a); h=P[:,0]*np.cos(a)-P[:,1]*np.sin(a); nn=abs(n[:,0]*np.cos(a)-n[:,1]*np.sin(a)); X=((u/210+.5)*W).astype(int); Y=((.5-P[:,2]/210)*W).astype(int); ok=(X>=0)&(X<W)&(Y>=0)&(Y<W); X,Y,h,nn=X[ok],Y[ok],h[ok],nn[ok]; o=np.argsort(h); X,Y,h,nn=X[o],Y[o],h[o],nn[o]; m=h>Z[Y,X]; Z[Y[m],X[m]]=h[m]; I[Y[m],X[m]]=np.array(col)*(.25+.75*nn[m][:,None])
    I[int((.5+85.8/210)*W)]=.6; print(giro,'mas bajo',round(mn+85.8,2)); return I
if __name__=='__main__':
    Q=[[0,1.7,-6.9,.3,1.7,-6.9,.3],[8.1,-4.4,-72.9,-31.1,-6.9,-71.9,-30.2],[-6.5,-9.4,-108.3,-80,-6.8,-93.7,-136],[-87.3,-85.4,-102.7,-97.5,-85.3,-91.9,-133.2]]
    M=[('hueso',(1,.9,.7)),('musculo',(.8,.15,.15)),('union',(.8,.8,.8)),('fascia',(.8,.8,.75))]
    png('ver.png',np.concatenate([np.concatenate([pinta(M,q,0) for q in Q],1),np.concatenate([pinta(M[:1],q,35) for q in Q],1),np.concatenate([pinta([('piel',(.9,.7,.6))],q,35) for q in Q],1)],0))
