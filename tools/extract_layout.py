# python3 tools/extract_layout.py  (uruchamiać w folderze projektu) → img/ z SLING_layout.ai
# pip install pymupdf pillow. Wskazówka gauge usuwana ze strumienia po znaczniku NEEDLE; po zmianie wskazówki w AI zaktualizuj NEEDLE.
import pymupdf as fitz, math, json
from PIL import Image, ImageChops
Z=3;SRC='SLING_layout.ai';NEEDLE='q 1 0 0 1 262.5505 774.5122 cm'
MARKS=[(164.45,708.45,173.29,717.29),(260.19,708.45,269.04,717.29),(341.35,791.24,349.85,793.02)]
TEXT=[(232,108,300,124),(305,829,383,863)]
def open_clean(clipout=None):
    d=fitz.open(SRC)
    for x in range(1,d.xref_length()):
        try:
            if not d.xref_is_stream(x):continue
            s=d.xref_stream(x).decode('latin1')
        except Exception:continue
        i=s.find(NEEDLE)
        if i<0:continue
        w=s.rfind('W n',0,i);st=s.rfind('\nq\n',0,w)
        if clipout is not None: clipout.append(s[st:w])
        j=s.find('Q',s.find('\nf\n',i));seg=s[w:i].replace('/Fm20 Do','')
        s=s[:w]+seg+s[j+1:];d.update_stream(x,s.encode('latin1'))
    p=d[0]
    for r in MARKS:p.add_redact_annot(fitz.Rect(r),fill=False)
    p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,graphics=2,text=0)
    for r in TEXT:p.add_redact_annot(fitz.Rect(r),fill=False)
    p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,graphics=0,text=0)
    return d
def render(d,on,alpha=False):
    for u in d.layer_ui_configs(): d.set_layer_ui_config(u['number'],action=0 if u['text'] in on else 2)
    px=d[0].get_pixmap(matrix=fitz.Matrix(Z,Z),alpha=alpha);return Image.frombytes('RGBA' if alpha else 'RGB',(px.width,px.height),px.samples)
def pdfpath(seg):
    out=[];st=[]
    for t in seg.split():
        if t in('m','l','c'):
            n=[float(v) for v in st];out.append({'m':'M','l':'L','c':'C'}[t]+' '.join('%.2f %.2f'%(n[k],891-n[k+1]) for k in range(0,len(n),2)));st=[]
        elif t in('q','Q','h','W','n'):st=[]
        else:st.append(t)
    return ' '.join(out)+' Z'
clip=[];D=open_clean(clip);geo={}
render(D,['background','background_element','ustawienia','opis','korekta','reset dopalacza','start','speed','gas']).save('img/base.jpg',quality=86)
for L,f in [('kalendarz','cal.png'),('data','thumb.png')]:
    im=render(D,[L],True);b=im.getbbox();im.crop(b).save('img/'+f);geo[f]=[round(v/Z,2) for v in b]
geo['gclip']=pdfpath(clip[0])
R=fitz.open(SRC)
bl=render(R,['screen_blink'],True);b=bl.getbbox();bl.crop(b).save('img/blink.png');geo['blink']=[round(v/Z,2) for v in b]
sc=render(R,['screen'],True);a=sc.split()[-1];b=a.getbbox();m=a.crop(b).point(lambda v:255 if v>8 else 0);Image.merge('RGBA',[m,m,m,m]).save('img/screenmask.png');geo['screen']=[round(v/Z,2) for v in b]
led=render(R,['LED_ON'],True);gb=(305,675,395,765);led.crop(tuple(v*Z for v in gb)).save('img/start_on.png');geo['start_on']=gb
dio=render(R,['diody'],True)
for n,cx in [('led_g',132.54),('led_o',146.0),('led_r',159.46)]:
    cy=36;r=8;cr=dio.crop((int((cx-r)*Z),int((cy-r)*Z),int((cx+r)*Z),int((cy+r)*Z)));m=Image.new('L',cr.size);px=m.load();h=cr.size[0]/2
    for y in range(cr.size[1]):
        for x in range(cr.size[0]):px[x,y]=int(255*max(0,min(1,(7.2-math.hypot(x+.5-h,y+.5-h)/Z)/2.2)))
    cr.putalpha(ImageChops.multiply(cr.split()[-1],m));cr.save('img/'+n+'.png')
json.dump(geo,open('img/geometry.json','w'),indent=1);print(json.dumps({k:v for k,v in geo.items() if k!='gclip'}))
# --- slices for full-screen stretching (pas 389–391 pt rozciągany w pionie)
Y1,Y2=389,391
b=Image.open('img/base.jpg');b.crop((0,0,b.width,Y1*Z)).save('img/base_top.jpg',quality=86);b.crop((0,Y1*Z,b.width,Y2*Z)).save('img/base_mid.jpg',quality=90);b.crop((0,Y2*Z,b.width,b.height)).save('img/base_bot.jpg',quality=86)
mk=Image.open('img/screenmask.png');s0=geo['screen'][1];a1=round((Y1-s0)*Z);a2=round((Y2-s0)*Z)
mk.crop((0,0,mk.width,a1)).save('img/mask_top.png');mk.crop((0,a1,mk.width,a2)).save('img/mask_mid.png');mk.crop((0,a2,mk.width,mk.height)).save('img/mask_bot.png')
print('slices ok')
