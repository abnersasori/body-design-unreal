# Busca donde poner los papilares derechos: mas cerca de la valva, igual de hundidos y en la MISMA pared que en el atlas.
from receta import *
C=corta.obj('cavidad_vd');W=corta.obj('pared_ventriculo');VI=corta.obj('cavidad_vi')[0]
R=Rejilla(C[0].min(0)-2,C[0].max(0)+2,.06);XC=R.llena(*C);XW=R.llena(*W)&~XC;g=np.random.default_rng(1)
H={i:Hoja(i,e1).borde for i in (1938,1948,1951)}
def pts(v,f,n=150):
    r_=Rejilla(v.min(0)-.1,v.max(0)+.1,.05);k=np.argwhere(r_.llena(v,f));return r_.lo+k[g.choice(len(k),n,False)]*r_.p
dvi=lambda P:np.sqrt(((P[:,None]-VI[None,::3])**2).sum(2).min(1))
def rot(P,a,ce): x,y=(P-ce)@e1,(P-ce)@e2;z=(P-ce)@L;k,s=np.cos(a),np.sin(a);return ce+np.outer(k*x-s*y,e1)+np.outer(s*x+k*y,e2)+np.outer(z,L)
for k,hs in [x for x in ((375,(1938,1948)),(377,(1948,1951))) if str(x[0]) in sys.argv]:
    v,f,dd=dedos(k);P=pts(v,f);t=v[dd];ce=v.mean(0);bw=R.mira(XW,P);bc=R.mira(XC,P);D0=dvi(P[bw]).mean()
    lib=lambda q:R.mira(XC,q).mean()
    print(k,'atlas: cavidad %.2f musculo %.2f; la parte hundida esta a %.0f mm de la cavidad izquierda; dedos libres %.2f'%(bc.mean(),bw.mean(),D0*10,lib(t)))
    S=[];fa=1-bc.mean()-bw.mean();print('   fuera en el atlas %.2f'%fa)
    for z in np.arange(0,3.1,.5):
        for a in np.radians(np.arange(-90,91,30)):
            Q0,t0=rot(P,a,ce)+L*z,rot(t,a,ce)+L*z
            for x in np.arange(-3,3.1,.3):
                for y in np.arange(-3,3.1,.3):
                    s=x*e1+y*e2;Q=Q0+s;w=R.mira(XW,Q);c_=R.mira(XC,Q);fu=1-w.mean()-c_.mean()
                    if fu>.10 or abs(c_.mean()-bc.mean())>.15 or lib(t0+s)<.99: continue
                    di=np.mean([np.linalg.norm(H[i][:,None]-(t0+s)[None],axis=2).min(1).mean() for i in hs])
                    S.append((di*10,z*10,np.degrees(a),x*10,y*10,c_.mean(),fu,Q))
    S.sort(key=lambda q:q[0]);n=0
    for q in S:
        w=R.mira(XW,q[7]);dv=dvi(q[7][w]).mean()
        if abs(dv-D0)>.7: continue
        print('   a la valva %.0f mm: sube %.0f gira %.0f lado %.1f,%.1f cavidad %.2f fuera %.2f, a %.0f mm de la izquierda'%(*q[:7],dv*10));n+=1
        if n==5: break
