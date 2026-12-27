# Lee Fuente/*.glb y separa las piezas. Unidades del archivo: metros.
import json,struct,numpy as np,os
U='@BODY_DESIGN_ROOT@/Unreal/'
P=json.load(open(U+'Fuente/piezas.json',encoding='utf8'))
CT={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'};NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)
def glb(f):
    b=open(U+f'Fuente/{f}.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:]
    def ac(i):
        a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];t=np.dtype(CT[a['componentType']]);c=NC[a['type']]
        o=v.get('byteOffset',0)+a.get('byteOffset',0);s=v.get('byteStride') or t.itemsize*c
        q=np.lib.stride_tricks.as_strided(np.frombuffer(B,'u1',s*(a['count']-1)+t.itemsize*c,o),(a['count'],t.itemsize*c),(s,1))
        return np.frombuffer(q.tobytes(),t).reshape(a['count'],c)
    p=J['meshes'][0]['primitives'][0];return {k:ac(i) for k,i in p['attributes'].items()},ac(p['indices']).reshape(-1,3).astype(int)
def suelda(v,f,e=1e-5):
    k=np.round(v/e).astype('i8');_,i,j=np.unique(k,axis=0,return_index=True,return_inverse=True);f=j.ravel()[f]
    f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])];return v[i],f
def mide(v,f):
    v,f=suelda(v,f);e=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1);_,c=np.unique(e,axis=0,return_counts=True)
    a,b,c3=v[f[:,0]],v[f[:,1]],v[f[:,2]];n=np.cross(b-a,c3-a);vol=np.einsum('ij,ij->',a,np.cross(b,c3))/6
    return dict(tri=len(f),area=np.linalg.norm(n,axis=1).sum()/2*1e4,vol=vol*1e6,abiertos=int((c==1).sum()),raros=int((c>2).sum()),lo=(v.min(0)*100).round(1).tolist(),hi=(v.max(0)*100).round(1).tolist())
