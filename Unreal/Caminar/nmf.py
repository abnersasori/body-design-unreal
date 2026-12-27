import numpy as np,sys
def nmf(X,k,rng):
    W=rng.random((8,k))+.1;H=rng.random((k,X.shape[1]))+.1
    for _ in range(400):
        H*=(W.T@X)/(W.T@W@H+1e-9);W*=(X@H.T)/(W@H@H.T+1e-9)
    return W,H
N='GLU HFL RF HAM VAS GAS SOL TA'.split()
for n in sys.argv[1:]:
    A=np.loadtxt(n)
    if A.size==0: print(n,'no camina');continue
    for s,q in((0,'izq (danada)'),(1,'der')):
        X=A[:,8*s:8*s+8].T;X=np.array([np.convolve(r,np.ones(9)/9,'same') for r in X]);X/=X.max(1,keepdims=True)+1e-9;o=[]
        for k in range(1,7):
            b=max((nmf(X,k,np.random.default_rng(i)) for i in range(3)),key=lambda t:-((X-t[0]@t[1])**2).sum());E=X-b[0]@b[1];tot=1-(E**2).sum()/(X**2).sum();mn=(1-(E**2).sum(1)/(X**2).sum(1)).min();o.append((k,tot,mn))
        k=next((k for k,t,m in o if m>=.9),7);print(n,q,'ordenes:',k,' '.join('%d:%.0f/%.0f'%(a,100*b,100*c) for a,b,c in o))
