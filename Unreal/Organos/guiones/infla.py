# Llena las cavidades hasta un volumen dado, como si entrara sangre.
# Dentro de cada cavidad se reparten fuentes; el flujo que producen no cambia el volumen de nada que
# no las contenga. Por eso el musculo se estira y adelgaza sin perder masa, los papilares y valvas
# conservan el suyo, y como todo se mueve con el mismo flujo ninguna pieza puede cruzarse con otra.
import sys,os,json,glob,numpy as np
from rejilla import Rejilla
from mide_corazon import lee,vol,ejes_de,B
CAV=('cavidad_vi','cavidad_vd','cavidad_ai','cavidad_ad')
EPS=.10                                             # cm: suaviza cada fuente
def campo(P,S,q,trozo=1500):
    """velocidad en P por fuentes S de caudal q: u = q r / 4 pi (r2+e2)^(3/2)"""
    P=P.astype(np.float32);S=S.astype(np.float32);U=np.empty_like(P);w=(q/(4*np.pi)).astype(np.float32);S2=(S*S).sum(1)
    for k in range(0,len(P),trozo):
        p=P[k:k+trozo];d2=np.maximum((p*p).sum(1)[:,None]+S2[None]-2*p@S.T,0)+np.float32(EPS**2);g=w[None]/(d2*np.sqrt(d2));U[k:k+trozo]=p*g.sum(1)[:,None]-g@S
    return U
def subdivide(v,f):
    e=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1);u,j=np.unique(e,axis=0,return_inverse=True);j=j.ravel();m=len(v)+j.reshape(3,-1).T
    return np.vstack([v,v[u].mean(1)]),np.vstack([np.c_[f[:,0],m[:,0],m[:,2]],np.c_[f[:,1],m[:,1],m[:,0]],np.c_[f[:,2],m[:,2],m[:,1]],m])
def fuentes(v,f,quita,paso=.45,margen=.22):
    """puntos libres de la cavidad: ni pegados a la pared ni dentro de papilares y valvas"""
    R=Rejilla(v.min(0)-.6,v.max(0)+.6,.09);X=R.llena(v,f)
    for a in quita: X&=~R.llena(*a)
    Y=X.copy();n=int(round(margen/.09))
    for ax in range(3):
        for s in range(1,n+1): Y&=np.roll(X,s,ax)&np.roll(X,-s,ax)
    k=np.argwhere(Y);s=int(round(paso/.09));k=k[(k%s==0).all(1)];return R.lo+k*R.p
def fuentes_g(c,M,pap):
    p=os.path.join(B,'malla','lleno');os.makedirs(p,exist_ok=True);p+='/fuentes_%s.npy'%c       # se guardan: rellenar la rejilla es lo lento
    if not os.path.exists(p): np.save(p,fuentes(*M[c],pap))
    return np.load(p)
def llena(M,meta,peso=None,pasos=12,eje=None,verb=True):
    """Calcula el flujo solo con las cavidades. M: {nombre:(v,f)}; meta: {cavidad: mL}. Devuelve la historia de las fuentes."""
    pap=[M[k] for k in M if k.startswith(('papilar','valva_'))];S={};q={};V={c:M[c][0].copy() for c in CAV};H=[]
    for c in meta:
        S[c]=fuentes_g(c,M,pap);w=np.ones(len(S[c])) if peso is None else peso(c,S[c]);q[c]=w/w.sum()
        if verb: print(c,'%.1f mL, %d fuentes -> %.0f'%(vol(*M[c]),len(S[c]),meta[c]))
    n=np.cumsum([0]+[len(V[c]) for c in CAV]+[len(S[c]) for c in meta])
    for t in range(pasos):
        Q=np.concatenate([q[c]*(meta[c]-vol(V[c],M[c][1]))/(pasos-t) for c in meta]);A=np.vstack([S[c] for c in meta]);T=np.vstack([V[c] for c in CAV]+[A])
        i=len(T)-len(A);A2=A+campo(A,A,Q)/2;u=campo(T+campo(T,A,Q)/2,A2,Q);T=T+u;H.append((A,A2,Q))
        X=[T[n[k]:n[k+1]] for k in range(len(n)-1)]
        for k,c in enumerate(CAV): V[c]=X[k]
        for k,c in enumerate(meta): S[c]=X[len(CAV)+k]
    return H
def mueve(P,H):
    """lleva unos puntos por ese mismo flujo"""
    for A,A2,Q in H: P=P+campo(P+campo(P,A,Q)/2,A2,Q)
    return P
def carga():
    """todas las piezas del corazon; las valvulas y papilares corregidos sustituyen a los del atlas"""
    d=os.path.join(B,'malla');V=os.path.join(d,'valvas');M={}
    for p in sorted(glob.glob(d+'/*.obj')):
        k=os.path.basename(p)[:-4]
        if k not in ('papilares','valvula_mitral','valvula_tricuspide'): M[k]=lee(p)
    for c in CAV: M[c]=subdivide(*M[c])
    for i in (1937,1947,1938,1948,1951): M['valva_%d'%i]=lee(V+'/%d.obj'%i)
    M['papilar_pm']=lee(V+'/papilar_pm.obj')
    for i in (375,376,377,378): M['papilar_%d'%i]=lee(V+'/atlas_%d.obj'%i)
    for k in [k for k in M if k.startswith('papilar')]: M[k]=subdivide(*subdivide(*M[k]))      # son toscos: sin esto no siguen la curva de la pared
    return M
def graba(p,v,f): open(p,'w').write(''.join('v %.4f %.4f %.4f\n'%tuple(x) for x in v)+''.join('f %d %d %d\n'%tuple(t+1) for t in f))
