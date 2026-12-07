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

def shell(title, body):
    asset='assets/' if (ROOT/'assets').exists() else ''
    return f'''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} | Noticias agropecuarias</title><link rel="stylesheet" href="{asset}estilos.css"></head>
<body><div class="franja">Ministerio de Desarrollo Agrario y Riego <span>Perú</span></div><header class="cabecera"><a class="marca" href="index.html"><span>DGESEP · DEIA</span>Noticias agropecuarias</a><img src="{asset}logo_midagri.png" alt="Ministerio de Desarrollo Agrario y Riego"></header>
<div class="actualizacion">Última actualización del portal: <strong>{UPDATED}</strong> · Hora de Lima</div><main>{body}</main><footer><strong>Elaborado por DGESEP-DEIA</strong><br>Seguimiento de noticias del sector agrario</footer></body></html>'''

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
        cards += f'<a class="seccion" href="{key}.html"><div class="tarjeta-top"><span class="etiqueta">{e(freq)}</span><span class="numero">0{number}</span></div><h2>{e(title)}</h2><p>{e(desc)}</p><span class="cobertura">{e(section["periodo"])}</span>{summary}<span class="acceso">Consultar resumen {freq.lower()} <span aria-hidden="true">→</span></span></a>'
    (ROOT/'index.html').write_text(shell('Inicio', f'<section class="intro"><span class="etiqueta">Repositorio de noticias</span><h1>Información relevante para el seguimiento del sector agrícola</h1><p>Consulta diariamente el desempeño de cultivos, las novedades del sector MIDAGRI y los eventos meteorológicos. Filtra por fechas y palabras clave para descargar tu reporte.</p></section><nav class="secciones" aria-label="Secciones de noticias">{cards}</nav>'), encoding='utf-8')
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

