# Pares de triangulos que se cruzan, en una malla (same=True) o entre dos.
import numpy as np
def cross(v1,f1,v2,f2,same):
    T1=v1[f1];T2=v2[f2];C1=T1.mean(1);C2=T2.mean(1);r1=np.linalg.norm(T1-C1[:,None],axis=2).max(1);r2=np.linalg.norm(T2-C2[:,None],axis=2).max(1)
    lo2,hi2=T2.min(1),T2.max(1);H=[]
    for i in range(0,len(f1),500):
        c=C1[i:i+500];d=((c*c).sum(1)[:,None]+(C2*C2).sum(1)-2*c@C2.T);I,J=np.where(d<(r1[i:i+500,None]+r2[None])**2);I=I+i
        m=((T1[I].min(1)<=hi2[J])&(T1[I].max(1)>=lo2[J])).all(1);I=I[m];J=J[m]
        if same:
            m=~(f1[I][:,:,None]==f2[J][:,None,:]).any((1,2));I=I[m];J=J[m]
        if not len(I): continue
        a,b,c=(T2[J][:,k] for k in range(3));n=np.cross(b-a,c-a);hit=np.zeros(len(I),bool)
        for x,y in((0,1),(1,2),(2,0)):
            p=T1[I][:,x];q=T1[I][:,y];dp=((p-a)*n).sum(1);dq=((q-a)*n).sum(1);ok=dp*dq<0
            t=dp/np.where(dp==dq,1,dp-dq);z=p+t[:,None]*(q-p)
            s=[(np.cross(w-u,z-u)*n).sum(1) for u,w in((a,b),(b,c),(c,a))]
            hit|=ok&(s[0]>0)&(s[1]>0)&(s[2]>0)
        H.append(np.c_[I[hit],J[hit]])
    return np.vstack(H) if H else np.zeros((0,2),int)
