# python3 tools/extract_layout2.py → img/ z SLING_layout_2.ai (artboard 1500×891, gra = środkowe 412 pt od x=544)
import pymupdf as fitz, json
from PIL import Image
Z=3;SRC='SLING_layout_2.ai';X0=544;Y1,Y2=348,350
DYN=[(28,700,150,756),(38,810,104,828),(318,810,364,828),(126,810,158,828),(180,810,232,828),(250,810,290,828)]  # teksty dynamiczne/etykiety → HTML
def render(d,on,alpha=False,z=Z,clip=None):
    for u in d.layer_ui_configs(): d.set_layer_ui_config(u['number'],action=0 if u['text'] in on else 2)
    px=d[0].get_pixmap(matrix=fitz.Matrix(z,z),alpha=alpha,clip=clip);return Image.frombytes('RGBA' if alpha else 'RGB',(px.width,px.height),px.samples)
d=fitz.open(SRC);p=d[0]
for r in DYN:p.add_redact_annot(fitz.Rect(r[0]+X0,r[1],r[2]+X0,r[3]),fill=False)
p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,graphics=0,text=0)
render(d,['background'],z=1).save('img/base_wide.jpg',quality=80)
b=render(d,['background'],clip=fitz.Rect(X0,0,X0+412,891));b.save('img/base.jpg',quality=86)
b.crop((0,0,b.width,Y1*Z)).save('img/base_top.jpg',quality=86);b.crop((0,Y1*Z,b.width,Y2*Z)).save('img/base_mid.jpg',quality=90);b.crop((0,Y2*Z,b.width,b.height)).save('img/base_bot.jpg',quality=86)
geo={}
ch=render(d,['change'],True,clip=fitz.Rect(X0,0,X0+412,891))
for n,r in [('start_on',(286,692,370,775)),('knob',(160,692,252,784)),('btn_or',(110,807,174,831)),('btn_wh',(174,807,238,831)),('thumb2',(124,834,150,871))]:
    c=ch.crop(tuple(v*Z for v in r));bb=c.getbbox();c=c.crop(bb);c.save('img/'+n+'.png');geo[n]=[round(r[0]+bb[0]/Z,2),round(r[1]+bb[1]/Z,2),round(c.width/Z,2),round(c.height/Z,2)]
geo['oval']={'cx':206.0,'cy':348.95,'a':419.75,'b':276.6}  # czarny owal ekranu (warstwa background)
json.dump(geo,open('img/geometry.json','w'),indent=1);print(geo)
