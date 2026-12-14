# python3 tools/extract_layout4.py → img/ z SLING_layout_4.ai (412×891; Layer 6 = tło, screen = ekran, button = elementy aktywne)
import pymupdf as fitz, json
from PIL import Image
Z=3;SRC='SLING_layout_4.ai';Y1,Y2=345,347
DYN=[(40,688,120,712),(40,732,120,756),(40,776,120,800),(316,776,344,800),(150,784,262,810)]  # ENGINE, MANEUVER, RESET, X2, data → HTML
CUT={'knob':(150,664,262,774),'start_on':(286,664,374,752),'thumb4':(142,820,174,876)}
def render(d,on,alpha=False):
    for u in d.layer_ui_configs(): d.set_layer_ui_config(u['number'],action=0 if u['text'] in on else 2)
    px=d[0].get_pixmap(matrix=fitz.Matrix(Z,Z),alpha=alpha);return Image.frombytes('RGBA' if alpha else 'RGB',(px.width,px.height),px.samples)
d=fitz.open(SRC);p=d[0]
for r in DYN:p.add_redact_annot(fitz.Rect(r),fill=False)
p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,graphics=0,text=0)
bg=render(d,['Layer 6','screen']).convert('RGBA');lay=render(d,['button'],True)
geo={}
for n,r in CUT.items():
    box=tuple(round(v*Z) for v in r);c=lay.crop(box);bb=c.getbbox();c.crop(bb).save('img/'+n+'.png');geo[n]=[round(box[0]/Z+bb[0]/Z,2),round(box[1]/Z+bb[1]/Z,2),round((bb[2]-bb[0])/Z,2),round((bb[3]-bb[1])/Z,2)]
    lay.paste((0,0,0,0),box)
# podświetlony ENGINE/MANEUVER: biały przycisk ENGINE przebarwiony wierszami wg kolorów RESET (środkowa kolumna, ta sama odległość od góry lica)
import numpy as np
E=np.asarray(lay.crop(tuple(round(v*Z) for v in (34,675.8,126.2,724)))).astype(float)
Rr=np.asarray(lay.crop(tuple(round(v*Z) for v in (60,763.8,100,812)))).astype(float)
cx=E.shape[1]//2;rx=Rr.shape[1]//2;out=E.copy()
for y in range(E.shape[0]):
    ry=min(Rr.shape[0]-1,y);e=E[y,cx,:3];r=Rr[ry,rx,:3]
    if E[y,cx,3]>200 and Rr[ry,rx,3]>200:k=np.clip(r/np.maximum(e,1),0,3)
    else:k=np.array([1.0,0.62,0.2])
    out[y,:,:3]=np.clip(E[y,:,:3]*k,0,255)
Image.fromarray(out.astype(np.uint8),'RGBA').save('img/btn_on.png');geo['btn_on']=[34,675.8,92.2,48.2]
# nieaktywne: szary ENGINE/MANEUVER, szary RESET
off=E.copy();off[...,:3]*=0.80;Image.fromarray(np.clip(off,0,255).astype(np.uint8),'RGBA').save('img/btn_off.png')
R=Rr.copy();lum=(R[...,0]*.3+R[...,1]*.59+R[...,2]*.11)*0.78;R[...,0]=R[...,1]=R[...,2]=lum;Image.fromarray(np.clip(R,0,255).astype(np.uint8),'RGBA').save('img/reset_off.png')
b=Image.alpha_composite(bg,lay).convert('RGB');b.save('img/base.jpg',quality=86)
b.crop((0,0,b.width,Y1*Z)).save('img/base_top.jpg',quality=86);b.crop((0,Y1*Z,b.width,Y2*Z)).save('img/base_mid.jpg',quality=90);b.crop((0,Y2*Z,b.width,b.height)).save('img/base_bot.jpg',quality=86)
geo['screen']={'cx':206,'cy':345,'a':372.5,'b':267,'top':78,'bottom':612};geo['gauge']={'x0':41,'x1':371,'yEnd':97.1,'yTop':90}
# szare strzałki joysticka (wycinki tła, pomarańcz → szarość)
for i,r in enumerate([(198,650,214,666),(139,709,155,725),(257,709,273,725),(198,768,214,784)]):
    c=np.asarray(b.crop(tuple(round(v*Z) for v in r))).astype(float);mx=c.max(2);mn=c.min(2);sat=(mx-mn)/255
    lum=c[...,0]*.3+c[...,1]*.59+c[...,2]*.11;g=lum-sat*45
    Image.fromarray(np.clip(np.stack([g,g,g],2),0,255).astype(np.uint8)).save('img/arr_off%d.png'%i)
json.dump(geo,open('img/geometry.json','w'),indent=1);print(geo)
