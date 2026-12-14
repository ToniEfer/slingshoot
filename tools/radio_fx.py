#!/usr/bin/env python3
"""SLINGSHOOT — efekt radia Apollo dla kwestii lektora.
Użycie (w folderze projektu):  python3 tools/radio_fx.py [root] [partia ...]   np.  python3 tools/radio_fx.py . comets
Wejście:  voice/raw/neutral.mp3, voice/raw/emotional.mp3, voice/raw/launch.mp3  (partie z Magnific, kwestie oddzielone ciszą)
Wyjście:  voice/clean/<id>.wav  (czysty głos, pocięty)  ·  voice/radio/<id>.mp3  (głos + radio: pasmo 300–3000 Hz,
          kompresja, przester, szum ~23 dB pod głosem, trzaski, Quindar dla CAPCOM, pogłos hali dla Launch Control)
Wymaga: ffmpeg, numpy.  Parametry brzmienia: sekcja FX niżej.
"""
import json, os, subprocess, sys, numpy as np
SR = 44100
BATCHES = {
 'neutral': ['boot_1','boot_2','brief_mars','brief_jupiter','brief_mercury','brief_saturn','ls_1','ls_2','ic_2','fo_1','fo_2',
             'ns_1','ns_2','nr_1','nr_2','hint_1','hint_2','cr_1','cr_2','cr_3','bs_1','bs_2','be_1','fb_jupiter','fb_venus','fb_mars',
             'br_1','br_2','ap_1','ap_2','rt_1','rt_2','nx_1','nx_2','up_1'],
 'emotional': ['ic_1','fr_1','fr_2','be_2','as_1','as_2','ok_1','ok_2','s3_1','s3_2','s2_1','s2_2','s1_1','s1_2',
               'fc_1','fc_2','fs_1','fs_2','fm_1','fm_2','fx_1','fx_2'],
 'launch': ['count','lo_1','lo_2'],
 'comets': ['brief_tempel1','brief_wild2','fb_earth'],
}
LAUNCH = {'count','lo_1','lo_2'}
# ręczne cięcie [s], gdy cisza między kwestiami jest zbyt krótka (Magnific nie trzyma [pause 3s])
MANUAL = {'launch': [(0.0,3.52),(4.12,5.06),(5.40,7.62)]}          # Launch Control: bez Quindara, pogłos hali
# --- FX
VOICE_RMS_DB = -22      # poziom głosu przed filtrem
NOISE_DB     = -47      # szum (RMS) — ok. 23 dB pod głosem, jak w próbce
CRACKLE      = 6        # trzaski na sekundę
QUINDAR_DB   = -20
PRE, POST    = 0.18, 0.22   # szum przed / po kwestii [s]

def load(path):
    raw = subprocess.run(['ffmpeg','-v','error','-i',path,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)
def save(x, path, mp3=False):
    args = ['ffmpeg','-v','error','-y','-f','f64le','-ar',str(SR),'-ac','1','-i','-']
    args += (['-c:a','libmp3lame','-b:a','128k'] if mp3 else ['-c:a','pcm_s16le']) + [path]
    subprocess.run(args, input=np.clip(x,-1,1).astype(np.float64).tobytes(), check=True)
def ffilter(x, af):
    p = subprocess.run(['ffmpeg','-v','error','-f','f64le','-ar',str(SR),'-ac','1','-i','-','-af',af,'-f','f64le','-'],
                       input=x.astype(np.float64).tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float64).copy()
def split(x, n, min_gap=0.55, below_db=38):
    """Tnie po ciszy dłuższej niż min_gap [s]; próg = szczyt − below_db."""
    fr = int(0.01*SR); e = np.array([np.sqrt(np.mean(x[i:i+fr]**2)+1e-12) for i in range(0,len(x)-fr,fr)])
    on = 20*np.log10(e) > 20*np.log10(np.percentile(e,99)) - below_db
    segs=[]; i=0; gap=int(min_gap/0.01)
    while i < len(on):
        if on[i]:
            j=i; last=i
            while j < len(on) and (j-last) <= gap:
                if on[j]: last=j
                j+=1
            if last-i >= 8: segs.append((max(0,i*fr-int(.03*SR)), min(len(x),(last+1)*fr+int(.06*SR))))
            i=j
        else: i+=1
    return segs
BAND = 'highpass=f=330,highpass=f=330,highpass=f=330,highpass=f=330,lowpass=f=2800,lowpass=f=2800,lowpass=f=2800,lowpass=f=2800,aresample=7200,aresample=44100'
VOICE_FX = 'highpass=f=300,lowpass=f=3400,acompressor=threshold=-26dB:ratio=6:attack=4:release=80:makeup=8,asoftclip=type=atan:threshold=0.5,'+BAND+',equalizer=f=500:t=q:w=1:g=-4,equalizer=f=1400:t=q:w=1.2:g=3,volume=-5dB'
def tone(f, dur):
    t=np.arange(int(dur*SR))/SR; a=np.minimum(1,np.minimum(t,dur-t)/0.008); return np.sin(2*np.pi*f*t)*a
def radio(v, launch, seed):
    rng=np.random.default_rng(seed)
    v = v/ (np.sqrt(np.mean(v**2))+1e-9) * 10**(VOICE_RMS_DB/20)
    v = ffilter(v, VOICE_FX)
    if launch: v = ffilter(v, 'aecho=0.85:0.55:70|130|210:0.28|0.18|0.1,volume=7dB')
    q = 10**(QUINDAR_DB/20)
    parts=[np.zeros(int(PRE*SR))]
    if not launch: parts += [tone(2525,.25)*q, np.zeros(int(.06*SR))]
    parts += [v, np.zeros(int(.05*SR))]
    if not launch: parts += [tone(2475,.25)*q]
    parts += [np.zeros(int(POST*SR))]
    y=np.concatenate(parts); L=len(y)
    nz = rng.standard_normal(L); nz = np.cumsum(nz)*0.02 + nz          # różowawy
    nz = ffilter(nz, BAND)
    nz *= (1+0.25*np.sin(2*np.pi*rng.uniform(.3,.9)*np.arange(L)/SR+rng.uniform(0,6)))   # falowanie szumu
    nz = nz/(np.sqrt(np.mean(nz**2))+1e-9)*10**((NOISE_DB+(3 if launch else 0))/20)
    cr = np.zeros(L)
    for _ in range(int(CRACKLE*L/SR)):
        k=rng.integers(0,L-200); cr[k:k+rng.integers(20,120)] += rng.standard_normal()*rng.uniform(.02,.08)
    cr = ffilter(cr, BAND)
    tail = np.zeros(L); s=int(.09*SR); tail[-s:] = rng.standard_normal(s)*np.linspace(.09,0,s)   # „ksssh” zwolnienia nadajnika
    tail = ffilter(tail, BAND)
    env = np.ones(L); f_in=int(.05*SR); f_out=int(.04*SR); env[:f_in]=np.linspace(0,1,f_in); env[-f_out:]=np.linspace(1,0,f_out)
    out = (y + nz + cr + tail)*env
    return out/ max(1, np.abs(out).max()/0.95)
def main(root='.', only=None):
    """only: lista partii, np. ['comets'] (domyślnie wszystkie)"""
    os.makedirs(f'{root}/voice/clean',exist_ok=True); os.makedirs(f'{root}/voice/radio',exist_ok=True); rep={}
    for b,ids in BATCHES.items():
        if only and b not in only: continue
        p=f'{root}/voice/raw/{b}.mp3'
        if not os.path.exists(p): print('brak',p); continue
        x=load(p); segs=None
        if b in MANUAL: segs=[(int(a*SR),int(z*SR)) for a,z in MANUAL[b]]
        for g in ((0.55,0.45,0.7,0.35,0.9) if segs is None else ()):
            s=split(x,len(ids),g)
            if len(s)==len(ids): segs=s;break
        if segs is None:                       # za dużo fragmentów → łącz te z najkrótszą przerwą
            s=split(x,len(ids),0.55)
            while len(s)>len(ids):
                k=min(range(len(s)-1),key=lambda q:s[q+1][0]-s[q][1]); s[k]=(s[k][0],s[k+1][1]); del s[k+1]
            if len(s)==len(ids): segs=s
        if segs is None: print(f'{b}: znaleziono {len(split(x,len(ids)))} fragmentów, oczekiwano {len(ids)} — sprawdź plik'); continue
        for k,(i,(a,z)) in enumerate(zip(ids,segs)):
            v=x[a:z]; save(v,f'{root}/voice/clean/{i}.wav')
            save(radio(v, i in LAUNCH, hash(i)%10**6), f'{root}/voice/radio/{i}.mp3', mp3=True)
            rep[i]=round((z-a)/SR,2)
        print(b,'OK',len(ids))
    old=json.load(open(f'{root}/voice/lines.json')) if os.path.exists(f'{root}/voice/lines.json') else {}
    old.update(rep);json.dump(old,open(f'{root}/voice/lines.json','w'),indent=1)
if __name__=='__main__': main(sys.argv[1] if len(sys.argv)>1 else '.', sys.argv[2:] or None)
