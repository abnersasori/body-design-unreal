# sano2/infarto2 .rej -> Content/Datos/flujo.bin: velocidad (cm/s) en rejilla fija de 3 mm, 24 momentos del latido, sano e infartado
import struct, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
CAV_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else (ROOT / 'Unreal_complemento' / '2_flujo_sangre' / 'cavidad')
OUT_BIN = ROOT / 'Unreal' / 'Content' / 'Datos' / 'flujo.bin'

o = b''
for n in ('sano2', 'infarto2'):
    b = (CAV_DIR / f'{n}.bin.rej').read_bytes()
    fa, a, c, d = struct.unpack('<4i', b[:16])
    lo = struct.unpack('<3d', b[16:40])
    v = np.frombuffer(b, '<f4', fa * a * c * d * 3, 40).reshape(-1, 3).copy()
    f = v[:, 0] > 9000
    s = np.linalg.norm(v[~f], axis=1)
    print(n, fa, (a, c, d), 'dentro', round((~f).mean(), 3), 'media', s.mean().round(1), 'p99', np.percentile(s, 99).round())
    v[~f] *= np.minimum(1, 250 / np.maximum(s, 1e-6))[:, None]
    q = np.round(v * 100).astype('i4')
    q[f] = 32767
    o += struct.pack('<4i3f', fa, a, c, d, *lo) + q.astype('<i2').tobytes()

OUT_BIN.parent.mkdir(parents=True, exist_ok=True)
OUT_BIN.write_bytes(o)
print('Escrito:', OUT_BIN, len(o), 'bytes')
