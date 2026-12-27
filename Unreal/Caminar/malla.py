import json,struct,numpy as np,os
G='@BODY_DESIGN_ROOT@/Unreal/Guiones/'; J=json.load(open(G+'datos.json',encoding='utf8'))
def carga(s):
    b=open(f'{G}../Fuente/{s}.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); o=28+n; a=j['accessors']; v=j['bufferViews']
    g=lambda i,t,c:np.frombuffer(b,t,a[i]['count']*c,o+v[i]['byteOffset']).reshape(-1,c)
    return (g(0,'<f4',3)[:,[0,2,1]]*100.).astype(float), np.rint(g(3,'<f4',2)[:,0]).astype(int), g(5,'<u4',1).reshape(-1,3)
