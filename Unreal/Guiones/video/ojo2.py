import monta as m
from PIL import Image
o=Image.new('RGB',(1680,840)); R=m.filas('t2','v0'); a=min(R,key=lambda r:r['dvh']); b=max(R,key=lambda r:r['dvh'] if r['plv']>70 else -999)
for i,x in enumerate((m.eco(a),m.eco(b),m.reso(0),m.reso(1))): o.paste(x,(420*i,0))
o.crop((0,0,1680,420)).save('ojo.png'); print(a['dvh'],a['dvi'],b['dvh'],b['dvi'],b['plv'])
