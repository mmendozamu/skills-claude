#!/usr/bin/env python3
"""Plantilla: copiar junto al proyecto, cambiar textos y escenas.
plantilla_corto.py muestras | plantilla_corto.py final      (usa salida/trazos.json)"""
import sys,os,math
sys.path.insert(0,os.environ.get('TRAZO_VIVO','scripts'))
import motor as M
from motor import *
from sonido import Pista
M.iniciar('salida/trazos.json',1920,1080)            # vertical para historias: 1080,1920
W,H=M.W,M.H
PJ=[k for k in M.TRAZOS if k!='todo'];HEROE=PJ[0]     # cambiar por el protagonista
def alto(k,px): return round(px/M.TRAZOS[k]['h'],2)   # escala para que mida px de alto
def titulo(c,t,b):
    fondo(c,'#FFCF3F');suelo(c,H*.74,'#FF9C7F',1);z=pop(lin(t,0,.5));burbuja(c,W/2,H*.6,H*.34*z,H*.31*z,PAPEL)
    s=sp(HEROE,alto(HEROE,H*.45))
    if t<2.9:dibujarse(c,s,W/2,H*.84,t,.5,2,b=b)
    else:saltar(c,s,W/2,H*.84,t-2.9,50,1.5,b=b)
    texto(c,'Título del cuento',W/2,H*.18,140,f=TITULO,z=pop(lin(t,2.7,3.2)))
def grupo(c,t,b):
    fondo(c,'#CFE4FA');suelo(c,H*.72,'#A9CDF3');n=min(5,len(PJ))
    for i,k in enumerate(PJ[:n]):
        a=.2+i*.3;q=min(H*.4,W*.8/n*M.TRAZOS[k]['h']/M.TRAZOS[k]['w'])
        saltar(c,sp(k,alto(k,q),PAPEL),W*(i+.5)/n,H*.76,t-a,45,1.7,1 if t>a+.4 else 0,z=pop(lin(t,a,a+.4)),b=(b+i)%3)
    frase(c,'Una frase corta por escena.',t,.6)
def final(c,t,b):
    fondo(c,'#FF7F6B');e=min(W*.8/M.TRAZOS['todo']['w'],H*.72/M.TRAZOS['todo']['h']);s=sp('todo',round(e,2));w,h=s.w,s.h
    c.set_source_rgb(*hx('#FFFDF6'));c.rectangle((W-w)/2,H*.42-h/2,w,h);c.fill()
    f=lin(t,.4,3.4);poner(c,s,W/2,H*.42,trazo=f,color=ease(lin(t,3.3,4)),b=b if f>=1 else 0,centro=True)
    texto(c,'Fin',W/2,H*.93,110,f=TITULO,z=pop(lin(t,4.1,4.5)));fundido(c,lin(t,5.6,6.4))
ESC=[(titulo,5),(grupo,5),(final,6.5)]
if __name__=='__main__':
    ini=inicios(ESC)
    if sys.argv[1:]==['final']:
        p=Pista(ini[-1]);p.musica(2.7,ini[2]+4);p.fx('lapiz',.5,d=2);p.fx('plop',2.6);p.fx('lapiz',ini[2]+.4,d=3);p.acorde(ini[2]+4.1)
        for s in ini[1:-1]:p.fx('viento',s)
        p.guardar('salida/sonido.wav');renderizar(ESC,'salida/corto.mp4','salida/sonido.wav');print('salida/corto.mp4')
    else:muestras(ESC,[1.5,4,ini[1]+.25,ini[1]+3,ini[2]+2,ini[2]+5],'salida/muestras.png',3);print('salida/muestras.png')
