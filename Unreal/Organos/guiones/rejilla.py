# Rejilla de ocupacion: dice al momento si un punto cae dentro de una malla.
import numpy as np
class Rejilla:
    def __init__(o,lo,hi,p=.04): o.lo=np.array(lo,float);o.p=p;o.n=np.ceil((np.array(hi)-o.lo)/p).astype(int)+1
    def llena(o,v,f):
        X=np.zeros(o.n+[0,0,1],bool);q=(v-o.lo)/o.p+np.array([1.3e-4,2.7e-4,0])
        for a,b,d in q[f]:
            x0,x1=max(0,int(np.ceil(min(a[0],b[0],d[0])))),min(o.n[0]-1,int(max(a[0],b[0],d[0])));y0,y1=max(0,int(np.ceil(min(a[1],b[1],d[1])))),min(o.n[1]-1,int(max(a[1],b[1],d[1])))
            if x1<x0 or y1<y0: continue
            D=(b[0]-a[0])*(d[1]-a[1])-(d[0]-a[0])*(b[1]-a[1])
            if abs(D)<1e-12: continue
            gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1),indexing='ij');u=((gx-a[0])*(d[1]-a[1])-(d[0]-a[0])*(gy-a[1]))/D;w=((b[0]-a[0])*(gy-a[1])-(gx-a[0])*(b[1]-a[1]))/D
            m=(u>=0)&(w>=0)&(u+w<=1);z=a[2]+u*(b[2]-a[2])+w*(d[2]-a[2]);k=np.clip(np.ceil(z[m]),0,o.n[2]).astype(int);np.logical_xor.at(X,(gx[m],gy[m],k),True)
        return np.logical_xor.accumulate(X,axis=2)[:,:,:-1]
    def mira(o,X,p):
        k=np.round((p-o.lo)/o.p).astype(int);ok=((k>=0)&(k<o.n)).all(-1);k=np.clip(k,0,o.n-1);return X[k[...,0],k[...,1],k[...,2]]&ok
