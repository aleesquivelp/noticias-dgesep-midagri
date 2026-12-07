/* Filtros inclusivos por fecha, búsqueda sin tildes y PDF del resultado visible. */
document.addEventListener('DOMContentLoaded', () => {
  const payload = document.getElementById('datos-reporte');
  if (!payload) return;
  const config = JSON.parse(payload.textContent);
  const records = config.noticias;
  const start = document.getElementById('desde');
  const end = document.getElementById('hasta');
  const search = document.getElementById('buscar');
  const download = document.getElementById('descargar-filtrado');
  const status = document.getElementById('cantidad');
  const error = document.getElementById('error-filtro');
  const empty = document.getElementById('sin-resultados');
  const cards = [...document.querySelectorAll('.noticia')];
  const clean = text => text.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const todayParts = new Intl.DateTimeFormat('en-CA', {timeZone: 'America/Lima', year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date());
  const part = name => todayParts.find(p=>p.type===name).value;
  const today = `${part('year')}-${part('month')}-${part('day')}`;
  const oldest = records.length ? records.map(n=>n.fecha).sort()[0] : today;
  for (const input of [start,end]) { input.min=oldest; input.max=today; }
  start.value=oldest;end.value=today;
  let selected=[];
  const displayDate = iso => iso.split('-').reverse().join('/');
  function apply() {
    const valid = start.value && end.value && start.value<=end.value && start.value>=oldest && end.value<=today;
    error.textContent=valid?'':`Elige un rango válido entre ${displayDate(oldest)} y ${displayDate(today)}. La fecha de inicio no puede superar la fecha de fin.`;
    const words=clean(search.value.trim()).split(/\s+/).filter(Boolean);
    selected=[];
    records.forEach((note,index)=>{
      const text=clean([note.titulo,note.resumen,note.tema,note.fuente].join(' '));
      const match=valid && note.fecha>=start.value && note.fecha<=end.value && words.every(word=>text.includes(word));
      cards[index].hidden=!match;
      if(match)selected.push(note);
    });
    status.textContent=`${selected.length} ${selected.length===1?'noticia encontrada':'noticias encontradas'}${valid?' · '+displayDate(start.value)+' al '+displayDate(end.value):''}`;
    empty.hidden=!valid || selected.length>0;
    download.disabled=!valid || selected.length===0;
  }
  [start,end].forEach(input=>input.addEventListener('change',apply));
  search.addEventListener('input',apply);
  document.getElementById('restablecer').addEventListener('click',()=>{start.value=oldest;end.value=today;search.value='';apply();});
  download.addEventListener('click',()=>{
    if(!selected.length)return;
    if(!window.jspdf?.jsPDF){error.textContent='No se pudo cargar el generador PDF. Recarga la página e inténtalo nuevamente.';return;}
    download.disabled=true;
    try {
      const doc=new window.jspdf.jsPDF({orientation:'landscape',unit:'mm',format:'a4'});
      doc.setProperties({title:'Reporte institucional de noticias - '+config.titulo,author:'DGESEP-DEIA',subject:`${start.value} al ${end.value}`});
      const fix=text=>String(text).replace(/℃/g,'°C').replace(/[\u2011\u2013\u2014\u2212]/g,'-').replace(/\u2026/g,'...').replace(/[\u{1F300}-\u{1FAFF}]/gu,'');
      const header=()=>{
        doc.setTextColor(23,63,53);doc.setFont('helvetica','bold');doc.setFontSize(17);
        doc.text('Reporte institucional de noticias',14,17);
        doc.addImage(config.logo,'PNG',218,10,65,15.65);
        doc.setFontSize(11);doc.text(fix(config.titulo),14,25);
        doc.setFont('helvetica','normal');doc.setFontSize(9);
        doc.text(`Periodo: ${displayDate(start.value)} al ${displayDate(end.value)} · ${selected.length} noticias`,14,32);
        if(search.value.trim())doc.text('Palabras clave: '+fix(search.value.trim()).slice(0,110),14,38);
        doc.setDrawColor(201,168,105);doc.line(14,41,283,41);
      };
      doc.autoTable({
        startY:45, margin:{top:45,bottom:17,left:14,right:14},
        head:[['Fecha','Título de la noticia','Resumen de la noticia','Link']],
        body:selected.map(n=>[displayDate(n.fecha),fix(n.titulo),fix(n.resumen)+'\n\nFuente: '+fix(n.fuente).replace(/\.$/,'')+'.','']),
        theme:'grid',showHead:'everyPage',rowPageBreak:'avoid',
        styles:{font:'helvetica',fontSize:9,cellPadding:3,lineColor:[218,228,221],lineWidth:0.15,textColor:[38,60,54],valign:'top',overflow:'linebreak'},
        headStyles:{fillColor:[23,63,53],textColor:255,fontStyle:'bold',halign:'left'},
        alternateRowStyles:{fillColor:[241,246,242]},
        columnStyles:{0:{cellWidth:23},1:{cellWidth:67},2:{cellWidth:153,halign:'justify'},3:{cellWidth:26}},
        willDrawPage:header,
        didDrawCell: cell=>{
          if(cell.section==='body' && cell.column.index===3){
            doc.setFontSize(9);doc.setTextColor(23,63,53);
            doc.textWithLink('Leer nota',cell.cell.x+3,cell.cell.y+6,{url:selected[cell.row.index].url});
          }
        }
      });
      const pages=doc.getNumberOfPages();
      for(let page=1;page<=pages;page++){
        doc.setPage(page);doc.setFontSize(8);doc.setTextColor(87,113,106);doc.setFont('helvetica','normal');
        doc.text('Elaborado por DGESEP-DEIA',14,201);
        doc.text(`Página ${page} de ${pages}`,283,201,{align:'right'});
      }
      doc.save(`Reporte_institucional_${config.seccion}_${start.value}_al_${end.value}.pdf`);
    } catch(err) {error.textContent='No se pudo generar el PDF. Recarga la página e inténtalo nuevamente.';}
    finally {apply();}
  });
  apply();
});

