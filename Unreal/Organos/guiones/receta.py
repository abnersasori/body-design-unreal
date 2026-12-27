# Cuantas cuerdas, de donde a donde y de que grosor. Cada numero con su fuente.
#  MITRAL
#   Por papilar: 5 a la valva anterior, 6 a la posterior y 1 a su comisura (Candir 2025, tabla 6, 89 corazones sanos:
#   anterolateral 5,3 / 5,6 / 1,2; posteromedial 5,0 / 6,0 / 1,1). Coincide con Mundra 2018 (12,45 y 9,67) y Barry 2023 (11,7 y 9,6).
#   Mas 3 basales de la pared a la valva posterior (numero supuesto). Total 27; Lam 1970 da de 15 a 32.
#   Puntas: 50 anterior (29 borde, 22 rugosa) y 56 posterior (31 y 22): medianas de Mundra 2018.
#   Grosor: sosten 1,27 +- 0,27 y ramas del borde 0,57 +- 0,11 mm: Zuo 2016, medidos. Troncos 0,84 y 0,65, comisurales
#   0,70 y 1,0, basales 0,40 mm: Lam 1970, de segunda mano.
#  TRICUSPIDE
#   7 anterior, 6 posterior, 9 septal, 3 comisurales = 25: Silver 1971 (50 valvulas), leido en el resumen.
#   Puntas: 72,7 +- 13,4 (Skwarek 2007); aqui 3 por cuerda.
#   Grosor: 1,2 anterior, 0,8 posterior, 0,9 septal; comisurales 1,1 / 0,9 / 1,1 mm: Kocak 2004.
#   Un 44 % nace de la pared o del tabique, tambien casi todas las anteroseptales: Khan (25 corazones).
#  El sitio exacto de cada cuerda NO esta publicado: se reparten parejas a lo largo del borde.
import sys
from rejilla import Rejilla
from teje import *
EJ=.47*e1-.88*e2                       # de la comisura anterolateral a la posteromedial
HM,HT=None,None
rng=np.random.default_rng(7)
MURO=TAPA=lambda p:np.zeros(len(p),bool)      # se cambia por la pared de verdad al tejer
def nacimientos(v,f,dd,n,radio=.55):
    """n puntos repartidos por la parte alta de los dedos del papilar, un poco metidos en el musculo."""
    N=normales(v,f);a=v[f];g=rng.random((60,len(f),2));g=np.where(g.sum(2,keepdims=True)>1,1-g,g)
    P=(a[:,0]+g[...,:1]*(a[:,1]-a[:,0])+g[...,1:]*(a[:,2]-a[:,0])).reshape(-1,3)
    fn=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-12;fn=np.tile(fn,(60,1))
    d=np.min([np.linalg.norm(P-v[k],axis=1) for k in dd],axis=0);m=(d<radio)&(fn@L>-.2)&~(MURO(P+fn*.12)|MURO(P+fn*.25)|MURO(P+fn*.4));P,fn=P[m],fn[m]
    RP=Rejilla(v.min(0)-.1,v.max(0)+.1,.03);XP=RP.llena(v,f);m=RP.mira(XP,P-fn*.08)&RP.mira(XP,P-fn*.16)      # con carne detras: que no asome por el otro lado
    if m.sum()>=5*n: P,fn=P[m],fn[m]
    else: print("   aviso: pocos sitios con carne detras",int(m.sum()),"de",len(m))
    s=[int((P@L).argmax())];D_=np.linalg.norm(P-P[s[0]],axis=1)
    while len(s)<n: k=int(D_.argmax());s.append(k);D_=np.minimum(D_,np.linalg.norm(P-P[k],axis=1))
    return P[s]-fn[s]*.05,fn[s]
def reparte(orgs,metas):
    """Une nacimientos y destinos con el menor recorrido total (intercambios hasta que no mejora)."""
    O_,M_=np.array(orgs),np.array(metas);C=np.linalg.norm(O_[:,None]-M_[None],axis=2)**2
    for i in range(len(O_)):                 # un camino recto tapado por la pared sale caro
        for j in range(len(M_)): C[i,j]+=1.5*TAPA(O_[i]+(M_[j]-O_[i])*np.linspace(.12,.9,30)[:,None]).sum()
    C=np.hstack([C,np.zeros((len(O_),len(O_)-len(M_)))]);p=list(range(len(O_)));ok=True
    while ok:
        ok=False
        for i in range(len(p)):
            for j in range(i):
                if C[i,p[i]]+C[j,p[j]]>C[i,p[j]]+C[j,p[i]]+1e-9: p[i],p[j]=p[j],p[i];ok=True
    return p
def puntas(h,s,ancho,marg,rug,desde,hr=(.25,.45)):
    """ramas de una cuerda: cada una con puntas en el borde y, si toca, en la zona rugosa"""
    k=max(marg,rug);G=[[] for _ in range(max(1,min(3,k)))]
    for n,z in ((marg,'borde'),(rug,'rugosa')):
        for j in range(n):
            u=np.clip(s+ancho*((j+.5)/n-.5),.02,.98);q=rng.uniform(.03,.07) if z=='borde' else rng.uniform(*hr)
            p,no=h.punto(u,q,desde);G[min(len(G)-1,int(j*len(G)/n))].append((p,no,h.i,z))
    return [g for g in G if g]
def monta(T,plan,musc):
    """plan: (nombre,tipo,musculo,destinos por rama,grosor,corte)"""
    for k,(v,f,dd) in musc.items():
        x=[y for y in plan if y[2]==k]
        if not x: continue
        O_,N_=nacimientos(v,f,dd,2*len(x));m=[np.mean([q[0] for g in y[3] for q in g],0) for y in x];p=reparte(O_,m)
        for i,j in enumerate(p):
            if j>=len(x): continue
            y=x[j];T.cuerda(y[0],y[1],O_[i],N_[i],y[3],y[4],y[5],k)
def clava(q,fuera):
    """mete el nacimiento 0,6 mm en la carne de la pared, aunque haya rendija entre la cavidad y el musculo"""
    for t in np.arange(.0,.5,.01):
        if MURO((q+fuera*t)[None])[0] and MURO((q+fuera*(t+.06))[None])[0]: return q+fuera*(t+.06)
    g=np.random.default_rng(5).normal(size=(6000,3))*.22;g=g[np.argsort(np.linalg.norm(g,axis=1))]      # no hay de frente: el musculo mas cercano
    for d in g[MURO(q+g)]:
        k=q+d
        if all(MURO((k+u)[None])[0] for u in .03*np.vstack([np.eye(3),-np.eye(3)])): print('   clavada en el musculo mas cercano, a %.1f mm'%(np.linalg.norm(d)*10));return k
    print('   aviso: sin musculo cerca de',q.round(2));return q+fuera*.05
def pared(p,atras,malla_,sep):
    """punto de la pared mas cercano a una meta"""
    q=cerca(p+atras,*malla_);return q
def mitral():
    T=Tejedor();A,P=Hoja(1937,EJ),Hoja(1947,EJ);pm=lee(D+'papilar_pm.obj');v,f,d4=dedos(374);AL=dedos(376);PM=(pm[0],pm[1],d4)
    M={'AL':AL,'PM':PM};ce={k:M[k][0][M[k][2]].mean(0) for k in M};plan=[]
    # valva anterior: 5 de cada papilar, una de ellas la de sosten
    for j in range(8):
        s=(j+.5)/8;k='AL' if j<4 else 'PM';plan.append(('A%d'%(j+1),'rugosa',k,puntas(A,s,1/8,4 if j in(1,2,3,5,6) else 3,1 if j in(0,7) else 2,ce[k]),.84,.62))
    for s,k in ((.3,'AL'),(.7,'PM')): plan.append(('sosten '+k,'sosten',k,[[(*A.punto(s+u,.55+w,ce[k]),1937,'rugosa')] for u,w in ((-.05,0),(-.015,.08),(.02,.08),(.055,0))],1.27,.8))
    # valva posterior: 6 de cada papilar + 3 basales de la pared
    for j in range(12):
        s=(j+.5)/12;k='AL' if j<6 else 'PM';plan.append(('P%d'%(j+1),'rugosa',k,puntas(P,s,1/12,3 if j%2 or j==4 or j==6 else 2,1 if j in(0,11) else 2,ce[k],(.2,.4)),.65,.62))
    for s,k,g in ((.03,'AL',.70),(.97,'PM',1.0)):
        plan.append(('comisural '+k,'comisural',k,[[(*h.punto(abs(s-u),.05,ce[k]),h.i,'borde')] for h,u in ((A,.05),(A,.0),(P,.0),(P,.05),(P,.09))],g,.7))
    # la cabeza baja del anterolateral tambien lleva cuerdas (en el atlas las tenia): las tres del centro
    v,f,dd=AL;bajo=min(dd,key=lambda k:v[k]@L);M['AL bajo']=(v,f,[bajo]);M['AL']=(v,f,[k for k in dd if k!=bajo])
    plan=[(*y[:2],'AL bajo' if y[0] in('A4','P5','P6') else y[2],*y[3:]) for y in plan]
    monta(T,plan,M);W=corta.obj('cavidad_vi')
    for s in (.25,.5,.75):
        p,no=P.punto(s,.8,P.v.mean(0)-L*2);fu=uni((p-A.v.mean(0))-((p-A.v.mean(0))@L)*L);q=pared(p,fu*.3-L*.75,W,0);T.cuerda('basal','basal',clava(q,uni(q-p)),uni(p-q),[[(p,no,1947,'basal')]],.40,1,'pared')
    return T,M
def tricuspide():
    T=Tejedor();vd=corta.obj('cavidad_vd')[0].mean(0);H={i:Hoja(i,e1) for i in (1938,1948,1951)}
    M={k:dedos(k) for k in (375,377,378)};ce={k:M[k][0][M[k][2]].mean(0) for k in M};plan=[];W=corta.obj('cavidad_vd')
    VEC={(1938,378):1951,(1948,375):1938,(1951,377):1948}      # valva vecina del lado de cada papilar
    def lado(i,k):                                             # True: ese lado es s=0
        o=H[VEC[i,k]].borde;d=lambda p:np.linalg.norm(o-p,axis=1).min();return d(H[i].borde[0])<d(H[i].borde[-1])
    def rep(i,n,otro,m,ppal,g,nom):
        """n cuerdas; las m del extremo que mira a 'otro' nacen de el, las demas del principal"""
        ini=lado(i,otro) if otro else True
        for j in range(n):
            jj=j if ini else n-1-j;k=otro if (otro and jj<m) else 'pared' if (i==1948 and jj==n-1) else ppal;s=(j+.5)/n   # la ultima posterior, de la pared: Khan
            plan.append(('%s%d'%(nom,j+1),'rugosa',k,puntas(H[i],s,1/n,2,1,ce[k] if k!='pared' else vd),g,.62))
    rep(1938,7,378,2,375,1.2,'A');rep(1948,6,375,2,377,.8,'P')
    # septal: 9; 5 nacen del tabique, las de en medio
    hs=H[1951];ini=lado(1951,377)
    for j in range(9):
        jj=j if ini else 8-j;s=(j+.5)/9;k=377 if jj==0 else 378 if jj>=6 else 'pared'
        plan.append(('S%d'%(j+1),'rugosa' if k!='pared' else 'tabique',k,puntas(hs,s,1/9,2,1,ce[k] if k!='pared' else hs.v.mean(0)-L*2,(.2,.35)),.9,.6))
    # comisuras: entre las dos valvas cuyos extremos estan mas juntos
    for a,b,k,g in ((1938,1948,375,1.1),(1948,1951,'pared',.9),(1938,1951,'pared',1.1)):
        ck=ce[k] if k!='pared' else H[a].v.mean(0)-L*2;o=min(((np.linalg.norm(H[a].borde[x]-H[b].borde[y]),x,y) for x in (0,-1) for y in (0,-1)));u=lambda x,w:w if x==0 else 1-w
        plan.append(('comisural %d-%d'%(a,b),'comisural',k,[[(*H[a].punto(u(o[1],.06),.05,ck),a,'borde')],[(*H[a].punto(u(o[1],.0),.05,ck),a,'borde')],[(*H[b].punto(u(o[2],.05),.05,ck),b,'borde')]],g,.72))
    monta(T,plan,M)
    for y in plan:
        if y[2]=='pared':
            m=np.mean([q[0] for g in y[3] for q in g],0);w,f=W;ij=w[f].mean(1);cen=(ij-m);h=-(cen@L);l=np.linalg.norm(cen+np.outer(h,L),axis=1)
            q=ij[np.where((h>.7)&(h<1.5),l,9).argmin()];q=cerca(q,*W);T.cuerda(y[0],y[1],clava(q,uni(q-m)),uni(m-q),y[3],y[4],y[5],'tabique')
    return T,M
def teje(n):
    global MURO,TAPA
    cv=corta.obj('cavidad_vi' if n=='mitral' else 'cavidad_vd');RJ=Rejilla(cv[0].min(0)-1.5,cv[0].max(0)+1.5,.03);X=RJ.llena(*corta.obj('pared_ventriculo'))&~RJ.llena(*cv);mu=X.copy();MURO=TAPA=lambda p:RJ.mira(mu,p)
    T,M=(mitral if n=='mitral' else tricuspide)()
    for y in [lee(D+'%d.obj'%i) for i in HOJAS if HOJAS[i].startswith(n)]+[(v,f) for v,f,_ in M.values()]: X|=RJ.llena(*y)
    print(n,'chocan aun:',T.esquiva(lambda q:int(RJ.mira(X,q).sum())) or 'ninguna','; retocadas',sum('comba' in x for x in T.C))
    graba(D+'cuerdas_%s.obj'%n,*T.malla());graba(D+'cuerdas_%s_papilar.obj'%n,*T.malla(lambda x:x['o'] not in('pared','tabique')));print(n,len(T.C),'cuerdas,',sum(len(x['puntas']) for x in T.C),'puntas')
    for x in T.C: print('  %-20s %-10s de %-8s %2d puntas  %.2f mm  largo %.0f'%(x['n'],x['t'],x['o'],len(x['puntas']),x['d'],x['largo']))
    json.dump([dict(n=x['n'],t=x['t'],o=str(x['o']),d=x['d'],largo=round(x['largo'],1),corto_largo=[round(k,1) for k in x['ext']],puntas=[[p[2],p[3]]+p[0].round(3).tolist() for p in x['puntas']],lineas=[[P.round(3).tolist(),round(R,4),a,b] for P,R,a,b in x['T']]) for x in T.C],open(D+'cuerdas_%s.json'%n,'w'))
if __name__=='__main__':                    # python receta.py mitral | tricuspide
    import json
    for n in sys.argv[1:] or ('mitral','tricuspide'): teje(n)
