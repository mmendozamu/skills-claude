"""Música y efectos sintetizados (sin muestras ni derechos de terceros).
p=Pista(30); p.musica(0,28); p.fx('plop',4.2,.6); p.guardar('sonido.wav')"""
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,lfilter,fftconvolve
SR=44100;_r=np.random.RandomState(1);T=lambda d:np.arange(int(d*SR))/SR;_hz=lambda m:440*2**((m-69)/12)
def _banda(x,a,b): q=butter(2,[a/(SR/2),b/(SR/2)],'band');return lfilter(*q,x)
def cuerda(m,d=1.4):
    N=int(SR/_hz(m));L=int(d*SR);e=np.zeros(L);e[:N]=lfilter([.5,.5],1,_r.uniform(-1,1,N));a=np.zeros(N+2);a[0]=1;a[N]=a[N+1]=-.4975
    x=lfilter([1],a,e)*np.exp(-T(d)*1.5);return x/abs(x).max()
def campana(m,d=1.6): t=T(d);f=_hz(m);return (np.sin(2*np.pi*f*t)*np.exp(-3*t)+.35*np.sin(2*np.pi*3.93*f*t)*np.exp(-9*t)+.15*np.sin(4*np.pi*f*t)*np.exp(-5*t))*np.minimum(1,t*400)
def bajo(m,d=.5): t=T(d);return np.sin(2*np.pi*_hz(m)*t)*np.exp(-4*t)*np.minimum(1,t*200)
def _bar(f0,f1,d,k): t=T(d);return np.sin(2*np.pi*np.cumsum(f0+(f1-f0)*t/d)/SR)*np.exp(-t*k)*np.minimum(1,np.minimum(t*500,(d-t)*50))
def plop(): t=T(.22);return np.sin(2*np.pi*np.cumsum(260+900*(t/.22)**1.6)/SR)*np.exp(-t*13)*np.minimum(1,t*500)
def paso(): t=T(.09);return np.sin(2*np.pi*np.cumsum(330-1500*t)/SR)*np.exp(-t*45)
def lapiz(d=1.): t=T(d);return _banda(_r.randn(len(t)),1800,6500)*(.35+.65*abs(np.sin(2*np.pi*5.5*t+np.sin(t*7))))*np.minimum(1,np.minimum(t*12,(d-t)*12))
def grunido(d=.8): t=T(d);x=((t*70+.06*np.sin(t*30))%1-.5)*(.6+.4*np.sign(np.sin(2*np.pi*24*t)));return lfilter(*butter(2,520/(SR/2)),x)*np.sin(np.pi*t/d)
def viento(d=.55): t=T(d);return _banda(_r.randn(len(t)),400,1800)*np.sin(np.pi*t/d)**2
def cae(): return _bar(700,250,.75,2)
def sube(): return _bar(300,900,.9,1)
FX=dict(plop=plop,paso=paso,lapiz=lapiz,grunido=grunido,viento=viento,cae=cae,sube=sube)
G=dict(plop=.45,paso=.3,lapiz=.09,grunido=.4,viento=.16,cae=.12,sube=.1)   # volúmenes probados
AC={'C':(48,[60,64,67,72]),'Am':(45,[57,64,69,72]),'F':(41,[57,60,65,69]),'G':(43,[59,62,67,71]),'Em':(40,[59,64,67,71]),'Dm':(38,[57,62,65,69])}
_=0
MEL={'alegre':[79,_,76,_,72,_,76,79,81,_,79,_,76,_,_,_,77,_,76,77,81,_,79,77,74,_,76,_,74,_,_,_],
'curiosa':[72,_,74,76,_,_,79,_,76,_,_,_,72,_,_,_,69,_,72,77,_,_,76,_,74,_,71,_,67,_,_,_],
'aventura':[84,_,83,79,_,_,76,79,81,_,81,84,_,_,81,_,84,_,81,77,_,_,79,81,83,_,86,_,83,79,_,_]}
class Pista:
    def __init__(s,dur): s.dur=dur;s.n=int((dur+1)*SR);s.m=np.zeros(s.n);s.e=np.zeros(s.n)
    def _a(s,b,x,t,g):
        i=int(t*SR);k=min(len(x),s.n-i)
        if i>=0 and k>0:b[i:i+k]+=x[:k]*g
    def musica(s,t0,t1,animo='alegre',acordes=('C','Am','F','G'),nivel=1,ritmo=True,pulso=.56):
        mel=MEL[animo];c_={};k=0;t=t0
        while t<t1-.05:
            b,ac=AC[acordes[(k//8)%len(acordes)]];e=k%8
            if e in(0,4):s._a(s.m,bajo(b if e==0 else b+7),t,.30*nivel)
            for j,i in enumerate({0:[0,2],2:[1,3],3:[2],5:[3],6:[1,2],7:[0]}.get(e,[])):
                q=ac[i];c_.setdefault(q,cuerda(q));s._a(s.m,c_[q],t+j*.012,.16*nivel)
            if ritmo and k%2:u=T(.06);s._a(s.m,_banda(_r.randn(len(u)),6000,16000)*np.exp(-u*60),t,.14*nivel)
            if mel[k%len(mel)]:s._a(s.m,campana(mel[k%len(mel)]),t,.17*nivel)
            k+=1;t+=pulso/2
    def notas(s,l,g=.16): [s._a(s.m,campana(m,2.4),t,g) for t,m in l]          # [(segundo,nota MIDI)]: momentos tristes o vacíos
    def acorde(s,t,g=.2): s.notas([(t+i*.06,m) for i,m in enumerate((72,76,79,84,88))],g)   # clímax y final
    def fx(s,n,t,g=1,d=None): s._a(s.e,FX[n](d) if d else FX[n](),t,G[n]*g)
    def voz(s,ruta,t,g=1.,baja=.35):
        """Voz grabada (WAV): baja la música mientras habla."""
        sr,x=wavfile.read(ruta);x=x.astype(float);x=x.mean(1) if x.ndim>1 else x
        x=np.interp(np.arange(0,len(x)/sr,1/SR),np.arange(len(x))/sr,x);x/=max(1e-9,np.percentile(abs(x),99.5));x=np.clip(x,-1,1)
        i=int(t*SR);k=min(len(x),s.n-i);r=int(.15*SR);d=np.ones(s.n);d[max(0,i-r):i+k+r]=baja;d=fftconvolve(d,np.ones(r)/r,'same');s.m*=np.clip(d,0,1);s._a(s.e,x,t,.55*g)
    def guardar(s,ruta):
        ir=_r.randn(int(.9*SR))*np.exp(-T(.9)*6);ir/=np.sqrt((ir**2).sum());x=(s.m+.16*fftconvolve(s.m,ir)[:s.n])*.8+s.e;x=x[:int(s.dur*SR)]
        k=min(len(x),int(1.2*SR));x[-k:]*=np.linspace(1,0,k);x=np.tanh(x*1.04/max(1e-9,np.percentile(abs(x),99.9)))*.85;wavfile.write(ruta,SR,(np.column_stack([x,x])*32767).astype(np.int16))
