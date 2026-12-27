# Junta las fotos de las valvulas en tres hojas: mitral, tricuspide y corte.
from PIL import Image,ImageDraw,ImageFont
F='../fotos/valv_';ft=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',34)
def hoja(sal,ks):
    im=Image.new('RGB',(1000*len(ks),1000))
    for i,(k,t) in enumerate(ks): im.paste(Image.open(F+k+'.png').convert('RGB'),(1000*i,0));ImageDraw.Draw(im).text((1000*i+30,24),t,font=ft,fill=(235,235,235))
    im.save('../fotos/'+sal)
hoja('valvulas_mitral.png',[('mit_antes','Mitral: como venía'),('mit_nueva','Mitral: nueva')])
hoja('valvulas_tricuspide.png',[('tri_antes','Tricúspide: como venía'),('tri_nueva','Tricúspide: nueva')])
hoja('valvulas_corte.png',[('mit_dentro','Ventrículo izquierdo, abierto'),('tri_dentro','Ventrículo derecho, abierto')])
