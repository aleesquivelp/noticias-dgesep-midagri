"""Importa HTML de entradas/; clasifica, valida y evita duplicados por URL.
Uso: python importar_noticias.py [archivo.html ...] [--json archivo.json]
"""
from pathlib import Path
from html.parser import HTMLParser
import argparse, json, re, unicodedata
from datetime import date
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

ROOT=Path(__file__).resolve().parent
def normal(text):
    return ''.join(c for c in unicodedata.normalize('NFD',text.lower()) if unicodedata.category(c)!='Mn')
def canonical(url):
    p=urlsplit(url)
    return urlunsplit((p.scheme.lower(),p.netloc.lower().removeprefix('www.'),p.path.rstrip('/'),urlencode([(k,v) for k,v in parse_qsl(p.query) if not k.startswith('utm_')]),''))
CROPS=r'\b(limon|arroz|papa|cebolla|ajo|zanahoria|tomate|choclo|camote|arveja|olluco|yuca|mandarina|naranja|manzana|pina|papaya|platano|banano|arandano|uva|palta|esparrago|cafe|cacao|mango)s?\b'
INSTIT=r'\b(midagri|ministerio de desarrollo agrario|agromercado|agro rural|agrorural|agrobanco|senasa|in ia|inia|autoridad nacional del agua|psi)\b'
HAZARDS=r'\b(lluvia|lluvias|huaico|huaicos|inundacion|inundaciones|desborde|desbordes|granizada|granizadas|nevada|nevadas|precipitaciones|temperatura|temperaturas|friaje|sequia|deslizamientos|el nino|fen|senamhi|carreteras bloqueadas)\b'
OUTSIDE=r'\b(dengue|suspension perfecta|medidas laborales|bono|bonos|alcalde electo|joya historica)\b'
def classify(n):
    explicit=n.get('seccion','')
    if explicit in ['cultivos','midagri','fen']:return explicit,'Sección indicada expresamente en el HTML.'
    title=normal(n['titulo']); text=title+' '+normal(n['resumen'])
    if re.search(CROPS,normal(n.get('tema',''))):return 'cultivos','El HTML identifica expresamente un cultivo en su tema.'
    if 'inundaciones' in title and re.search(r'damnificados|familias afectadas',title):return 'fen','El titular prioriza afectaciones por inundaciones, con contexto sanitario.'
    if re.search(OUTSIDE,title):return 'revision','Tema laboral, sanitario, político o de ayudas: requiere revisión de pertinencia.'
    if re.search(CROPS,title):return 'cultivos','El titular identifica un cultivo como asunto principal.'
    if re.search(INSTIT,title):return 'midagri','El titular trata una entidad o intervención del sector MIDAGRI.'
    if re.search(HAZARDS,title):return 'fen','El titular trata un evento meteorológico, aviso o afectación asociada.'
    if re.search(INSTIT,text):return 'midagri','El resumen identifica una entidad del sector MIDAGRI.'
    if re.search(HAZARDS,text):return 'fen','El resumen trata una amenaza meteorológica o sus impactos.'
    if re.search(CROPS,text):return 'cultivos','El resumen identifica cultivos de seguimiento.'
    return 'revision','Sin evidencia suficiente para asignar una sección.'

class Reader(HTMLParser):
    """Admite tablas fecha/tema/resumen/[fuente]/enlace y artículos semánticos."""
    def __init__(self):
        super().__init__();self.records=[];self.row=None;self.cell=None;self.article=None;self.field=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='tr':self.row=[]
        if tag=='td':self.cell={'text':'','url':''}
        if tag=='article':self.article={'titulo':'','resumen':'','fuente':'','fecha':a.get('data-fecha',''),'seccion':a.get('data-seccion',''),'tema':a.get('data-tema',''),'url':''}
        if self.article is not None:
            if tag in ['h2','h3']:self.field='titulo'
            elif tag=='p':self.field='fuente' if 'fuente' in a.get('class','').split() else 'resumen'
            elif tag=='time':self.article['fecha']=a.get('datetime','')[:10]
        if tag=='a' and a.get('href','').startswith('https://'):
            if self.cell is not None:self.cell['url']=a['href']
            elif self.article is not None:self.article['url']=a['href']
    def handle_data(self,text):
        if self.cell is not None:self.cell['text']+=text+' '
        if self.article is not None and self.field:self.article[self.field]+=text+' '
    def handle_endtag(self,tag):
        if tag in ['h2','h3','p']:self.field=None
        if tag=='article' and self.article is not None:
            self.records.append(self.article);self.article=None
        if tag=='td' and self.cell is not None:
            if self.row is not None:self.row.append(self.cell)
            self.cell=None
        if tag=='tr' and self.row:
            r=self.row;self.row=None
            if len(r)>=4:
                dt=' '.join(r[0]['text'].split())
                if re.fullmatch(r'\d{2}/\d{2}/\d{4}',dt):
                    day,month,year=dt.split('/'); summary=r[2]['text']
                    source=r[3]['text'] if len(r)>=5 else ''
                    if not source and 'Fuente:' in summary:summary,source=summary.rsplit('Fuente:',1)
                    self.records.append(dict(fecha=f'{year}-{month}-{day}',tema=r[1]['text'],titulo=' '.join(summary.split())[:110],resumen=summary,fuente=source,url=r[-1]['url']))

def import_records(records,data):
    audit=[];pending=[]
    for raw in records:
        n={k:(' '.join(v.split()) if isinstance(v,str) else v) for k,v in raw.items()}
        n['fuente']=re.sub(r'^Fuente:\s*','',n.get('fuente','')).rstrip('.')
        try:
            date.fromisoformat(n.get('fecha',''))
            assert all(n.get(k) for k in ['titulo','resumen','fuente','url'])
            assert urlsplit(n['url']).scheme=='https' and urlsplit(n['url']).netloc
        except (ValueError,AssertionError):
            pending.append(dict(n,motivo='Fecha, título, resumen, fuente o enlace HTTPS incompleto.'));continue
        section,reason=classify(n)
        audit.append(dict(titulo=n['titulo'],url=n['url'],seccion=section,motivo=reason))
        if section=='revision':pending.append(dict(n,motivo=reason));continue
        n['tema']=n.get('tema') or ('Eventos meteorológicos' if section=='fen' else 'Actualidad agraria')
        matches=[existing for existing in data[section]['noticias'] if canonical(existing['url'])==canonical(n['url'])]
        if matches:continue
        n['clasificacion_motivo']=reason
        n['periodos']=[p['id'] for p in data[section].get('periodos',[]) if p['id'].split('_')[0]<=n['fecha']<=p['id'].split('_')[-1]]
        data[section]['noticias'].append(n)
    for key in ['cultivos','midagri','fen']:data[key]['noticias'].sort(key=lambda n:n['fecha'],reverse=True)
    return audit,pending

def main():
    args=argparse.ArgumentParser();args.add_argument('html',nargs='*');args.add_argument('--json');options=args.parse_args()
    datafile=ROOT/'datos/noticias.json'
    if not datafile.exists():datafile=ROOT/'noticias.json'
    data=json.loads(datafile.read_text(encoding='utf-8'))
    records=[]
    for p in [Path(x) for x in options.html] or list((ROOT/'entradas').glob('*.html')):
        parser=Reader();parser.feed(p.read_text(encoding='utf-8-sig'));records.extend(parser.records)
    if options.json:records.extend(json.loads(Path(options.json).read_text(encoding='utf-8')))
    audit,pending=import_records(records,data)
    datafile.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    for filename,items in [('clasificacion.json',audit),('pendientes_revision.json',pending)]:
        target=ROOT/filename
        previous=json.loads(target.read_text(encoding='utf-8')) if target.exists() else []
        merged={canonical(n.get('url','')) or n.get('titulo',''):n for n in previous}
        merged.update({canonical(n.get('url','')) or n.get('titulo',''):n for n in items})
        if filename=='pendientes_revision.json':
            approved={canonical(n['url']) for key in ['cultivos','midagri','fen'] for n in data[key]['noticias']}
            merged={k:v for k,v in merged.items() if k not in approved}
        target.write_text(json.dumps(list(merged.values()),ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'{len(records)} notas procesadas; {len(pending)} pendientes de revisión.')
if __name__=='__main__':main()
