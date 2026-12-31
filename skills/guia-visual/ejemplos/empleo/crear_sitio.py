"""Crea un portal de empleo de mentira para probar la guía sin tocar sitios reales."""
import datetime, html, json, pathlib, sys
AQUI = pathlib.Path(__file__).resolve().parent; S = AQUI / 'sitio'; S.mkdir(exist_ok=True); (AQUI / 'salida').mkdir(exist_ok=True)
MES = 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()
hoy = datetime.date.today(); dia = lambda n: (lambda d: f'{d.day} de {MES[d.month - 1]} de {d.year}')(hoy + datetime.timedelta(days=n))
OFERTAS = [('Coordinación de Innovación y Emprendimiento', 'Incubadora Bahía Norte', 'Concepción', 12), ('Relatoría de cursos para emprendedores', 'Consultora Los Aromos', 'Talcahuano', 20),
           ('Gestor de fomento productivo', 'Municipio de Puerto Ejemplo', 'Coronel', 8), ('Mentor de negocios para pymes', 'Centro Pyme del Ejemplo', 'Concepción', 25),
           ('Conductor de camión', 'Transportes Ficticios', 'Los Ángeles', 15), ('Técnico en enfermería', 'Clínica Inventada', 'Talcahuano', 9)]
CSS = '''*{box-sizing:border-box}body{margin:0;font:18px/1.5 system-ui,sans-serif;color:#1d2b24;background:#f3f6f4}header{background:#1e5b45;color:#fff;padding:18px 48px;display:flex;justify-content:space-between;align-items:center}header b{font-size:22px}header span{font-size:16px}
main{max-width:980px;margin:auto;padding:34px 24px 60px}h1{font-size:32px;line-height:1.15;margin:0 0 22px}ul{list-style:none;margin:0;padding:0}.oferta{background:#fff;padding:20px 24px;border-bottom:1px solid #d5dfd9}.oferta h2{font-size:20px;margin:0}.oferta p{margin:4px 0 0;color:#4a5c53}a{color:#1e5b45}
form{background:#fff;padding:28px 32px;display:grid;grid-template-columns:1fr 1fr;gap:20px 28px}label{font-weight:600;display:block}label input,label select,label textarea{font-weight:400!important}.dos{grid-column:1/-1}input:not([type=checkbox]),select,textarea{width:100%;font:inherit;padding:11px 12px;border:1px solid #8fa399;border-radius:6px;margin-top:6px;background:#fff}textarea{height:112px;resize:none}
button{font:700 18px system-ui;background:#1e5b45;color:#fff;border:0;border-radius:6px;padding:14px 26px;cursor:pointer}.ok{background:#fff;padding:44px 40px}'''
pag = lambda t, c: f'<!DOCTYPE html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{t}</title><style>{CSS}</style><header><b>Portal de Ejemplo</b><span>Sitio inventado para practicar</span></header><main>{c}</main></html>'
e = html.escape
def w(n, t): (S / n).write_text(t, encoding='utf-8')
w('robots.txt', 'User-agent: *\nAllow: /\n')
w('index.html', pag('Ofertas', '<h1>Ofertas de trabajo</h1><ul>' + ''.join(f'<li class="oferta"><h2><a href="oferta-{i}.html">{e(t)}</a></h2><p class="empresa">{e(q)}</p><p class="lugar">Comuna: {c}</p><p class="cierre">Cierre: {dia(n)}</p></li>' for i, (t, q, c, n) in enumerate(OFERTAS, 1)) + '</ul>'))
for i, (t, q, c, n) in enumerate(OFERTAS, 1): w(f'oferta-{i}.html', pag(t, f'<h1>{e(t)}</h1><div class="ok"><p><b>{e(q)}</b>, {c}. Cierra el {dia(n)}.</p><p>Buscamos a alguien que acompañe a emprendedores, diseñe talleres y coordine con instituciones de la zona.</p><p><a href="ingresar.html" id="postular"><button type="button">Postular</button></a></p></div>'))
w('ingresar.html', pag('Ingresar', '<h1>Ingresa a tu cuenta</h1><form action="postular.html"><label>Correo<input value="camila@example.com"></label><label>Contraseña<input id="clave" type="password" value="solo-demostracion"></label><div class="dos"><button id="entrar">Ingresar</button></div></form>'))
w('postular.html', pag('Postular', '''<h1>Tu postulación</h1><form action="recibida.html" method="get" onsubmit="location='recibida.html';return false"><label>Nombre<input id="nombre"></label><label>Correo<input id="correo"></label>
<label>Disponibilidad<select id="disponibilidad"><option>Elige una opción</option><option>Inmediata</option><option>En 30 días</option></select></label><label>Carta en PDF<input id="carta" type="file"></label>
<label class="dos">¿Qué experiencia tienes con emprendedores?<textarea id="experiencia"></textarea></label><label class="dos"><input type="checkbox" id="declaro"> Declaro que mis datos son verdaderos</label><div class="dos"><button id="enviar">Enviar postulación</button></div></form>'''))
w('recibida.html', pag('Recibida', '<div class="ok"><h1>Recibimos tu postulación</h1><p>Guarda este comprobante: EJEMPLO-001.</p></div>'))
fuentes = {'fuentes': [{'nombre': 'Portal de Ejemplo', 'tipo': 'html', 'url': sys.argv[1] + '/index.html', 'item': 'li.oferta', 'campos': {'titulo': 'h2 a', 'institucion': '.empresa', 'comuna': {'css': '.lugar', 'patron': 'Comuna: (.+)'}, 'cierre': {'css': '.cierre', 'patron': 'Cierre: (.+)'}, 'url': 'h2 a@href'}}]}
(AQUI / 'fuentes.json').write_text(json.dumps(fuentes, ensure_ascii=False, indent=1), encoding='utf-8')
