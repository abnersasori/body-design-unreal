# Diametro de un tubo: se mide el area de su corte perpendicular a su propio eje.
import numpy as np
from corta import obj, corte
def diametro(n,frac=.5):
    v,f=obj(n);c0=v.mean(0);_,_,W=np.linalg.svd(v-c0,full_matrices=False);ax=W[0]
    t=(v-c0)@ax;c=c0+ax*(t.min()+(t.max()-t.min())*frac)
    S=corte(n,c,ax)
    if not len(S): return None
    p=np.array([(s[0]+s[1])/2 for s in S]);e1=W[1];e2=W[2]
    q=np.c_[(p-c)@e1,(p-c)@e2];o=q.mean(0);r=np.linalg.norm(q-o,axis=1)
    return 2*np.median(r)*10, len(S), np.linalg.norm(v[((v-c0)@ax).argmax()]-v[((v-c0)@ax).argmin()])
for n in ('aorta','tronco_pulmonar','cavas'):
    d=diametro(n)
    if d: print('%-16s diametro %.1f mm (%d cortes), largo %.1f cm'%(n,d[0],d[1],d[2]))
