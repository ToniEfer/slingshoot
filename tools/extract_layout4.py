# python3 tools/extract_layout4.py → img/ z SLING_layout_4.ai (412×891; Layer 6 = tło, screen = ekran, button = elementy aktywne)
import pymupdf as fitz, json
from PIL import Image
Z=3;SRC='SLING_layout_4.ai';Y1,Y2=345,347
DYN=[(40,688,120,712),(40,732,120,756),(40,776,120,800),(316,776,344,800),(150,784,262,810)]  # ENGINE, MANEUVER, RESET, X2, data → HTML
CUT={'knob':(150,664,262,774),'start_on':(286,664,374,752),'thumb4':(142,820,174,876),'b_q':(300,10,345,67),'b_m':(345,10,390,67),'b_x':(300,758,360,823),'b_min':(30,821,90,877),'b_pls':(322,821,382,877)}
CLR=[(30,670,130,720.5),(30,720.5,130,767),(48,764,112,823)]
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
for r in CLR:lay.paste((0,0,0,0),tuple(round(v*Z) for v in r))
import numpy as np
b=Image.alpha_composite(bg,lay).convert('RGB');b.save('img/base.jpg',quality=86)
b.crop((0,0,b.width,Y1*Z)).save('img/base_top.jpg',quality=86);b.crop((0,Y1*Z,b.width,Y2*Z)).save('img/base_mid.jpg',quality=90);b.crop((0,Y2*Z,b.width,b.height)).save('img/base_bot.jpg',quality=86)
geo['screen']={'cx':206,'cy':345,'a':372.5,'b':267,'top':78,'bottom':612};geo['gauge']={'x0':41,'x1':371,'yEnd':97.1,'yTop':90}
# szare strzałki joysticka (wycinki tła, pomarańcz → szarość)
for i,r in enumerate([(198,650,214,666),(139,709,155,725),(257,709,273,725),(198,768,214,784)]):
    c=np.asarray(b.crop(tuple(round(v*Z) for v in r))).astype(float);mx=c.max(2);mn=c.min(2);sat=(mx-mn)/255
    lum=c[...,0]*.3+c[...,1]*.59+c[...,2]*.11;g=lum-sat*45
    Image.fromarray(np.clip(np.stack([g,g,g],2),0,255).astype(np.uint8)).save('img/arr_off%d.png'%i)
# stany przycisków z artboardu BUTTONS (strona 2): kolumny A (nieaktywne), B (ENGINE aktywny), C (MANEUVER aktywny)
d2=fitz.open(SRC);q=d2[1]
for o in (27.47,126,224.54):
    for r in [(40,686,120,712),(40,730,120,756)]:q.add_redact_annot(fitz.Rect(r[0]+o,r[1],r[2]+o,r[3]),fill=False)
q.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,graphics=0,text=0)
for u in d2.layer_ui_configs(): d2.set_layer_ui_config(u['number'],action=0 if u['text']=='button' else 2)
def st(name,o,r):
    px=q.get_pixmap(matrix=fitz.Matrix(Z,Z),clip=fitz.Rect(r[0]+o,r[1],r[2]+o,r[3]),alpha=True);Image.frombytes('RGBA',(px.width,px.height),px.samples).save('img/'+name+'.png')
A,B,C=27.47,126,224.54;RE=(30,670,130,720.5);RM=(30,720.5,130,767);RR=(48,764,112,823)
st('eng_up',A,RE);st('eng_dn',B,RE);st('man_up',A,RM);st('man_dn',C,RM);st('rst_dn',A,RR);st('rst_up',C,RR)
geo['states']={'eng':RE,'man':RM,'rst':RR}
json.dump(geo,open('img/geometry.json','w'),indent=1);print(geo)
