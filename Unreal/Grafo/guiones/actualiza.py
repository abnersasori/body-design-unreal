# Rehace todo, en orden y sin abrir ventanas:  python actualiza.py          (grafo, comprobación, dependencias, índice, faltas y avisos)
#                                              python actualiza.py --mallas  (además vuelve a medir Fuente/*.glb)
# Se lanza con Python 3.13. Las medidas y el grafo usan Python 3.11, que es el que tiene scipy.
import subprocess, sys, time
from pathlib import Path
A = Path(__file__).resolve().parent; P11 = Path.home() / 'AppData/Local/Programs/Python/Python311/python.exe'
pasos = [(P11, 'mide.py')] * ('--mallas' in sys.argv or not (A.parent / 'datos/muestras.npy').exists()) + [(P11, 'construye.py'), (sys.executable, 'comprueba.py'), (P11, 'dependencias.py'), (sys.executable, 'indice.py'), (sys.executable, 'falta.py'), (sys.executable, 'avisa.py')]
for p, g in pasos:
    t = time.time(); r = subprocess.run([str(p), '-X', 'utf8', str(A / g)], capture_output=True, text=True, encoding='utf8', creationflags=subprocess.CREATE_NO_WINDOW)
    print(f'[{g}] {time.time() - t:.0f} s\n{r.stdout.strip()}', flush=True)
    if r.returncode: print(r.stderr[-2000:]); sys.exit(f'Se paró en {g}')
