"""Genera las cuatro páginas del portal a partir de datos/noticias.json."""
from pathlib import Path
import json
import base64
import hashlib
from html import escape as e
from datetime import date, datetime, timezone, timedelta

UPDATED = datetime.now(timezone(timedelta(hours=-5))).strftime('%d/%m/%Y · %H:%M')

ROOT = Path(__file__).resolve().parent
SECCIONES = {
    'cultivos': ('Desempeño de cultivos', 'Resumen diario de producción, precios, abastecimiento y comercio agrícola.', 'Diario'),
    'midagri': ('Sector MIDAGRI', 'Resumen diario de acciones, programas y entidades del sector agrario.', 'Diario'),
    'fen': ('FEN y eventos meteorológicos', 'Seguimiento diario de bloqueos de carreteras, huaicos, precipitaciones, granizadas, nevadas y temperaturas máximas.', 'Diario'),
}
CULTIVOS = 'Limón, arroz, papa, cebolla, ajo, zanahoria, tomate, choclo, camote, arveja grano verde, olluco, yuca, mandarina, naranja, manzana, piña, papaya, plátano, arándano, uva, palta, espárrago, café, cacao y mango.'
ICONS={
'cultivos':'<path d="M12 21V10M12 15C5 15 3 10 3 5c6 0 9 3 9 8M12 11c0-5 4-8 9-8 0 6-3 10-9 10"/>',
'midagri':'<path d="M3 9l9-6 9 6M4 10h16M5 20h14M7 11v6m5-6v6m5-6v6M3 21h18"/>',
'fen':'<path d="M6 15a4 4 0 010-8 6 6 0 0111-1 4 4 0 011 8M7 18l-1 3m7-3l-1 3m7-3l-1 3"/>'}
LANDSCAPE='''<svg viewBox="0 0 460 380" role="img" aria-label="Ilustración de campos agrícolas y montañas" xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#dcece1"/><stop offset="1" stop-color="#f6f7e9"/></linearGradient><clipPath id="land"><rect x="12" y="16" width="436" height="340" rx="110"/></clipPath></defs><g clip-path="url(#land)"><rect width="460" height="380" fill="url(#sky)"/><circle cx="328" cy="93" r="40" fill="#d4b46b"/><path d="M-30 248L120 100 230 240 326 148 490 280" fill="#9ab8a2"/><path d="M-20 272L165 152 270 255 380 194 490 280" fill="#6d967c"/><path d="M0 255Q220 165 470 271V400H0" fill="#326c50"/><path d="M-40 312Q200 195 490 288M-40 345Q200 221 490 311M-40 378Q200 248 490 334M-40 411Q200 275 490 357" fill="none" stroke="#80aa6b" stroke-width="19"/><path d="M146 380Q192 308 296 235" fill="none" stroke="#e9d59d" stroke-width="23"/><path d="M19 320Q100 280 185 266" fill="none" stroke="#adc18b" stroke-width="4"/></g><g transform="translate(290 245)"><rect width="142" height="96" rx="18" fill="#fff"/><circle cx="34" cy="35" r="17" fill="#e8f1e8"/><path d="M34 44V28m0 7c-8 0-10-5-10-10 7 0 10 4 10 10m0-5c0-5 4-8 9-8 0 6-4 9-9 9" fill="none" stroke="#326c50" stroke-width="2"/><path d="M65 27h52M65 37h35M23 65h94M23 75h70" stroke="#b4c9ba" stroke-width="5" stroke-linecap="round"/></g><circle cx="42" cy="81" r="8" fill="#c9a869"/><circle cx="427" cy="183" r="5" fill="#8bb196"/></svg>'''

def shell(title, body):
    asset='assets/' if (ROOT/'assets').exists() else ''
    cssver=hashlib.sha256((ROOT/asset/'estilos.css').read_bytes()).hexdigest()[:12]
    return f'''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} | Noticias agropecuarias</title><link rel="stylesheet" href="{asset}estilos.css?v={cssver}"></head>
<body><header class="cabecera"><div class="actualizacion"><span>Última actualización</span><strong>{UPDATED}</strong><small>Hora de Lima</small></div><img src="{asset}logo_midagri.png" alt="Ministerio de Desarrollo Agrario y Riego"></header>
<main>{body}</main><footer><strong>Elaborado por DGESEP-DEIA</strong><br>Seguimiento de noticias del sector agrario</footer></body></html>'''

def generate():
    jsver=hashlib.sha256((ROOT/'reporte-interactivo.js').read_bytes()).hexdigest()[:12]
    datafile=ROOT/'datos/noticias.json'
    if not datafile.exists():datafile=ROOT/'noticias.json'
    data = json.loads(datafile.read_text(encoding='utf-8'))
    cards = ''
    for number,(key,(title,desc,freq)) in enumerate(SECCIONES.items(),1):
        section=data[key]
        section['periodo']='Última noticia disponible: '+date.fromisoformat(max(n['fecha'] for n in section['noticias'])).strftime('%d/%m/%Y') if section['noticias'] else 'Sin noticias incorporadas'
        notes=sorted(section['noticias'],key=lambda n:n['fecha'],reverse=True)
        previews=''.join(f'<li>{e(n["titulo"])}</li>' for n in notes[:3])
        summary=f'<ul class="titulares">{previews}</ul>' if notes else '<p class="pendiente">Sin reporte diario incorporado. Pendiente de revisión y publicación.</p>'
        icon=f'<span class="icono-seccion"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{ICONS[key]}</svg></span>'
        cards += f'<a class="seccion tipo-{key}" href="{key}.html"><div class="tarjeta-top">{icon}<span class="numero">0{number}</span></div><h2>{e(title)}</h2><p>{e(desc)}</p><span class="cobertura">{e(section["periodo"])}</span>{summary}<span class="acceso">Consultar resumen <span aria-hidden="true">→</span></span></a>'
    (ROOT/'index.html').write_text(shell('Inicio', f'<section class="portada"><div class="portada-texto"><span class="etiqueta">Repositorio de noticias</span><h1>Información relevante para el seguimiento del sector agrícola</h1><p>Una mirada al desempeño de los cultivos, las acciones del sector MIDAGRI y los eventos meteorológicos.</p><div class="utilidades"><span>Fechas a elección</span><span>Búsqueda por tema</span><span>PDF institucional</span></div><a class="enlace-explorar" href="#secciones">Explorar las noticias <span aria-hidden="true">↓</span></a></div><div class="portada-visual">{LANDSCAPE}</div></section><div class="secciones-titulo"><h2>Elige un tema de seguimiento</h2><span>Titulares destacados y reportes a tu medida</span></div><nav id="secciones" class="secciones" aria-label="Secciones de noticias">{cards}</nav>'), encoding='utf-8')
    for key,(title,desc,freq) in SECCIONES.items():
        section = data[key]
        section['periodo']='Histórico disponible · Frecuencia diaria'
        notes = sorted(section['noticias'], key=lambda n: date.fromisoformat(n['fecha']), reverse=True)
        rows = ''
        for n in notes:
            date.fromisoformat(n['fecha'])
            if not n['url'].startswith('https://'):
                raise ValueError('Las noticias deben enlazar a HTTPS')
            periods=' '.join(n.get('periodos',[]))
            rows += f'''<article class="noticia" data-periodos="{e(periods)}"><div class="meta"><time datetime="{e(n['fecha'])}">{date.fromisoformat(n['fecha']).strftime('%d/%m/%Y')}</time><span>{e(n['tema'])}</span></div><h2>{e(n['titulo'])}</h2><p class="resumen">{e(n['resumen'])}</p><p class="fuente">Fuente: {e(n['fuente'])}.</p><a class="boton secundario" href="{e(n['url'], quote=True)}">Leer noticia →</a></article>'''
        if not rows:
            rows = '<div class="vacio"><h2>Reportes por incorporar</h2><p>Esta sección está preparada para publicar las noticias diarias revisadas.</p></div>'
        archives = ''.join(f'<li><a href="{e(r["archivo"], quote=True)}">{e(r["titulo"])}</a></li>' for r in section.get('reportes', []))
        archive_html = f'<section class="archivo"><h2>Reportes HTML</h2><ul>{archives}</ul></section>' if archives else ''
        extra = f'<details><summary>Cultivos incluidos en el seguimiento</summary><p>{CULTIVOS}</p></details>' if key == 'cultivos' else ''
        if key == 'fen':
            extra = '<p class="contexto">El seguimiento incluye eventos meteorológicos y afectaciones viales. La relación con el FEN se indicará cuando una fuente competente la establezca.</p>'
        asset='assets/' if (ROOT/'assets').exists() else ''
        logo=ROOT/asset/'logo_midagri.png'
        payload=json.dumps(dict(seccion=key,titulo=title,noticias=notes,logo='data:image/png;base64,'+base64.b64encode(logo.read_bytes()).decode('ascii')),ensure_ascii=False).replace('<','\\u003c')
        selector='<section class="archivo filtro"><h2>Consulta y descarga tu reporte</h2><div class="filtros-diarios"><div><label for="desde">Fecha de inicio</label><input type="date" id="desde" required></div><div><label for="hasta">Fecha de fin</label><input type="date" id="hasta" required></div><div class="buscador"><label for="buscar">Buscar por palabras clave</label><input type="search" id="buscar" placeholder="Ej.: mango, lluvias, precios…"></div></div><p class="contexto">El PDF incluirá las noticias de esta sección que coincidan con las fechas y palabras clave seleccionadas.</p><div class="acciones-filtro"><button class="boton" id="descargar-filtrado" type="button">Descargar reporte institucional PDF</button><button class="boton inicio" id="restablecer" type="button">Restablecer filtros</button></div><p id="cantidad" role="status" aria-live="polite"></p><p id="error-filtro" role="alert"></p></section><div id="sin-resultados" class="vacio" hidden>No se encontraron noticias. Prueba otro rango de fechas o palabras clave.</div>'
        if section.get('periodos'):
            downloads=''.join(f'<li><a href="{e(p["pdf"])}" download>PDF original · {e(p["label"])}</a></li>' for p in section['periodos'])
            archive_html+=f'<details class="archivo"><summary>Reportes originales por periodo</summary><ul>{downloads}</ul></details>'
        selector+=f'<script type="application/json" id="datos-reporte">{payload}</script><script defer src="jspdf.umd.min.js"></script><script defer src="jspdf.plugin.autotable.min.js"></script><script defer src="reporte-interactivo.js?v={jsver}"></script>'
        body = f'<a class="boton inicio" href="index.html">← Inicio</a><section class="intro"><span class="etiqueta">{e(freq)}</span><h1>{e(title)}</h1><p>{e(desc)}</p><p class="periodo">{e(section["periodo"])}</p>{extra}</section>{selector}<section class="noticias" aria-label="Noticias ordenadas de más reciente a más antigua">{rows}</section>{archive_html}<a class="boton inicio" href="index.html">← Volver al inicio</a>'
        (ROOT/f'{key}.html').write_text(shell(title, body), encoding='utf-8')
    print('Portal generado: inicio y tres secciones.')

if __name__ == '__main__':
    generate()

