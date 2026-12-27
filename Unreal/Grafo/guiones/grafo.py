# Lo común: leer y guardar los JSONL y buscar ciclos. Solo Python, sin paquetes.
import json
from pathlib import Path
G = Path(__file__).resolve().parent.parent
D = G / 'datos'


def lee(n):
    with open(D / f'{n}.jsonl', encoding='utf8') as h: return [json.loads(l) for l in h if l.strip()]


def guarda(n, x):
    with open(D / f'{n}.jsonl', 'w', encoding='utf8', newline='\n') as h:
        for l in x: h.write(json.dumps(l, ensure_ascii=False) + '\n')


def ciclo(pares):
    """Devuelve un ciclo como lista de nodos (el primero se repite al final), o None si no hay."""
    s = {}
    for a, b in pares: s.setdefault(a, []).append(b); s.setdefault(b, [])
    est = dict.fromkeys(s, 0)
    for r in s:
        if est[r]: continue
        pila = [(r, iter(s[r]))]; est[r] = 1; cam = [r]
        while pila:
            for y in pila[-1][1]:
                if est[y] == 1: return cam[cam.index(y):] + [y]
                if est[y] == 0: est[y] = 1; cam.append(y); pila.append((y, iter(s[y]))); break
            else: est[pila.pop()[0]] = 2; cam.pop()
    return None
