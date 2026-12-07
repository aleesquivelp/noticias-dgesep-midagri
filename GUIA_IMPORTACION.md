# Incorporar HTML nuevos

Sube el archivo HTML a la carpeta `entradas/` del repositorio (Add file → Upload files dentro de esa carpeta). Al guardar, GitHub Actions ejecuta el importador, regenera las páginas y publica el portal. Consulta el resultado en Actions. No es necesario editar manualmente las tres páginas.

## Formatos admitidos

1. Tablas con columnas Fecha (`DD/MM/AAAA`), Cultivo/entidad, Resumen, Fuente y Enlace. También admite cuatro columnas cuando `Fuente:` figura al final del resumen.
2. Artículos con este formato:

```html
<article data-tema="Mango y limón">
  <time datetime="2026-12-04">04/12/2026</time>
  <h2>Título de la noticia</h2>
  <p>Resumen de la nota.</p>
  <p class="fuente">Fuente: Nombre del medio</p>
  <a href="https://ejemplo.pe/noticia">Leer noticia</a>
</article>
```

Para confirmar manualmente la sección agrega `data-seccion="cultivos"`, `data-seccion="midagri"` o `data-seccion="fen"` en el artículo. El HTML se analiza como texto: no se ejecutan sus scripts. Un HTML con otro formato requiere adaptarlo a esta estructura; no se interpreta cualquier diseño de manera infalible.

## Criterios de distribución

- Sección explícita revisada en el HTML.
- Cultivo nombrado en el titular: Cultivos, incluso si el daño tiene origen climático.
- Entidad agraria en el titular: MIDAGRI.
- Evento meteorológico, aviso o afectación vial: FEN.
- Casos ambiguos y temas sanitarios, laborales, bonos o política: `pendientes_revision.json`, sin publicación automática.

El importador normaliza URL y evita repetir enlaces dentro de cada sección. Conserva la fecha y ordena de más reciente a más antigua. `clasificacion.json` explica las decisiones de la última ejecución. Las reglas son heurísticas y requieren revisión editorial.

## Ejecutar en tu computadora

```powershell
python importar_noticias.py "ruta\al\nuevo_reporte.html"
python generar_portal.py
```

Sube las páginas regeneradas y `noticias.json` si haces la actualización localmente. No vuelvas a subir un `noticias.json` antiguo, porque reemplazaría las noticias incorporadas después.

## PDF descargables

Sube el PDF original al repositorio. En `noticias.json`, agrega a `periodos` de la sección un objeto `{"id":"2026-12-08_2026-12-08","label":"08/12/2026","pdf":"Reporte_diario_2026-12-08.pdf"}`. El filtro asigna las noticias a periodos por fecha. El HTML por sí solo no crea un PDF ni deduce que un PDF de otro periodo deba reemplazarse.
