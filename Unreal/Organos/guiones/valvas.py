import subprocess,os,numpy as np
from separa import HOJAS,separa,L,r
from mallas import mide
D=os.path.abspath('../malla/valvas').replace('\\','/');os.makedirs(D,exist_ok=True)
BL='C:/Program Files/Blender Foundation/Blender 4.4/blender.exe'
def graba(p,v,f):
    with open(p,'w') as o:
        o.write(''.join('v %.5f %.5f %.5f\n'%tuple(x) for x in v));o.write(''.join('f %d %d %d\n'%tuple(x+1) for x in f))
def lee(p):
    V=[];F=[]
    for l in open(p):
        s=l.split();(V if s[0]=='v' else F).append(s[1:4])
    return np.array(V,float),np.array(F,int)-1
if __name__=='__main__':
    S={}
    for i in HOJAS: S[i]=separa(i);graba(f'{D}/{i}.crudo.obj',*S[i]['cuerpo'])
    x=subprocess.run([BL,'-b','--factory-startup','-noaudio','-P',os.path.abspath('alisa_bl.py'),'--',D],capture_output=True,text=True,creationflags=subprocess.CREATE_NO_WINDOW|0x4000)
    print('\n'.join(l for l in (x.stdout+x.stderr).splitlines() if 'VALVA' in l or 'Error' in l))
    for i,n in HOJAS.items():
        a=mide(*(lambda q:(q[0]/100,q[1]))(S[i]['cuerpo']));b=mide(*(lambda q:(q[0]/100,q[1]))(lee(f'{D}/{i}.obj')))
        print('%-22s volumen %.2f -> %.2f cm3, abiertos %d raros %d'%(n,a['vol'],b['vol'],b['abiertos'],b['raros']))
