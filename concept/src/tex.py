from PIL import Image,ImageFilter
import numpy as np
c=np.asarray(Image.open('tex_color.png').convert('RGB')).astype(float)/255
a=np.asarray(Image.open('tex_ao.png').convert('L').filter(ImageFilter.GaussianBlur(2))).astype(float)/255
c=c*(.42+.58*a)[...,None]
Image.fromarray((np.clip(c*1.06,0,1)*255).astype('uint8')).save('turtle_color.jpg',quality=84)
Image.open('tex_normal.png').convert('RGB').resize((1024,1024),Image.LANCZOS).save('turtle_normal.jpg',quality=86)
# 모래: 이어 붙여도 티 안 나는 물결 높이 -> 색/노멀
n=512;rng=np.random.default_rng(4);yy,xx=np.mgrid[0:n,0:n]/n
def fbm(beta,seed):
    r=np.random.default_rng(seed);f=np.fft.fft2(r.normal(size=(n,n)));k=np.hypot(np.fft.fftfreq(n)[:,None],np.fft.fftfreq(n))*n;k[0,0]=1
    z=np.real(np.fft.ifft2(f/k**beta));z-=z.min();return z/z.max()
w=fbm(1.6,1);rip=(np.sin(2*np.pi*(7*yy+1*xx)+(w-.5)*9)*.5+.5)**1.4;g=fbm(.25,2);h=rip*.6+fbm(1.8,3)*.5+(g-.5)*.35
dx=(np.roll(h,-1,1)-np.roll(h,1,1))*n/60;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*n/60
N=np.dstack([-dx,dy,np.ones_like(h)]);N/=np.linalg.norm(N,axis=2,keepdims=True)
Image.fromarray(((N*.5+.5)*255).astype('uint8')).save('sand_normal.jpg',quality=85)
v=.80+.16*rip+.14*(g-.5)*2+.08*(fbm(1.8,3)-.5);col=np.dstack([v,v*.985,v*.955]);sp=rng.random((n,n));col[sp>.996]*=.72;col[sp<.003]*=1.15
Image.fromarray((np.clip(col,0,1)*255).astype('uint8')).save('sand_color.jpg',quality=82)
