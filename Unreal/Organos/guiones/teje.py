# Teje las cuerdas nuevas: tronco que nace en un dedo del papilar (o en el tabique),
# se divide en ramas y cada rama termina en la valva. Conserva el area de seccion al ramificarse.
# Los numeros vienen de receta.py, donde cada uno lleva su fuente.
import numpy as np, json, os
from separa import HOJAS,separa,L,r,c,vecinos
from guia import dedos,malla,dentro,cerca
from valvas import lee,graba
import corta
LLENO=os.environ.get('CORAZON')=='lleno'            # CORAZON=lleno: teje en malla/lleno (los ejes y los dedos se reconocen siempre en el atlas)
D='../malla/lleno/valvas/' if LLENO else '../malla/valvas/'
if LLENO:
    from infla import mueve
    _z=np.load('../malla/lleno/flujo.npz');FLUJO=list(zip(_z['A'],_z['A2'],_z['Q']));corta.M=corta.M+'/lleno'
    _dedos=dedos
    def dedos(i): v,f,k=_dedos(i);p=D+'atlas_%d.obj'%i;return (*(lee(p) if os.path.exists(p) else (v,f)),k)
e1=r;e2=np.cross(L,r)
def normales(v,f):
    N=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);n=np.zeros_like(v)
    for k in range(3): np.add.at(n,f[:,k],N)
    return n/(np.linalg.norm(n,axis=1)[:,None]+1e-12)
class Hoja:
    """Valva con dos coordenadas: s a lo largo del borde libre (0..1) y h, cm desde el borde hacia el anillo."""
    def __init__(o,i,orden):
        o.i=i;o.v,o.f=lee(D+'%d.obj'%i);o.n=normales(o.v,o.f)
        b=np.vstack([separa(i)['v'][x[2]] for x in separa(i)['raices']])
        if LLENO: b=mueve(b,FLUJO)
        m=b.mean(0);_,_,W=np.linalg.svd(b-m,full_matrices=False);a=W[0];a=a*np.sign(a@orden)
        t=(o.v-m)@a;lo,hi=np.quantile(t,[.02,.98]);K=np.linspace(lo,hi,26);q=[]
        zb=(o.v@L)
        for k in K:
            g=abs(t-k)<(hi-lo)/26*.9
            j=np.where(g)[0];w=zb[j];j=j[w<=np.quantile(w,.10)];q.append(o.v[j].mean(0))
        q=np.array(q)
        for _ in range(2): q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
        o.borde=q;d=np.linalg.norm(o.v[:,None]-q[None],axis=2);k=d.argmin(1);o.h=d.min(1)
        l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];o.largo=l[-1];o.s=(l/l[-1])[k]
        # s fina
        o.s=np.clip(((o.v-q[0])@(q[-1]-q[0]))/np.linalg.norm(q[-1]-q[0])**2,0,1)
    def punto(o,s,h,desde):
        u=desde-o.v;u/=np.linalg.norm(u,axis=1)[:,None]
        cara=np.einsum('ij,ij->i',o.n,u)
        j=(((o.s-s)*o.largo)**2+(o.h-h)**2+np.where(cara>.15,0,9)).argmin();return o.v[j]-o.n[j]*.02,o.n[j]
def curva(p0,p1,t0,t1,n=12):
    l=np.linalg.norm(p1-p0);a=p0+t0*l*.33;b=p1-t1*l*.33;u=np.linspace(0,1,n)[:,None]
    return (1-u)**3*p0+3*u*(1-u)**2*a+3*u*u*(1-u)*b+u**3*p1
def tubo(P,R,k=10):
    """Tubo cerrado de radio variable, sin torcerse."""
    T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];u=np.cross(T[0],[.3,.5,.81]);u/=np.linalg.norm(u);V=[];n=len(P)
    a=2*np.pi*np.arange(k)/k
    for i in range(n):
        u=u-(u@T[i])*T[i];u/=np.linalg.norm(u);w=np.cross(T[i],u);V.append(P[i]+R[i]*(np.outer(np.cos(a),u)+np.outer(np.sin(a),w)))
    V=np.vstack(V+[P[:1]-T[:1]*R[0]*.6,P[-1:]+T[-1:]*R[-1]*.6]);F=[]
    for i in range(n-1):
        for j in range(k):
            x,y=i*k+j,i*k+(j+1)%k;F+=[[x,y,y+k],[x,y+k,x+k]]
    for j in range(k): F+=[[n*k,(j+1)%k,j],[n*k+1,(n-1)*k+j,(n-1)*k+(j+1)%k]]
    return V,np.array(F)
uni=lambda x:x/np.linalg.norm(x)
class Tejedor:
    """Cada cuerda es un arbol: tronco -> ramas -> ramitas. La seccion se conserva en cada division, con un minimo."""
    MINIMO=.025                            # 0,5 mm: las ramas del borde miden 0,57 +- 0,11 (Zuo 2016) y 0,53 de mediana (Haese 2026)
    def __init__(o): o.C=[]
    def cuerda(o,nom,tipo,org,dir0,grupos,dt,corte,origen):
        """grupos: una lista de puntas [(punto,normal,valva,zona)] por rama; dt en mm; corte: donde se divide (0..1)"""
        todas=[x for g in grupos for x in g];m=np.mean([x[0] for x in todas],0);T=[]      # T: (linea, radio, llega a la valva, nace del musculo)
        fin=lambda a,t,x,R,k=9: T.append((curva(a,x[0],uni(t*1.5+uni(x[0]-a)),uni(uni(x[0]-a)*2-x[1]),k),R,1,0))
        R=dt/20;G=len(grupos)
        if len(todas)==1:
            x=todas[0];T.append((curva(org,x[0],uni(uni(dir0)+uni(x[0]-org)*3),uni(uni(x[0]-org)*2-x[1]),16),R,1,1))
        else:
            eje=uni(m-org);bp=org+(m-org)*corte
            T.append((curva(org,bp,uni(uni(dir0)+eje*3),eje,12),R,0,1))
            for g in grupos:
                q=np.mean([x[0] for x in g],0);r1=max(o.MINIMO,R/np.sqrt(G))
                if len(g)==1: fin(bp,eje,g[0],r1);continue
                b2=bp+(q-bp)*.55;t2=uni(uni(q-bp)*2+eje);T.append((curva(bp,b2,uni(eje+uni(q-bp)),t2,7),r1,0,0))
                for x in g: fin(b2,t2,x,max(o.MINIMO,r1/np.sqrt(len(g))),7)
        lp=lambda P:np.linalg.norm(np.diff(P,axis=0),axis=1).sum()*10
        l=np.mean([np.linalg.norm(x[0]-org)*10 for x in todas])
        o.C.append(dict(n=nom,t=tipo,o=origen,T=T,d=dt,largo=l,puntas=todas,org=org))
    def malla(o,sel=lambda x:True):
        V=[];F=[];n=0
        for x in o.C:
            if not sel(x): continue
            for P,R0,fin,nace in x['T']:
                R=np.full(len(P),R0)
                if fin: R[-3:]*=[1.1,1.4,2.]       # se abre al entrar en la valva
                if nace: R[:3]*=[.35,1.2,1.05]   # y al salir del musculo
                else:                              # la rama arranca con el grosor de lo que se divide y adelgaza
                    d=[(np.linalg.norm(Q[-1]-P[0]),q) for Q,q,_,_ in x['T'] if Q is not P];k=min(4,len(R)-3);R[:k]=np.linspace(max(R0,min(d,key=lambda z:z[0])[1]*.96),R0,k+1)[:k]
                a,b=tubo(P,R,8);V.append(a);F.append(b+n);n+=len(a)
        return np.vstack(V),np.vstack(F)
    @staticmethod
    def pasos(P,h=.03):
        l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];n=max(3,int(l[-1]/h));u=np.linspace(0,l[-1],n)
        return np.stack([np.interp(u,l,P[:,i]) for i in range(3)],1),u,l[-1]
    def muestras(o,T,ini=.3,fin_=.15):
        """puntos del eje con su radio, sin los 3 mm del nacimiento ni los 1,5 de la insercion"""
        Q=[];R=[]
        for P,r,fin,nace in T:
            q,u,l=o.pasos(P);k=np.ones(len(q),bool)
            if nace: k&=u>ini
            if fin: k&=l-u>fin_
            Q.append(q[k]);R.append(np.full(k.sum(),r))
        return np.vstack(Q),np.concatenate(R)
    def coste(o,T,libres,B):
        q,r=o.muestras(T);n=2.*libres(q)
        if len(B[0]):
            d=np.sqrt(np.maximum((q**2).sum(1)[:,None]+(B[0]**2).sum(1)[None]-2*q@B[0].T,0));n+=np.clip((r[:,None]+B[1][None]+.005-d).max(1),0,None).sum()*20
        return n
    def otras(o,x):
        q,_=o.muestras(x['T']);lo,hi=q.min(0)-.5,q.max(0)+.5;Q=[];R=[]
        for y in o.C:
            if y is x: continue
            a,b=o.muestras(y['T']);k=((a>lo)&(a<hi)).all(1);Q.append(a[k][::2]);R.append(b[k][::2])
        return np.vstack(Q),np.concatenate(R)
    def esquiva(o,libres,vueltas=3):
        """Si una cuerda pasa por dentro de algo o de otra cuerda, se comba lo justo para rodearlo. Los extremos no se mueven."""
        for x in o.C: x['T0']=x['T']
        for w in range(vueltas):
            for x in o.C:
                B=o.otras(x);n0=o.coste(x['T'],libres,B)
                if n0<.05: continue
                m=np.mean([p[0] for p in x['puntas']],0);a=m-x['org'];l2=a@a;ax=uni(a);u0=uni(np.cross(ax,[.3,.5,.81]));w0=np.cross(ax,u0)
                def entera(d,e):                # toda la cuerda; las puntas siguen en la valva
                    T=[]
                    for P,r,f,h in x['T0']:
                        Q=P+np.outer(np.sin(np.pi*np.clip((P-x['org'])@a/l2,0,1)**e),d)
                        if f: Q=Q+np.outer(np.linspace(0,1,len(P))**2,P[-1]-Q[-1])
                        T.append((Q,r,f,h))
                    return T
                mejor=(n0,x['T'])
                for g in (0,.08,.16,.25,.35,.5,.7):
                    for e in ((.6,1.,1.6) if g else (1.,)):
                        for t in (np.arange(0,2*np.pi,np.pi/5) if g else (0,)):
                            T=entera(g*(np.cos(t)*u0+np.sin(t)*w0),e);c_=o.coste(T,libres,B)+.3*g
                            if c_<mejor[0]: mejor=(c_,T)
                    if mejor[0]<.05+.3*g: break
                T=list(mejor[1])                # y despues, cada rama por su lado
                for i,(P,r,f,h) in enumerate(T):
                    if h and len(T)>1: continue
                    b0=o.coste([T[i]],libres,B)
                    if b0<.05: continue
                    ax=uni(P[-1]-P[0]);u1=uni(np.cross(ax,[.3,.5,.81]));w1=np.cross(ax,u1);l=np.linspace(0,1,len(P));be=(b0,P)
                    if not f: continue
                    for g in (.04,.08,.13,.2,.28):
                        for e in (.6,1.,1.6,2.4):
                            for t in np.arange(0,2*np.pi,np.pi/6):
                                Q=P+np.outer(np.sin(np.pi*l**e),g*(np.cos(t)*u1+np.sin(t)*w1));c_=o.coste([(Q,r,f,h)],libres,B)+.3*g
                                if c_<be[0]: be=(c_,Q)
                    T[i]=(be[1],r,f,h)
                x['T']=T;x['comba']=1
        malas=[]
        for x in o.C:
            q,_=o.muestras(x['T']);c_=o.coste(x['T'],lambda q:0,o.otras(x))/20
            if libres(q) or c_>.01: malas.append((x['n'],int(libres(q)),round(c_,2)))
        o.largos();return malas
    def largos(o):
        """largo de cada cuerda siguiendo su recorrido, del musculo a cada punta (media, minimo y maximo), en mm"""
        lp=lambda P:np.linalg.norm(np.diff(P,axis=0),axis=1).sum()*10
        for x in o.C:
            def atras(P,h):
                if h: return lp(P)
                Q,h2=min(((np.linalg.norm(Q[-1]-P[0]),i,Q,h2) for i,(Q,_,f,h2) in enumerate(x['T']) if not f and Q is not P),key=lambda z:z[:2])[2:]
                return lp(P)+atras(Q,h2)
            v=[atras(P,h) for P,_,f,h in x['T'] if f];x['largo']=float(np.mean(v));x['ext']=(float(min(v)),float(max(v)))
