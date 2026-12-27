# Mide el corazon entero de una carpeta de mallas:  python mide_corazon.py [malla | malla/lleno]
# Grosor = distancia desde la cara interna, siguiendo la normal hacia fuera, hasta salir del musculo.
import sys,os,json,numpy as np
from rejilla import Rejilla
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
def lee(p):
    V=[];F=[]
    for l in open(p):
        if l[:2]=='v ': V.append(l.split()[1:4])
        elif l[0]=='f': F.append([x.split('/')[0] for x in l.split()[1:4]])
    return np.array(V,float),np.array(F,int)-1
vol=lambda v,f:abs(np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()/6)
def normales(v,f):
    N=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);n=np.zeros_like(v)
    for k in range(3): np.add.at(n,f[:,k],N)
    n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
    return n*np.sign((v[f[:,0]]*np.cross(v[f[:,1]],v[f[:,2]])).sum())
def muestras(v,f,n,g):
    a=v[f];A=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1);t=g.choice(len(f),n,p=A/A.sum());u=g.random((n,2));m=u.sum(1)>1;u[m]=1-u[m]
    N=normales(v,f);b=np.c_[1-u.sum(1),u];q=np.einsum('ij,ijk->ik',b,a[t]);k=np.einsum('ij,ijk->ik',b,N[f[t]]);return q,k/np.linalg.norm(k,axis=1)[:,None]
def ejes_de(vi,vd):
    c=vi.mean(0);W=np.linalg.svd(vi-c,full_matrices=False)[2];L=W[0];L=L if L[1]>0 else -L;r=vd.mean(0)-c;r=r-(r@L)*L;return c,L,r/np.linalg.norm(r)
def mide(d,verb=True):
    M={n:lee(os.path.join(d,n+'.obj')) for n in ('pared_ventriculo','cavidad_vi','cavidad_vd','cavidad_ai','cavidad_ad')}
    g=np.random.default_rng(3);R={}
    for n in M: R['vol_'+n]=vol(*M[n])
    vi,vd,W=M['cavidad_vi'],M['cavidad_vd'],M['pared_ventriculo'];c,L,r=ejes_de(vi[0],vd[0]);e2=np.cross(L,r)
    X=Rejilla(W[0].min(0)-.3,W[0].max(0)+.3,.04);XW=X.llena(*W);XI=X.llena(*vi);XD=X.llena(*vd)
    z=(vi[0]-c)@L;lo,hi=z.min(),z.max();R['largo_vi']=(hi-lo)*10
    def gro(cav,otra,n=2600):
        p,k=muestras(*cav,n,g);t=np.arange(0,3,.02);q=p[:,None]+k[:,None]*t[None,:,None];w=X.mira(XW,q);o=X.mira(otra,q);i=np.where(w.any(1),w.argmax(1),0);G=np.full(n,np.nan);S=np.zeros(n,bool)
        for a in range(n):
            if not w[a].any() or t[i[a]]>.35: continue
            z_=np.where(~w[a,i[a]:])[0]
            if not len(z_): continue
            j=i[a]+z_[0];G[a]=(t[j]-t[i[a]])*10;S[a]=o[a,min(j+3,len(t)-1)] or o[a,min(j+12,len(t)-1)]
        return p,k,G,S
    p,k,G,S=gro(vi,XD);h=((p-c)@L-lo)/(hi-lo);lado=np.abs(k@L)<.75;ang=np.degrees(np.arctan2((p-c)@e2,(p-c)@r))
    R['mapa']=(p,G,S,h)
    for nom,a,b in (('punta',.08,.33),('medio',.33,.62),('base',.62,.88)):
        m=(h>a)&(h<b)&lado&np.isfinite(G);R['libre_'+nom]=np.median(G[m&~S]);R['tabique_'+nom]=np.median(G[m&S]) if (m&S).sum()>8 else np.nan
    m=(h<.05)&np.isfinite(G);R['apex']=np.median(G[m]) if m.sum()>4 else np.nan
    q,kk,GD,SD=gro(vd,XI);m=np.isfinite(GD)&~SD;R['vd_libre']=np.median(GD[m])
    # diametro interno del izquierdo a media altura, en el eje corto, por el area del corte
    D=[]
    for t in (.5,.6,.7):
        o=c+L*(lo+(hi-lo)*t-(0));s=np.arange(-5,5,.04);a,b=np.meshgrid(s,s);A=X.mira(XI,o+a[...,None]*r+b[...,None]*e2).sum()*.04**2;D.append(2*np.sqrt(A/np.pi)*10)
    R['diam_vi']=max(D);R['masa']=R['vol_pared_ventriculo']*1.05
    if verb:
        for a in R:
            if a!='mapa': print('%-22s %.1f'%(a,R[a]))
    return R
if __name__=='__main__': mide(os.path.join(B,sys.argv[1] if len(sys.argv)>1 else 'malla'))
