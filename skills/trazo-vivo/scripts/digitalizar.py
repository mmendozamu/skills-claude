#!/usr/bin/env python3
"""Rescata los trazos de la foto de un dibujo y los vectoriza sin redibujarlos.

1) Mapa con coordenadas:   digitalizar.py foto.jpg salida/
2) Personajes por separado: digitalizar.py foto.jpg salida/ personajes.json

personajes.json (coordenadas leídas en salida/mapa.png):
{"tinta":"#1D2A8C", "recorte":[x0,y0,x1,y1], "umbral":24, "min_punto":7,
 "personajes":{"nombre":{"contorno":[[x,y],...], "color":"#FFCF3F", "tinta":"#1D2A8C",
                         "rellenos":[["#F9DCC0",1,[[x,y],...]]]}}}
Solo "personajes.*.contorno" es obligatorio. "color" crea la mancha solo; "rellenos" añade
manchas a mano (cara, pelo) encima. Siempre se agrega "todo", el dibujo completo.
"""
import sys,os,json,cv2,numpy as np,potrace,cairosvg
Z=4; ANCHO=1280
def leer(p):
    im=cv2.imread(p)
    if im is None: sys.exit(f'No pude abrir {p} (si es HEIC, conviértela a JPG)')
    k=ANCHO/im.shape[1]
    return cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC)
def mascara(im,umbral=24,min_punto=7,recorte=None):
    h,w=im.shape[:2]
    # Fondo = papel con sus sombras: cerrar borra los trazos, desenfocar suaviza la luz.
    s=cv2.resize(im,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)
    s=cv2.GaussianBlur(cv2.morphologyEx(s,cv2.MORPH_CLOSE,np.ones((31,31),np.uint8)),(0,0),8)
    d=np.clip(cv2.resize(s,(w,h)).astype(np.float32)-im.astype(np.float32),0,255)
    t=np.sort(d,2);tinta=t[...,2]*.75+t[...,1]*.25         # sirve para tinta de cualquier color
    croma=t[...,2]-t[...,0]                                  # los puntos grises de la hoja tienen poco
    g=cv2.GaussianBlur(cv2.resize(tinta,None,fx=Z,fy=Z,interpolation=cv2.INTER_CUBIC),(0,0),1.6)
    # Histéresis: lo tenue se conserva solo si toca un trazo seguro.
    n,l=cv2.connectedComponents((g>umbral*.55).astype(np.uint8));ok=np.zeros(n,bool);ok[np.unique(l[g>umbral])]=True;ok[0]=False
    m=cv2.morphologyEx(ok[l].astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    if recorte:
        x0,y0,x1,y1=[int(v*Z) for v in recorte];q=np.zeros_like(m);q[y0:y1,x0:x1]=m[y0:y1,x0:x1];m=q
    n,l,st,_=cv2.connectedComponentsWithStats(m,connectivity=8);c4=cv2.resize(croma,None,fx=Z,fy=Z);ok=np.zeros(n,bool)
    for i in range(1,n):
        x,y,a,b,_a=st[i];e=max(a,b)/Z
        if e<min_punto*.46: continue
        if e<min_punto and c4[y:y+b,x:x+a][l[y:y+b,x:x+a]==i].mean()<14: continue
        ok[i]=True
    return ok[l].astype(np.uint8)
def vector(m):
    # potracer traza lo que es False, por eso se invierte.
    f=lambda p:f'{p.x/Z:.1f} {p.y/Z:.1f}';s=''
    for c in potrace.Bitmap(m.astype(bool)==False).trace(turdsize=6,alphamax=1.1,opttolerance=.4):
        s+='M'+f(c.start_point)
        for g in c.segments: s+=('L'+f(g.c)+'L'+f(g.end_point)) if g.is_corner else 'C'+f(g.c1)+' '+f(g.c2)+' '+f(g.end_point)
        s+='Z'
    return s
def suave(p):
    n=len(p);g=lambda j:p[j%n];s=f'M{p[0][0]:.1f} {p[0][1]:.1f}'
    for i in range(n):
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        s+=f'C{b[0]+(c[0]-a[0])/6:.1f} {b[1]+(c[1]-a[1])/6:.1f} {c[0]-(d[0]-b[0])/6:.1f} {c[1]-(d[1]-b[1])/6:.1f} {c[0]:.1f} {c[1]:.1f}'
    return s+'Z'
def mancha(m,ox,oy):
    """Silueta aproximada del trazo aunque esté abierto (envolvente convexa, 14 puntos)."""
    p=cv2.convexHull(np.argwhere(m)[:,::-1].astype(np.int32))[:,0,:].astype(float);q=np.vstack([p,p[:1]])
    L=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];u=np.linspace(0,L[-1],15)[:-1]
    return [[float(np.interp(v,L,q[:,0])/Z+ox),float(np.interp(v,L,q[:,1])/Z+oy)] for v in u]
def svg(v,vb,fondo=None,color=True):
    x,y,w,h=vb;f=''.join(f'<path d="{suave(p)}" fill="{c}" fill-opacity="{o}"/>' for c,o,p in v['rellenos']) if color else ''
    b=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fondo}"/>' if fondo else ''
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" width="{w}" height="{h}">{b}<g transform="translate(3 3)">{f}</g><path transform="translate({v["x"]} {v["y"]})" fill="{v["tinta"]}" fill-rule="evenodd" d="{v["d"]}"/></svg>'
def main():
    if len(sys.argv)<3: sys.exit(__doc__)
    foto,sal=sys.argv[1:3];cfg=json.load(open(sys.argv[3])) if len(sys.argv)>3 else {};os.makedirs(sal,exist_ok=True)
    im=leer(foto);H,W=im.shape[:2];m=mascara(im,cfg.get('umbral',24),cfg.get('min_punto',7),cfg.get('recorte'))
    g=im.copy();g[cv2.resize(m*255,(W,H),interpolation=cv2.INTER_AREA)>90]=(140,42,29)
    for x in range(0,W,100): cv2.line(g,(x,0),(x,H),(90,90,255),1);cv2.putText(g,str(x),(x+3,13),0,.45,(0,0,220),1,cv2.LINE_AA)
    for y in range(0,H,100): cv2.line(g,(0,y),(W,y),(90,90,255),1);cv2.putText(g,str(y),(3,y+26),0,.45,(0,0,220),1,cv2.LINE_AA)
    cv2.imwrite(f'{sal}/mapa.png',g);out={};base=cfg.get('tinta','#1D2A8C')
    for k,c in cfg.get('personajes',{}).items():
        po=np.array(c['contorno'],float);x0,y0=np.maximum(np.floor(po.min(0)),0).astype(int);x1,y1=np.minimum(np.ceil(po.max(0)),[W,H]).astype(int)
        q=np.zeros_like(m);cv2.fillPoly(q,[np.round(po*Z).astype(np.int32)],1);r=(m*q)[y0*Z:y1*Z,x0*Z:x1*Z]
        if r.sum()<50: print(f'AVISO: "{k}" no contiene trazos; revisa su contorno');continue
        rel=[[c['color'],1,mancha(r,x0,y0)]] if c.get('color') else [];rel+=c.get('rellenos',[])
        out[k]=dict(d=vector(r),x=int(x0),y=int(y0),w=int(x1-x0),h=int(y1-y0),tinta=c.get('tinta',base),rellenos=rel)
    todo=dict(d=vector(m),x=0,y=0,w=W,h=H,tinta=base,rellenos=[r for v in out.values() for r in v['rellenos']]);out['todo']=todo
    json.dump(out,open(f'{sal}/trazos.json','w'))
    open(f'{sal}/dibujo_trazo.svg','w').write(svg(todo,(0,0,W,H),color=False))
    cairosvg.svg2png(bytestring=svg(todo,(0,0,W,H),'#FFFDF6').encode(),write_to=f'{sal}/dibujo_color.png',output_width=W*3)
    cel=[]
    for k,v in out.items():
        if k=='todo': continue
        e=min(300/v['w'],270/v['h']);b=cairosvg.svg2png(bytestring=svg(v,(v['x']-6,v['y']-6,v['w']+12,v['h']+12),'#FFFFFF').encode(),output_width=max(1,int(v['w']*e)),output_height=max(1,int(v['h']*e)))
        a=cv2.imdecode(np.frombuffer(b,np.uint8),1);t=np.full((310,320,3),255,np.uint8);t[30:30+a.shape[0],10:10+a.shape[1]]=a;cv2.putText(t,k,(8,20),0,.55,(0,0,220),1,cv2.LINE_AA);cel.append(t)
    if cel:
        while len(cel)%4: cel.append(np.full((310,320,3),245,np.uint8))
        cv2.imwrite(f'{sal}/personajes.png',np.vstack([np.hstack(cel[i:i+4]) for i in range(0,len(cel),4)]))
    print(f'{W}x{H}; personajes: {[k for k in out if k!="todo"]}; archivos en {sal}/')
if __name__=='__main__': main()
