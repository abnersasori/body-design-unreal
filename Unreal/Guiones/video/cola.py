import subprocess, sys, os, time; from concurrent.futures import ThreadPoolExecutor
from voces import V; D = os.path.dirname(os.path.abspath(__file__)); T0 = time.time()
def uno(k):
    while not (os.path.exists(f'{D}/tomas/{k}.csv') and (k != 'm6' or os.path.exists(f'{D}/tomas/m6s.csv'))): time.sleep(2)
    r = subprocess.run([sys.executable, 'monta.py', k], cwd=D, capture_output=True, text=True, creationflags=subprocess.CREATE_NO_WINDOW); print(r.stdout.strip(), r.stderr[-600:], round(time.time() - T0), 's', flush=True)
K = sys.argv[1:] or [k for k, _ in V]
with ThreadPoolExecutor(3) as x: list(x.map(uno, K))
