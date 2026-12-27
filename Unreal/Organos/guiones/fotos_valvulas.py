# python fotos_valvulas.py mit_antes mit_nueva mit_dentro tri_antes tri_nueva tri_dentro   (Blender oculto, una tras otra)
import subprocess,sys,os
BL='C:/Program Files/Blender Foundation/Blender 4.4/blender.exe'
E=dict(os.environ,MOTOR='ciclos',PX='1000',MU='40')      # EEVEE se queda colgado oculto en este equipo
for v in sys.argv[1:]:
    try: x=subprocess.run([BL,'-b','--factory-startup','-noaudio','-P',os.path.abspath('foto_bl.py'),'--',v,'../fotos/valv_%s.png'%v],capture_output=True,text=True,env=E,timeout=120,creationflags=subprocess.CREATE_NO_WINDOW|0x4000);print(v,'ok' if 'Saved' in x.stdout else x.stdout[-400:])
    except subprocess.TimeoutExpired: print(v,'cortado a 120 s')
