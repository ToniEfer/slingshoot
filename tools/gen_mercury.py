# Rekonstrukcja (oryginalna grafika) inspirowana pierwszym zdjęciem MESSENGER z orbity Merkurego (29.03.2011): kraterowany teren, jasny promienisty krater u góry, biegun i krawędź tarczy u dołu
import numpy as np, cv2
rng=np.random.default_rng(7);N=720
y,x=np.mgrid[0:N,0:N].astype(np.float32)
h=np.zeros((N,N),np.float32)
def crater(cx,cy,r,depth=1.0):
    d=np.hypot(x-cx,y-cy)/r;m=d<2.2
    rim=0.28*depth*np.exp(-((d-1)/0.3)**2);prof=np.where(d<1,(d**1.6-1)*depth*0.9+rim,rim)
    h[m]+=prof[m]*r*0.35
for r in np.concatenate([rng.uniform(3,9,900),rng.uniform(9,25,90),rng.uniform(25,70,10)]):
    crater(rng.uniform(-40,N+40),rng.uniform(-40,N+40),r,rng.uniform(.6,1.1))
crater(500,150,34,1.0)  # krater promienisty
h+=cv2.GaussianBlur(rng.normal(0,1,(N,N)).astype(np.float32),(0,0),6)*6+cv2.GaussianBlur(rng.normal(0,1,(N,N)).astype(np.float32),(0,0),1.2)*1.2
gy,gx=np.gradient(h);L=np.array([-0.85,-0.2,0.45]);L/=np.linalg.norm(L)
nz=1/np.sqrt(gx**2+gy**2+1);shade=np.clip((-gx*L[0]-gy*L[1]+L[2])*nz,0,1)
alb=0.55+0.12*cv2.GaussianBlur(rng.normal(0,1,(N,N)).astype(np.float32),(0,0),25)
# promienie
ang=np.arctan2(y-150,x-500);dist=np.hypot(x-500,y-150)
rays=np.zeros_like(h)
for a in rng.uniform(-np.pi,np.pi,46):
    w=rng.uniform(.01,.04);L0=rng.uniform(120,420)
    da=np.angle(np.exp(1j*(ang-a)));rays+=np.exp(-(da/w)**2)*np.exp(-dist/L0)*(dist>34)
rays=cv2.GaussianBlur(rays,(0,0),2.5);alb+=np.clip(rays,0,1.2)*0.55+np.exp(-(dist/60)**2)*0.35
img=np.clip(shade*alb*1.25,0,1)
# krawędź tarczy: duży okrąg (biegun pod dolną krawędzią), terminator po prawej
R=1150;cx,cy=260,-R+690
inside=np.hypot(x-cx,y-cy)<R
term=np.clip((640-x)/160+(y-0)/2000,0,1)
img=img*term
img=np.where(inside,img,0)
img=cv2.GaussianBlur(img,(0,0),0.6)
img=(img*235).astype(np.uint8)
noise=rng.normal(0,3,(N,N));img=np.clip(img+noise,0,255).astype(np.uint8)
cv2.imwrite('img/archive/mercury.jpg',img,[cv2.IMWRITE_JPEG_QUALITY,86])
