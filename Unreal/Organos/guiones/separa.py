# Separa el cuerpo de cada valva de las cuerdas del atlas, sin cortar con un plano:
# se mide la distancia por la superficie desde el anillo y se sigue cada franja.
# Donde la franja se parte en trozos de poco contorno, ya es cuerda.
import numpy as np,heapq
import corta,saca
from mallas import suelda
HOJAS={1937:'mitral anterior',1947:'mitral posterior',1938:'tricuspide anterior',1948:'tricuspide posterior',1951:'tricuspide septal'}
c,L,r,ap,ba=corta.ejes()
def malla(i):
    v,f=saca.pieza(i);v,f=suelda(v/100,f);return v*100,f
def vecinos(v,f):
    A=[{} for _ in v]
    for t in f:
        for a,b in ((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):
            l=np.linalg.norm(v[a]-v[b]);A[a][b]=l;A[b][a]=l
    return A
def camino(A,ini):
    D=np.full(len(A),1e9);Q=[]
    for i in ini: D[i]=0;Q.append((0.,int(i)))
    heapq.heapify(Q)
    while Q:
        d,i=heapq.heappop(Q)
        if d>D[i]: continue
        for j,l in A[i].items():
            if d+l<D[j]-1e-12: D[j]=d+l;heapq.heappush(Q,(d+l,j))
    return D
def grupos(nod,A):
    S=set(nod);out=[]
    while S:
        q=[S.pop()];g=q[:]
        while q:
            i=q.pop()
            for j in A[i]:
                if j in S: S.remove(j);q.append(j);g.append(j)
        out.append(np.array(g))
    return out
def contorno(v,f,D,z):
    """Lazos de la franja D=z sobre la superficie: (largo, centro, vertices cercanos)"""
    s=D[f]-z;m=(s.min(1)<0)&(s.max(1)>=0);E={};P={}
    for t in f[m]:
        k=[]
        for a,b in ((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):
            da,db=D[a]-z,D[b]-z
            if (da<0)!=(db<0):
                e=(min(a,b),max(a,b));w=da/(da-db);P[e]=v[a]+(v[b]-v[a])*w;k.append(e)
        if len(k)==2: E.setdefault(k[0],{})[k[1]]=1;E.setdefault(k[1],{})[k[0]]=1
    S=set(E);R=[]
    while S:
        q=[S.pop()];g=q[:]
        while q:
            i=q.pop()
            for j in E[i]:
                if j in S: S.remove(j);q.append(j);g.append(j)
        l=sum(np.linalg.norm(P[a]-P[b]) for a in g for b in E[a])/2
        R.append((l,np.mean([P[a] for a in g],0),{x for e in g for x in e}))
    return R
def separa(i,maxc=.95,paso=.05):
    """Devuelve cuerpo cerrado de la valva, raices (centro y contorno de cada pata) y puntas de las patas."""
    v,f=malla(i);A=vecinos(v,f);t=(v-c)@L
    sem=np.where(t>np.quantile(t,.985))[0];D=camino(A,sem)
    fino=np.zeros(len(v),bool)
    for z in np.arange(paso,D.max(),paso):
        for l,ce,vs in contorno(v,f,D,z):
            if l<maxc:
                for x in vs:
                    if abs(D[x]-z)<=paso*1.6: fino[x]=1
    # el cuerpo es lo grueso que sigue unido al anillo
    g=[x for x in grupos(np.where(~fino)[0],A) if set(x)&set(sem.tolist())]
    cu=np.zeros(len(v),bool);cu[max(g,key=len)]=1
    # islas finas metidas en el cuerpo (bordes agudos) vuelven a el si no llevan a ninguna punta
    for x in grupos(np.where(~cu)[0],A):
        if np.ptp(v[x]@L)<.5: cu[x]=1
    fb=f[cu[f].all(1)]
    # la parte unida mas grande, y se tapan los huecos
    E={}
    for t3 in fb:
        for a,b in ((t3[0],t3[1]),(t3[1],t3[2]),(t3[2],t3[0])): E[(int(a),int(b))]=1
    sig={}
    for a,b in E:
        if (b,a) not in E: sig.setdefault(b,[]).append(a)
    V=[x for x in v];F=fb.tolist();raices=[]
    while sig:
        s0=next(iter(sig));L0=[s0];x=s0
        while True:
            n=sig[x].pop();
            if not sig[x]: del sig[x]
            if n==s0: break
            L0.append(n);x=n
            if x not in sig: break
        if len(L0)<3: continue
        ce=v[L0].mean(0);V.append(ce);k=len(V)-1
        for a,b in zip(L0,L0[1:]+L0[:1]): F.append([a,b,k])
        per=np.linalg.norm(v[L0]-v[np.roll(L0,-1)],axis=1).sum();raices.append((ce,per,L0))
    V=np.array(V);F=np.array(F);u,j=np.unique(F,return_inverse=True)
    # puntas: maximos de distancia de las patas
    pat=np.where(~cu)[0];pu=[x for x in pat if all(D[x]>=D[y] for y in A[x])]
    return dict(v=v,f=f,D=D,cuerpo=(V[u],j.reshape(-1,3)),raices=raices,patas=~cu,puntas=v[pu],A=A)
if __name__=='__main__':
    import pinta3d
    from mallas import mide
    from PIL import Image
    G={};ims=[]
    for i,n in HOJAS.items():
        s=separa(i);cv,cf=s['cuerpo'];m=mide(cv/100,cf)
        # grosor del cuerpo: rayo hacia dentro desde cada triangulo
        a,b,d=cv[cf[:,0]],cv[cf[:,1]],cv[cf[:,2]];N=np.cross(b-a,d-a);ar=np.linalg.norm(N,axis=1);N/=ar[:,None]+1e-12;ce=(a+b+d)/3;g=[]
        for k in range(len(cf)):
            o=ce[k];q=-N[k]*np.sign(m['vol']);h=np.cross(q,d-a);det=np.einsum('ij,ij->i',b-a,h);det[abs(det)<1e-12]=1e-12
            S=o-a;U=np.einsum('ij,ij->i',S,h)/det;Q=np.cross(S,b-a);W=(Q@q)/det;T=np.einsum('ij,ij->i',d-a,Q)/det
            T=T[(U>=0)&(W>=0)&(U+W<=1)&(T>1e-4)];g.append(T.min()*10 if len(T) else np.nan)
        g=np.array(g);ok=np.isfinite(g);o=np.argsort(g[ok]);cs=np.cumsum(ar[ok][o]);med=g[ok][o][np.searchsorted(cs,cs[-1]/2)]
        print('%-22s cuerpo %5d tri, %.2f cm3, abiertos %d raros %d, grosor mediano %.1f mm, %d patas (contorno mm %s), %d puntas'%(n,m['tri'],m['vol'],m['abiertos'],m['raros'],med,len(s['raices']),[round(x[1]*10,1) for x in s['raices']],len(s['puntas'])))
        G[i]=s['cuerpo'];rv=[];rf=[]
        from pinta3d import render
        for x in [y[0] for y in s['raices']]+list(s['puntas']):
            h=.07;p=np.array([[h,0,0],[-h,0,0],[0,h,0],[0,-h,0],[0,0,h],[0,0,-h]]);q=np.array([[0,2,4],[2,1,4],[1,3,4],[3,0,4],[2,0,5],[1,2,5],[3,1,5],[0,3,5]]);rf.append(q+6*len(rv));rv.append(p+x)
        G['r%d'%i]=(np.vstack(rv),np.vstack(rf))
        G['o%d'%i]=(s['v'],s['f'])
        pinta3d.obj=lambda k:G[k]
        mm=s['v'].mean(0)
        for dd in (r,np.cross(L,r)): ims.append(render([(i,(240,220,160),1),('r%d'%i,(80,255,120),1)],mm-dd*30,mm,L,560,560,6.))
    o=Image.new('RGB',(2800,1120))
    for k,im in enumerate(ims): o.paste(im,((k//2)*560,(k%2)*560))
    o.save('../fotos/_hojas.png')
