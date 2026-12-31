import json,struct,numpy as np
F='@BODY_DESIGN_ROOT@/Unreal/'
def glb(s):
    b=open(F+'Fuente/%s.glb'%s,'rb').read();o=12
    while o<len(b):
        k,t=struct.unpack_from('<II',b,o);o+=8
        if t==0x4E4F534A:g=json.loads(b[o:o+k])
        else:B=b[o:o+k]
        o+=k
    p=g['meshes'][0]['primitives'][0]
    def a(i):
        q=g['accessors'][i];v=g['bufferViews'][q['bufferView']];c={'VEC3':3,'VEC2':2,'SCALAR':1}[q['type']];d={5126:'<f4',5125:'<u4',5123:'<u2'}[q['componentType']]
        return np.frombuffer(B,d,q['count']*c,v.get('byteOffset',0)+q.get('byteOffset',0)).reshape(-1,c)
    r={k:a(i) for k,i in p['attributes'].items()};r['F']=a(p['indices']).reshape(-1,3);return r
def pieza(R,i):   # vertices unidos, en cm Unreal (x, z, y)
    m=np.round(R['TEXCOORD_0'][:,0]).astype(int)==i; f=R['F'][m[R['F'][:,0]]]; u,j=np.unique(f,return_inverse=True); v=R['POSITION'][u][:,[0,2,1]]*100.
    q,k=np.unique(np.round(v,4),axis=0,return_inverse=True); return q,k.ravel()[j.reshape(-1,3)]
def obj(p):
    V,G=[],[]
    for l in open(p):
        s=l.split()
        if s and s[0]=='v':V.append([float(x) for x in s[1:4]])
        elif s and s[0]=='f':G.append([int(x.split('/')[0])-1 for x in s[1:4]])
    return np.array(V)[:,[0,2,1]],np.array(G)
