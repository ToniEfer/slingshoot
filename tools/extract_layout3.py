# python3 tools/extract_layout3.py → img/ z SLING_layout_3.ai (412×891; warstwy: Layer 16 = tło, screen = owal, Layout = elementy aktywne)
import pymupdf as fitz, json
from PIL import Image, ImageDraw
Z=3;SRC='SLING_layout_3.ai';Y1,Y2=348,350
DYN=[(20,697,142,762),(30,804,118,825),(130,805,170,823),(178,805,242,823),(250,805,314,823),(328,805,380,823)]
CUT={'knob':(150,676,262,788),'start_on':(286,684,374,772),'thumb3':(101,827.6,129,862)}
def render(d,on,alpha=False):
    for u in d.layer_ui_configs(): d.set_layer_ui_config(u['number'],action=0 if u['text'] in on else 2)
    px=d[0].get_pixmap(matrix=fitz.Matrix(Z,Z),alpha=alpha);return Image.frombytes('RGBA' if alpha else 'RGB',(px.width,px.height),px.samples)
d=fitz.open(SRC);p=d[0]
for r in DYN:p.add_redact_annot(fitz.Rect(r),fill=False)
p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,graphics=0,text=0)
bg=render(d,['Layer 16','screen']).convert('RGBA');lay=render(d,['Layout'],True)
geo={}
for n,r in CUT.items():
    box=tuple(round(v*Z) for v in r);c=lay.crop(box);bb=c.getbbox();c.crop(bb).save('img/'+n+'.png');geo[n]=[round(r[0]+bb[0]/Z,2),round(r[1]+bb[1]/Z,2),round((bb[2]-bb[0])/Z,2),round((bb[3]-bb[1])/Z,2)]
    lay.paste((0,0,0,0),box)
# podświetlone MANEUVER/ENGINE: jasny przycisk przebarwiony na pomarańcz RESET
for n,r in [('man',(175,802,246,828)),('eng',(247,802,318,828))]:
    c=lay.crop(tuple(v*Z for v in r));R,G,B,A=c.split()
    k=lambda ch,t:ch.point(lambda v:min(255,int(v*t/242)))
    Image.merge('RGBA',[k(R,255),k(G,148),k(B,31),A]).save('img/btn_%s_on.png'%n);geo['btn_'+n]=list(r)
b=Image.alpha_composite(bg,lay).convert('RGB');b.save('img/base.jpg',quality=86)
b.crop((0,0,b.width,Y1*Z)).save('img/base_top.jpg',quality=86);b.crop((0,Y1*Z,b.width,Y2*Z)).save('img/base_mid.jpg',quality=90);b.crop((0,Y2*Z,b.width,b.height)).save('img/base_bot.jpg',quality=86)
geo['oval']={'cx':206.0,'cy':348.95,'a':419.75,'b':276.6};geo['gauge']={'cx':206,'cy':655.8,'r':568.7,'half':177.5}
json.dump(geo,open('img/geometry.json','w'),indent=1);print(geo)
