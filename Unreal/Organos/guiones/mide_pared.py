# Mide por separado: pared libre del ventriculo izquierdo, pared libre del derecho y tabique.
import numpy as np
from corta import obj, ejes, corte
def contorno2d(n,c,nrm,e1,e2):
    S=corte(n,c,nrm)
    return np.array([[[ (p-c)@e1,(p-c)@e2 ] for p in s] for s in S]) if len(S) else np.zeros((0,2,2))
def cruces(S,o,u):
    R=[]
    for a,b in S:
        pa=a-o;pb=b-o
        na=pa[0]*u[1]-pa[1]*u[0];nb=pb[0]*u[1]-pb[1]*u[0]
        if na*nb<0:
            w=na/(na-nb);p=pa+(pb-pa)*w;s=p@u
            if s>0: R.append(s)
    return np.array(sorted(R))
c,L,r,ap,ba=ejes();e1=r;e2=np.cross(L,r)
print('%-8s %-26s %-26s %-18s'%('nivel','pared libre izquierda','pared libre derecha','tabique'))
RES={}
for t,nom in ((.35,'base'),(.55,'medio'),(.75,'punta')):
    cq=ba+(ap-ba)*t
    W=contorno2d('pared_ventriculo',cq,L,e1,e2)
    CI=contorno2d('cavidad_vi',cq,L,e1,e2);CD=contorno2d('cavidad_vd',cq,L,e1,e2)
    if not len(CI) or not len(CD): print(nom,'sin cavidad');continue
    oi=np.array([(s[0]+s[1])/2 for s in CI]).mean(0); od=np.array([(s[0]+s[1])/2 for s in CD]).mean(0)
    d=od-oi; d/=np.linalg.norm(d)             # del izquierdo hacia el derecho
    gi=[];gd=[]
    for k in range(180):
        a=2*np.pi*k/180;u=np.array([np.cos(a),np.sin(a)])
        if u@d<-.35:                           # lado libre del izquierdo (lejos del derecho)
            q=cruces(CI,oi,u);w=cruces(W,oi,u)
            if len(q) and len(w)>=2: gi.append(w[w>q[0]][-1]-q[0] if (w>q[0]).any() else np.nan)
        if u@d>.35:                            # lado libre del derecho
            q=cruces(CD,od,u);w=cruces(W,od,u)
            if len(q) and len(w)>=1 and (w>q[0]).any(): gd.append(w[w>q[0]][-1]-q[0])
    gi=np.array([x for x in gi if np.isfinite(x)]);gd=np.array([x for x in gd if np.isfinite(x)])
    # tabique: de la pared del izquierdo a la del derecho, por la linea que une los dos centros
    qi=cruces(CI,oi,d);qd=cruces(CD,oi,d)
    tab=qd[0]-qi[0] if len(qi) and len(qd) and qd[0]>qi[0] else np.nan
    RES[nom]=(np.median(gi)*10,np.median(gd)*10,tab*10)
    print('%-8s %6.1f mm (n=%d)        %6.1f mm (n=%d)        %6.1f mm'%(nom,np.median(gi)*10,len(gi),np.median(gd)*10,len(gd),tab*10))
print()
print('Lo normal en un hombre adulto, al final del llenado:')
print('  pared libre izquierda   6 a 10 mm')
print('  pared libre derecha     3 a 5 mm')
print('  tabique                 6 a 10 mm')
