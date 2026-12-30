"""Motor de animación: recortes de trazos.json sobre cairo. Una escena es f(c,t,b):
c = contexto cairo, t = segundos desde que empieza la escena, b = variante del temblor (0..2)."""
import math,os,random,subprocess,json,multiprocessing as mp,numpy as np,cv2,cairocffi as C,cairosvg
from skimage.graph import MCP_Geometric
from digitalizar import suave
W,H,FPS=1920,1080,30
INK,NOCHE,PAPEL='#1D2A8C','#18215F','#FFF7E6'
TITULO,TEXTO='GrandstanderFilm','AndikaFilm'
TRAZOS={}
def iniciar(trazos,ancho=1920,alto=1080):
    global W,H,INK;W,H=ancho,alto;TRAZOS.update(json.load(open(trazos)));INK=TRAZOS['todo']['tinta']
hx=lambda c:tuple(int(c[i:i+2],16)/255 for i in(1,3,5))
# ---- tiempo
def lin(t,a,b): return min(1,max(0,(t-a)/(b-a)))
def ease(u): u=min(1,max(0,u));return u*u*(3-2*u)
def pop(u): return 0 if u<=0 else 1 if u>=1 else 1+2.7*(u-1)**3+1.7*(u-1)**2   # aparece pasándose un poco
# ---- imágenes
def _ras(s,w,h):
    a=cv2.imdecode(np.frombuffer(cairosvg.svg2png(bytestring=s.encode(),output_width=int(w),output_height=int(h)),np.uint8),-1)
    if a.shape[2]==3:a=np.dstack([a,np.full(a.shape[:2],255,np.uint8)])
    a=a.astype(np.float32);a[...,:3]*=a[...,3:]/255;return a.astype(np.uint8)
def _surf(a):
    a=np.ascontiguousarray(a);h,w=a.shape[:2];return C.ImageSurface(C.FORMAT_ARGB32,w,h,data=bytearray(a.tobytes()),stride=w*4)
def _temblor(a,seed,amp=1.7):
    if not seed:return a
    h,w=a.shape[:2];r=np.random.RandomState(seed);g=lambda:cv2.resize(r.uniform(-amp,amp,(max(3,h//45),max(3,w//45))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
    X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32));return cv2.remap(a,X+g(),Y+g(),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
class Sprite:
    def __init__(s,k,esc,bajo=None):
        v=TRAZOS[k];p=8;s.w,s.h=int((v['w']+2*p)*esc),int((v['h']+2*p)*esc)
        hd=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{v["x"]-p} {v["y"]-p} {v["w"]+2*p} {v["h"]+2*p}">'
        f=''.join(f'<path d="{suave(q)}" fill="{c}" fill-opacity="{o}"/>' for c,o,q in v['rellenos'])
        if bajo and v['rellenos']:f=f'<path d="{suave(v["rellenos"][0][2])}" fill="{bajo}"/>'+f
        s.ia=_ras(hd+f'<path transform="translate({v["x"]} {v["y"]})" fill="{v["tinta"]}" fill-rule="evenodd" d="{v["d"]}"/></svg>',s.w,s.h)
        fa=_ras(hd+f'<g transform="translate(3 3)">{f}</g></svg>',s.w,s.h)
        s.tinta=[_surf(_temblor(s.ia,i)) for i in range(3)];s.color=[_surf(_temblor(fa,i+5)) for i in range(3)]
        s.pie=np.where(s.ia[...,3].max(1)>60)[0].max();s.dm=None
    def dist(s):
        """Distancia recorrida SOBRE la tinta: permite que el trazo aparezca como si se dibujara."""
        if s.dm is None:
            m=(s.ia[...,3]>40).astype(np.uint8);n,l,st,_=cv2.connectedComponentsWithStats(m,connectivity=8);D=np.full(m.shape,9e9,np.float32);off=0
            for i in sorted(range(1,n),key=lambda i:st[i][0]+st[i][1]*.6):
                x,y,w,h,_a=st[i];p=l[y:y+h,x:x+w]==i;yy,xx=np.where(p);j=np.argmin(xx+yy*.3)
                c,_=MCP_Geometric(np.where(p,1.,np.inf)).find_costs([(yy[j],xx[j])]);D[y:y+h,x:x+w][p]=off+c[p];off+=c[p].max()+12
            s.dm=D/off
        return s.dm
    def punta(s,f): d=s.dist();j=int(np.argmax(np.where(d<=max(f,.004),d,-1)));return j%s.w,j//s.w
_c={}
def sp(k,esc,bajo=None):
    """Personaje a su escala FINAL (no agrandar después). bajo=PAPEL evita que un relleno translúcido deje ver el fondo."""
    q=(k,esc,bajo)
    if q not in _c:_c[q]=Sprite(*q)
    return _c[q]
# ---- actores: (x,y) es el punto de apoyo de los pies; centro=True usa el centro
def poner(c,s,x,y,z=1,sx=1,sy=1,rot=0,trazo=1,color=1,b=0,centro=False,a=1):
    if z<=.01:return   # cairo falla con escala 0
    c.save();c.translate(x,y);c.rotate(rot);c.scale(z*sx,z*sy);c.translate(-s.w/2,-s.h/2 if centro else -s.pie)
    if color>0:
        c.save();e=.85+.15*color;c.translate(s.w/2,s.h/2);c.scale(e,e);c.translate(-s.w/2,-s.h/2);c.set_source_surface(s.color[b],0,0);c.paint_with_alpha(min(1,color)*a);c.restore()
    if trazo>=1:c.set_source_surface(s.tinta[b],0,0);c.paint_with_alpha(a)
    elif trazo>0:
        k=np.clip((trazo-s.dist())*s.w*2,0,1)[...,None];c.set_source_surface(_surf((s.ia*k).astype(np.uint8)),0,0);c.paint()
    c.restore()
def saltar(c,s,x,y,t,alto=60,f=1.6,on=1,**k):
    """Salto con aplastar y estirar. on=0 lo deja quieto."""
    p=(t*f)%1;q=max(0,1-min(p,1-p)*7)*.12*on;poner(c,s,x,y-alto*math.sin(math.pi*p)*on,sx=1+q,sy=1-q,**k)
def dibujarse(c,s,x,y,t,t0,dur,lapiz_z=1,b=0,**k):
    """El lápiz dibuja al personaje entre t0 y t0+dur; después aparece el color."""
    f=lin(t,t0,t0+dur)
    if f<=0:return
    poner(c,s,x,y,trazo=f,color=pop(lin(t,t0+dur,t0+dur+.35)),b=b,**k)
    if f<1 and lapiz_z:px,py=s.punta(f);lapiz(c,x-s.w/2+px,y-s.pie+py,lapiz_z,.45+.06*math.sin(t*25))
_l={}
def lapiz(c,x,y,z=1,rot=.45,color='#3F6BFF',borde=None,a=1):
    """Lápiz con la punta en (x,y). De noche, borde=PAPEL."""
    q=(color,borde or INK)
    if q not in _l:
        L=lambda d:f'<path d="{d}" fill="none" stroke="{q[1]}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>'
        _l[q]=_surf(_ras(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-60 -320 120 340"><path d="M0 0L-20 -53L20 -54Z" fill="#F9DCC0"/><path d="M0 0L-7 -19L7 -20Z" fill="{INK}"/><path d="M-20 -52L-22 -262L20 -264L20 -54Z" fill="{color}"/><path d="M-22 -262C-22 -296 18 -298 20 -264Z" fill="#FF7F6B"/>'+L('M0 0L-20 -53L-22 -262C-22 -296 18 -298 20 -264L20 -54Z')+L('M-20 -53Q0 -47 20 -54')+L('M-22 -260L20 -262')+'</svg>',180,510))
    c.save();c.translate(x,y);c.rotate(rot);c.scale(z/1.5,z/1.5);c.set_source_surface(_l[q],-90,-480);c.paint_with_alpha(a);c.restore()
# ---- texto
def texto(c,s,x,y,tam=58,color=NOCHE,a=1,al='c',f=None,z=1,rot=0):
    if a<=0 or z<=.01:return
    c.save();c.select_font_face(f or TEXTO);c.set_font_size(tam);an=c.text_extents(s)[4]
    if an*z>W*.94:c.set_font_size(tam*W*.94/an/z);an=W*.94/z
    c.translate(x,y);c.rotate(rot);c.scale(z,z);c.translate({'c':-an/2,'l':0,'r':-an}[al],0);c.set_source_rgba(*hx(color),a);c.move_to(0,0);c.show_text(s);c.new_path();c.restore()
def frase(c,s,t,desde,hasta=99,x=None,y=None,**k):
    """Frase del cuento, con entrada y salida suaves. Por defecto, centrada abajo."""
    u=ease(lin(t,desde,desde+.35));texto(c,s,W/2 if x is None else x,(H*.9 if y is None else y)+14*(1-u),a=u*(1-lin(t,hasta-.25,hasta)),**k)
# ---- decorado
def fondo(c,col): c.set_source_rgb(*hx(col));c.paint()
def suelo(c,y,col,fase=0):
    c.new_path();c.move_to(0,H+5)
    for x in range(0,W+41,40):c.line_to(x,y+16*math.sin(x/210+fase)+8*math.sin(x/97))
    c.line_to(W+40,H+5);c.close_path();c.set_source_rgb(*hx(col));c.fill()
def curva(p,n=24,cerrada=False):
    if cerrada:p=[p[-1]]+list(p)+[p[0],p[1]]
    o=[]
    for i in range(len(p)-1):
        a,b,d,e=p[max(0,i-1)],p[i],p[i+1],p[min(len(p)-1,i+2)]
        for j in range(n):
            u=j/n;o.append([.5*(2*b[q]+(d[q]-a[q])*u+(2*a[q]-5*b[q]+4*d[q]-e[q])*u*u+(3*b[q]-a[q]-3*d[q]+e[q])*u**3) for q in(0,1)])
    o.append(p[-1]);o=np.array(o,float)
    if cerrada:o=o[n:-n]
    return o,np.r_[0,np.cumsum(np.hypot(*np.diff(o,axis=0).T))]
def en(cv,f): o,L=cv;q=max(0,min(1,f))*L[-1];return float(np.interp(q,L,o[:,0])),float(np.interp(q,L,o[:,1]))
def linea(c,cv,f=1,ancho=13,col=None):
    """Dibuja la fracción f de una curva: caminos que avanzan, hilos, conexiones."""
    if f<=0:return
    o,L=cv;c.new_path();c.set_line_cap(1);c.set_line_join(1);c.set_line_width(ancho);c.set_source_rgb(*hx(col or INK))
    for p in list(o[L<f*L[-1]])+[en(cv,f)]:c.line_to(*p)
    c.stroke()
def burbuja(c,x,y,rx,ry,col,fase=0,borde=None,a=1):
    if rx<=0 or ry<=0:return
    n=10;cv=curva([(x+rx*(1+.035*math.sin(3*i+fase))*math.cos(2*math.pi*i/n),y+ry*(1+.035*math.cos(2*i+fase))*math.sin(2*math.pi*i/n)) for i in range(n)],14,True)
    c.new_path();[c.line_to(*q) for q in cv[0]];c.close_path();c.set_source_rgba(*hx(col),a);c.fill()
    if borde:linea(c,cv,1,10,borde)
_r=random.Random(4);_g=[(_r.random(),_r.random(),_r.uniform(28,60),_r.uniform(.8,1.3)) for _ in range(60)]
def lluvia(c,t,col,hasta=None):
    hasta=hasta or H*.8;c.set_line_width(5);c.set_line_cap(1);c.set_source_rgb(*hx(col))
    for u,v,h,k in _g:
        y=(v*H+t*620*k)%(H+80)-60
        if y<hasta-60:c.new_path();c.move_to(u*W,y);c.line_to(u*W-h*.25,y+h);c.stroke()
def estrellas(c,t,col='#FFCF3F',n=70):
    r=random.Random(3)
    for i in range(n):texto(c,'+',r.uniform(.01,.99)*W,r.uniform(.03,.85)*H,44,col,a=.3+.35*(1+math.sin(t*3+i*1.7)))
def destello(c,x,y,r,u,col,n=12):
    """Rayitos de sorpresa; u va de 0 a 1."""
    if 0<u<1:
        c.set_line_width(12*(1-u)+2);c.set_line_cap(1);c.set_source_rgb(*hx(col));k=1-(1-u)**3
        for i in range(n):
            a=2*math.pi*i/n+.2;c.new_path();c.move_to(x+math.cos(a)*r*(.7+.5*k),y+math.sin(a)*r*(.7+.5*k));c.line_to(x+math.cos(a)*r*(.85+.75*k),y+math.sin(a)*r*(.85+.75*k));c.stroke()
def fundido(c,u,col=NOCHE):
    if u>0:c.set_source_rgba(*hx(col),u);c.paint()
# ---- render
TR=.55
def inicios(esc):
    o=[0]
    for _,d in esc:o.append(o[-1]+d)
    return o
def cuadro(esc,t):
    st=inicios(esc);s=C.ImageSurface(C.FORMAT_ARGB32,W,H);c=C.Context(s);i=max(j for j in range(len(esc)) if st[j]<=t+1e-6);u=t-st[i];b=int(t*7)%3
    if i and u<TR:   # transición: una mancha que crece
        c.save();esc[i-1][0](c,esc[i-1][1]+u,b);c.restore();r=math.hypot(W,H)*.56*ease(u/TR);c.new_path()
        for k in range(60):a=2*math.pi*k/60;q=r*(1+.06*math.sin(5*a+i));c.line_to(W/2+q*math.cos(a),H/2+q*math.sin(a))
        c.close_path();c.clip()
    c.save();esc[i][0](c,u,b);c.restore();s.flush();return s   # guardar s en una variable antes de leer sus datos
def muestras(esc,tiempos,salida,col=4):
    """Hoja de contacto para revisar ANTES de renderizar."""
    v=[]
    for t in tiempos:
        s=cuadro(esc,t);a=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4)[...,:3];a=cv2.resize(a,(int(360*W/H),360) if W>H else (300,int(300*H/W)),interpolation=cv2.INTER_AREA);cv2.putText(a,f'{t:.1f}s',(8,22),0,.6,(0,0,220),2);v.append(cv2.copyMakeBorder(a,4,4,4,4,cv2.BORDER_CONSTANT,value=(255,255,255)))
    while len(v)%col:v.append(np.full_like(v[0],255))
    cv2.imwrite(salida,np.vstack([np.hstack(v[i:i+col]) for i in range(0,len(v),col)]))
def _parte(a):
    esc,i,d=a;st=inicios(esc);p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgra -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p'.split()+[f'{d}/tmp{i}.mp4'],stdin=subprocess.PIPE)
    for n in range(round(st[i]*FPS),round(st[i+1]*FPS)):s=cuadro(esc,n/FPS);p.stdin.write(bytes(s.get_data()))
    p.stdin.close()
    if p.wait():raise RuntimeError(f'ffmpeg falló en la escena {i}')
    os.replace(f'{d}/tmp{i}.mp4',f'{d}/esc{i}.mp4')
def renderizar(esc,salida,audio=None,solo=None,procesos=2):
    """Cada escena es un archivo. solo=[2,3] rehace esas y reutiliza el resto (incluye la siguiente a la que cambió: contiene su transición)."""
    d=os.path.splitext(os.path.abspath(salida))[0]+'_partes';os.makedirs(d,exist_ok=True)
    ctx=mp.get_context('fork')
    with ctx.Pool(procesos) as p:p.map(_parte,[(esc,i,d) for i in (range(len(esc)) if solo is None else solo)],chunksize=1)
    open(f'{d}/l.txt','w').writelines(f"file 'esc{i}.mp4'\n" for i in range(len(esc)))
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-i',f'{d}/l.txt']+(['-i',audio,'-map','0:v','-map','1:a','-c:a','aac','-b:a','192k'] if audio else [])+['-c:v','copy','-movflags','+faststart',salida],check=True)
