# Modelo de significado offline: paraphrase-multilingual-MiniLM-L12-v2 (ONNX). No se conecta a internet.
from pathlib import Path
import numpy as np, onnxruntime as ort
from tokenizers import Tokenizer


def ruta():
    local_dir = Path(__file__).resolve().parents[1] / 'modelo_significado'
    if (local_dir / 'tokenizer.json').exists() and (ml := list((local_dir / 'onnx').glob('*.onnx'))):
        return local_dir / 'tokenizer.json', ml[0]
    h = Path.home() / '.cache/huggingface/hub/models--sentence-transformers--paraphrase-multilingual-MiniLM-L12-v2/snapshots'
    if h.exists():
        for s in h.glob('*'):
            if (s / 'tokenizer.json').exists() and (m := list((s / 'onnx').glob('*.onnx'))):
                return s / 'tokenizer.json', m[0]
    raise SystemExit(
        f'No se encontro el modelo ONNX en {local_dir} ni en {h}. Ejecuta Preparar.cmd en la raiz del repositorio.'
    )


class Modelo:
    def __init__(s, hilos=4):
        t, m = ruta(); s.t = Tokenizer.from_file(str(t)); s.t.enable_truncation(128); s.t.enable_padding(pad_id=1, pad_token='<pad>')
        o = ort.SessionOptions(); o.intra_op_num_threads = hilos; o.log_severity_level = 3
        s.s = ort.InferenceSession(str(m), o, providers=['CPUExecutionProvider']); s.e = {i.name for i in s.s.get_inputs()}

    def __call__(s, textos, lote=64):
        r = np.zeros((len(textos), 384), 'f4'); orden = sorted(range(len(textos)), key=lambda i: len(textos[i]))
        for k in range(0, len(textos), lote):
            ix = orden[k:k + lote]; e = s.t.encode_batch([textos[i] for i in ix]); a = np.array([x.attention_mask for x in e], 'i8')
            d = {'input_ids': np.array([x.ids for x in e], 'i8'), 'attention_mask': a, 'token_type_ids': np.zeros_like(a)}
            h = s.s.run(None, {n: v for n, v in d.items() if n in s.e})[0]; v = (h * a[..., None]).sum(1) / a.sum(1, keepdims=True); r[ix] = v / np.linalg.norm(v, axis=1, keepdims=True)
        return r
