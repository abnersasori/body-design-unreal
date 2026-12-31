# Las cuatro válvulas que abren y cierran. Del atlas salen el anillo, la altura y las comisuras; la hoja es una tira de largo
# constante que gira desde el anillo. Se guardan tres posturas: cerrada (la malla), media y abierta (en los canales UV).
# Las cuerdas nacen en el papilar y terminan en un punto de la hoja: usan la misma interpolación, así que no se separan.
import json,struct,sys,numpy as np
from lee import *
R=glb('viscera'); O=F+'Organos/malla/valvas/'
c=lambda i:pieza(R,i)[0].mean(0)
NF,NS=44,22
VAL=[('mitral',(1937,1947),c(1939)-c(1942),1.0,.10),('aortica',(1943,1946,1950),None,0,.05),('tricuspide',(1938,1948,1951),c(1940)-c(1941),1.0,.08),('pulmonar',(1936,1944,1949),None,0,.045)]
def norm(a): return a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12)
def perio(phi,y,g,k=4):   # curva cerrada suave: Fourier de orden bajo ajustado a los puntos
    A=lambda p:np.c_[np.ones_like(p),*[f(j*p) for j in range(1,k+1) for f in (np.cos,np.sin)]]
    m=np.eye(2*k+1)*.02; X=A(phi); w=np.linalg.solve(X.T@X/len(phi)+m*np.r_[0,np.repeat(np.arange(1,k+1),2)**2]*.05,X.T@y/len(phi)); return A(g)@w
V3=[];FA=[];UV0=[];HAB=[];nv=0;INFO={};HOJA={}
def mete(P,f,k,v):   # P: tres posturas (3,n,3)
    global nv; V3.append(P); FA.append(f+nv); UV0.append(np.tile([k,v],(P.shape[1],1))); nv+=P.shape[1]
def tira(a,h,ax,L,bc,bo,al):   # integra la dirección a lo largo de la hoja; bc y bo: ángulo cerrada y abierta
    b=bc+(bo-bc)*al; d=(L/(NS-1))[:,None]; bm=.5*(b[:,1:]+b[:,:-1])
    x=np.c_[np.zeros(len(a)),np.cumsum(np.cos(bm)*d,1)]; z=np.c_[np.zeros(len(a)),np.cumsum(np.sin(bm)*d,1)]
    return a[:,None]+h[:,None]*x[...,None]+ax*z[...,None]
def cascara(P,g):   # hoja con grosor: dos caras y el canto
    a,b=P.shape[:2]; n=norm(np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1))); e=g/2*np.clip(1.15-.45*np.linspace(0,1,b),.6,1.2)[None,:,None]
    return np.r_[(P+n*e).reshape(-1,3),(P-n*e).reshape(-1,3)]
def caras(a,b):
    I=np.arange(a*b).reshape(a,b); q=lambda A,B,C,D:np.r_[np.c_[A,B,C],np.c_[A,C,D]]; r=lambda x:x.ravel()
    t=q(r(I[:-1,:-1]),r(I[1:,:-1]),r(I[1:,1:]),r(I[:-1,1:])); n=a*b; o=[t,t[:,::-1]+n]
    for l in (I[:,-1],I[::-1,0],I[0,:],I[-1,::-1]): o.append(q(l[:-1],l[1:],l[1:]+n,l[:-1]+n))
    return np.vstack(o)
for vi,(nom,ids,ax,av,gro) in enumerate(VAL):
    Q=[pieza(R,i)[0] for i in ids]
    if ax is None:
        X=np.vstack(Q); ax=np.linalg.eigh(np.cov((X-X.mean(0)).T))[1][:,0]; ax=ax*np.sign(ax[2])
    ax=norm(ax)
    if av:   # sólo la hoja, sin las cuerdas viejas: la rebanada de abajo. El plano se reajusta a la hoja.
        for _ in range(4):
            X=np.vstack(Q); t=X@ax; lo=np.percentile(t,1); Y=np.vstack([q[(q@ax)<lo+1.05] for q in Q]); w=np.linalg.eigh(np.cov((Y-Y.mean(0)).T))[1][:,0]; ax=norm(w*np.sign(w@ax))
        t=np.vstack(Q)@ax; lo=np.percentile(t,1); Q=[q[(q@ax)<lo+.9] for q in Q]
    X=np.vstack(Q); m=X.mean(0); e1=norm(np.cross(ax,[0,0,1.] if abs(ax[2])<.9 else [0,1.,0])); e2=np.cross(ax,e1)
    pl=lambda q:np.c_[(q-m)@e1,(q-m)@e2,(q-m)@ax]
    H=[pl(q) for q in Q]; A=np.vstack(H); G=np.linspace(-np.pi,np.pi,145)[:-1]
    def borde(A):   # punto más lejano por ángulo
        ph=np.arctan2(A[:,1],A[:,0]); r=np.hypot(A[:,0],A[:,1]); o=[]
        for g in G:
            k=np.abs((ph-g+np.pi)%(2*np.pi)-np.pi)<.07
            if k.any(): j=np.where(k)[0]; q=j[r[j].argmax()]; o.append((g,r[q],A[q,2],A[j,2].min(),A[j,2].max()))
        return np.array(o)
    B=borde(A); cen=[np.angle(np.exp(1j*np.arctan2(h[:,1],h[:,0]))[np.hypot(h[:,0],h[:,1])>.5].mean()) for h in H]; orden=np.argsort(cen)
    # comisuras: ángulo donde el dueño del borde cambia de hoja
    due=[]
    for g in G:
        d=[max([np.hypot(*p[:2]) for p in h[np.abs((np.arctan2(h[:,1],h[:,0])-g+np.pi)%(2*np.pi)-np.pi)<.05]] or [0]) for h in H]; due.append(int(np.argmax(d)))
    due=np.array(due); com={}
    for j in range(len(G)):
        if due[j]!=due[j-1]: com.setdefault((due[j-1],due[j]),[]).append(G[j]-.0218)
    com={k:np.angle(np.exp(1j*np.array(v)).mean()) for k,v in com.items()}; print(nom,'eje',ax.round(3),'comisuras',{k:round(float(np.degrees(v))) for k,v in com.items()},'radio',B[:,1].min().round(2),B[:,1].max().round(2))
    Rf=lambda p:perio(B[:,0],B[:,1],p); Zf=lambda p:perio(B[:,0],B[:,2],p,2)
    # punto donde se juntan: con dos hojas, el centro de la rendija; con tres, el centro
    if len(H)==2:
        q=[h[np.argsort(np.hypot(h[:,0],h[:,1]))[:40],:2].mean(0) for h in H]; C=.5*(q[0]+q[1]); C=C+.34*norm(H[1][:,:2].mean(0)-C)   # la valva anterior es más larga que la posterior (publicado: unos 23 y 13 mm); el atlas las trae casi iguales
    else: C=np.zeros(2)
    hojas=[]
    for s,(k,h) in enumerate(zip(ids,H)):
        a0=[v for (p,q),v in com.items() if q==s][0]; a1=[v for (p,q),v in com.items() if p==s][0]
        if a1<a0:a1+=2*np.pi
        ph=np.linspace(a0,a1,NF); r=Rf(ph); u=np.linspace(0,1,NF); ab=lambda p:np.array([Rf(np.array([p]))[0]*np.cos(p),Rf(np.array([p]))[0]*np.sin(p)])
        A0,A1=ab(a0),ab(a1); l0,l1=np.linalg.norm(C-A0),np.linalg.norm(C-A1); T=u*(l0+l1); cp=np.where((T<l0)[:,None],A0+(C-A0)*(T/l0)[:,None],C+(A1-C)*((T-l0)/l1)[:,None])
        kk=np.ones(7)/7; cs=np.c_[[np.convolve(np.r_[[cp[0,i]]*3,cp[:,i],[cp[-1,i]]*3],kk,'valid') for i in (0,1)]].T if len(H)==2 else cp; cs[0],cs[-1]=cp[0],cp[-1]
        a2=np.c_[r*np.cos(ph),r*np.sin(ph)]; seno=np.sin(np.pi*u)
        if av: za=Zf(ph)-.0; zl=np.full(NF,za.mean())
        else:   # semilunar: se agarra en media luna, de la comisura (arriba) al fondo de la bolsa
            top,bot=np.percentile(h[:,2],97),np.percentile(h[:,2],3); za=top-(top-bot)*np.sqrt(np.clip(1-(2*u-1)**2,0,1)); zl=top-.18*seno
        dv=cs-a2; d=np.linalg.norm(dv,axis=1); hd=np.where(d[:,None]>.05,dv/np.maximum(d,1e-6)[:,None],-a2/np.linalg.norm(a2,axis=1)[:,None]); s1=np.linspace(0,1,NS)[None]
        # en las comisuras la dirección hacia dentro se vuelve ruidosa: se suaviza
        for _ in range(3): hd[1:-1]=norm(.25*hd[:-2]+.5*hd[1:-1]+.25*hd[2:])
        W=lambda q,z:m+q[:,:1]*e1+q[:,1:]*e2+z[:,None]*ax
        a=W(a2,za); h3=hd[:,:1]*e1+hd[:,1:]*e2
        if av:
            co=.12+.42*seno**.7; L=d*1.03+co; x=s1*L[:,None]; bc=np.where(x<d[:,None]*1.03,np.radians(-10)+np.radians(30)*(x/np.maximum(d*1.03,.05)[:,None])**1.5,0); f=np.clip((x-(d*1.03)[:,None]*.93)/.16,0,1); bc=bc*(1-f)+np.radians(82)*f; bo=np.radians(80)*np.clip(s1*5,.35,1)*np.ones((NF,1))
        else:
            dz=zl-za; L=np.hypot(d,dz)*1.05+.05; b0=np.arctan2(dz,np.maximum(d,1e-3)); bc=b0[:,None]+np.radians(48)*(s1-.5)*1.3*np.minimum(1,d/.6)[:,None]; bo=np.radians(86)*np.ones((NF,NS))
        P=np.array([tira(a,h3,ax,L,bc,bo,al) for al in (0,.5,1)])
        if nom=='mitral' or nom=='tricuspide': print('  hoja',k,'largo en el centro %.1f mm'%(L[NF//2]*10),'ancho del anillo %.1f mm'%(np.linalg.norm(np.diff(a,axis=0),axis=1).sum()*10))
        else: print('  hoja',k,'largo %.1f mm'%(L[NF//2]*10))
        C3=np.array([cascara(p,gro) for p in P]); f=caras(NF,NS)
        t=C3[0][f]; 
        mete(C3,f,0,vi); HOJA[k]=dict(P=P,L=L,ph=ph,m=m,e1=e1,e2=e2,ax=ax); hojas.append(P)
    INFO[nom]=dict(c=(m+C[0]*e1+C[1]*e2).tolist(),ax=ax.tolist(),r=float(B[:,1].mean()))
    # cuánto hueco queda: área que rodean los bordes libres
    for al,n in ((0,'cerrada'),(2,'abierta')):
        q=np.vstack([p[al][:,-1] for p in hojas]); z=pl(q)[:,:2]; print('  %s: area entre bordes %.2f cm2'%(n,.5*abs(np.sum(z[:,0]*np.roll(z[:,1],-1)-z[:,1]*np.roll(z[:,0],-1)))))
# Cuerdas
def tubo(Ps,r,n=6):   # polilínea en tres posturas -> tubo
    o=[]
    for P in Ps:
        t=norm(np.gradient(P,axis=0)); u=np.cross(t,[.3,.8,.52]); u=norm(u); w=np.cross(t,u); g=np.linspace(0,2*np.pi,n,endpoint=False); o.append((P[:,None]+(u[:,None]*np.cos(g)[None,:,None]+w[:,None]*np.sin(g)[None,:,None])*r[:,None,None]).reshape(-1,3))
    I=np.arange(len(P)*n).reshape(-1,n); J=np.roll(I,-1,1); return np.array(o),np.vstack([np.c_[I[:-1].ravel(),J[:-1].ravel(),J[1:].ravel()],np.c_[I[:-1].ravel(),J[1:].ravel(),I[1:].ravel()]])
sw=lambda p:np.asarray(p,float)[...,[0,2,1]]; rai=[]; peor=0; clav=suel=0; sal=0
for n,vi in (('mitral',0),('tricuspide',2)):
    for ci,C in enumerate(json.load(open(O+'cuerdas_%s.json'%n))):
        pun=[(int(p[0]),p[1],sw(p[2:5])) for p in C['puntas']]; D=[]
        for k,t,q in pun:
            h=HOJA[k]; z=q-h['m']; f=np.arctan2(z@h['e2'],z@h['e1']); f=h['ph'][0]+((f-h['ph'][0]+np.pi)%(2*np.pi))-np.pi if False else f
            j=np.abs(np.angle(np.exp(1j*(h['ph']-f)))).argmin(); s={'borde':NS-1,'rugosa':NS-5}.get(t,NS//2); 
            D.append(h['P'][:,j,s]-q)
        LN=[(sw(l[0]),l[1]) for l in C['lineas']]; ra=sw(C['lineas'][0][0][0]); rai.append((n,C['o'],ra))
        key=lambda p:tuple(np.round(p,2)); 
        Dm=np.mean(D,0); q0=np.mean([p[2] for p in pun],0); L0=np.linalg.norm(q0+Dm[0]-ra); rg=np.random.default_rng(ci); sd=norm(np.cross(q0-ra,rg.normal(size=3)))
        am=[.13*np.sqrt(max(0,L0**2-np.linalg.norm(q0+Dm[k]-ra)**2)) for k in range(3)]; Lt=np.linalg.norm(q0-ra)
        # cada rama arranca en el punto de su madre que tiene más cerca y hereda su movimiento
        hx=[ra]; hd=[np.zeros((3,3))]; hl=[0.]; usa=set()
        fin=[l[-1] for l,_ in LN]; ini=[l[0] for l,_ in LN]
        for i,(l,r) in enumerate(LN):
            j=int(np.argmin(np.linalg.norm(np.array(hx)-l[0],axis=1))); d0,l0=hd[j],hl[j]; sal=max(sal,np.linalg.norm(hx[j]-l[0]))
            x=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l,axis=0),axis=1))]; x/=max(x[-1],1e-9); dp=[np.linalg.norm(p[2]-l[-1]) for p in pun]; jp=int(np.argmin(dp)); hoja=dp[jp]<.12
            l1=1. if hoja else max(l0,min(.9,np.linalg.norm(l[-1]-ra)/Lt)); d1=D[jp] if hoja else l1*np.mean([D[z] for z in np.argsort(dp)[:3]],0)
            w=l0+(l1-l0)*x; dd=np.array([d0+(d1-d0)*z for z in x]); P=np.array([l+dd[:,k]+sd*(am[k]*np.sin(np.pi*w))[:,None] for k in range(3)])
            hx+=list(l); hd+=list(dd); hl+=list(w)
            if hoja: peor=max(peor,max(np.linalg.norm(P[k][-1]-(l[-1]+D[jp][k])) for k in range(3))); clav+=1
            else: suel+=not any(np.linalg.norm(q-l[-1])<.05 for q in ini)
            T,f=tubo(P,np.full(len(l),max(r*.8,.02))); mete(T,f,1,vi)
print('puntas clavadas',clav,'finales sueltos',suel,'salto máximo rama-madre %.2f mm'%(sal*10))
print('cuerdas: separación máxima punta-hoja %.2f mm'%(peor*10))
# Papilares: van con la pared, sin deltas
for n in sys.argv[1:] or ('atlas_375.obj','atlas_376.obj','atlas_377.obj','atlas_378.obj','papilar_pm.obj'):
    v,f=obj(O+n); f=f[:,::-1]; print(n,'centro',v.mean(0).round(1),'raices cerca',sum(np.linalg.norm(v-r,axis=1).min()<.25 for _,_,r in rai)); mete(np.array([v,v,v]),f,2,0)
P=np.concatenate(V3,1); f=np.vstack(FA); u0=np.vstack(UV0)
def nor(v): n=np.zeros_like(v); t=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); [np.add.at(n,f[:,k],t) for k in range(3)]; return norm(n)
n0,n2=nor(P[0]),nor(P[2]); dm,da=P[1]-P[0],P[2]-P[0]
if __name__=='__main__':
    # a glTF: metros, y arriba (se intercambian y y z: cambia la mano, se invierten las caras)
    g=lambda a:a[:,[0,2,1]].astype('<f4'); at=dict(POSITION=g(P[0]/100),NORMAL=g(n0),TEXCOORD_0=u0,TEXCOORD_1=dm[:,:2],TEXCOORD_2=np.c_[dm[:,2],da[:,0]],TEXCOORD_3=da[:,1:],TEXCOORD_4=n2[:,:2],TEXCOORD_5=np.c_[n2[:,2],n2[:,2]*0])
    b=b'';bv=[];ac=[];AT={}
    for k,a in at.items(): a=np.ascontiguousarray(a,'<f4'); AT[k]=len(ac); bv.append(dict(buffer=0,byteOffset=len(b),byteLength=a.nbytes)); q=dict(bufferView=len(bv)-1,componentType=5126,count=len(a),type='VEC%d'%a.shape[1]); q.update(dict(min=a.min(0).tolist(),max=a.max(0).tolist()) if k=='POSITION' else {}); ac.append(q); b+=a.tobytes()
    ff=np.ascontiguousarray(f[:,::-1],'<u4'); bv.append(dict(buffer=0,byteOffset=len(b),byteLength=ff.nbytes)); ac.append(dict(bufferView=len(bv)-1,componentType=5125,count=ff.size,type='SCALAR')); b+=ff.tobytes()
    J=json.dumps(dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name='valvas')],meshes=[dict(name='valvas',primitives=[dict(attributes=AT,indices=len(ac)-1)])],accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(b))])).encode(); J+=b' '*(-len(J)%4)
    open('valvas.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(J)+len(b))+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',len(b),0x4E4942)+b)
    json.dump(INFO,open('valvas.json','w'),indent=1); print(P.shape[1],'puntos',len(f),'triangulos'); print(json.dumps({k:[np.round(v['c'],2).tolist(),np.round(v['ax'],2).tolist(),round(v['r'],2)] for k,v in INFO.items()}))
    from PIL import Image,ImageDraw
    im=Image.new('RGB',(1840,1380),'white'); dr=ImageDraw.Draw(im); T=[]; col={0:(222,170,130),1:(120,130,150),2:(170,60,55)}
    for vi,(nom,*_) in enumerate(VAL):
        I=INFO[nom]; ax=np.array(I['ax']); mm=np.array(I['c']); e1=norm(np.cross(ax,[0,0,1.] if abs(ax[2])<.9 else [0,1.,0])); e2=np.cross(ax,e1); K=(u0[f[:,0],1]==vi)&(u0[f[:,0],0]<2)
        for fi,(po,ej) in enumerate(((0,(e1,e2,-ax)),(2,(e1,e2,-ax)),(2,(e1,ax,e2)))):
            q=(P[po]-mm)@np.array(ej).T; t=q[f[K]]; nn=norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])); s=.35+.65*abs(nn@norm(np.array([.4,.3,.85])))
            T+=[(t[i,:,2].mean(),vi,fi,t[i,:,:2],tuple(int(z*s[i]) for z in col[int(u0[f[K][i,0],0])])) for i in range(len(t))]
    for d,k,fi,t,cc in sorted(T,key=lambda z:z[0]): dr.polygon([(k*460+230+p[0]*88,fi*460+230-p[1]*88) for p in t],fill=cc)
    im.save('%USERPROFILE%/AppData/Local/Temp/claude/s/209094506157/scratchpad/est/v2.png')
