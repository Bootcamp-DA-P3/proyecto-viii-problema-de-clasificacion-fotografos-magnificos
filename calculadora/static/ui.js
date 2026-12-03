'use strict';
const $=id=>document.getElementById(id);
const fmt=n=>new Intl.NumberFormat('es-ES',{style:'currency',currency:'EUR',maximumFractionDigits:n%1?2:0,minimumFractionDigits:n%1?2:0}).format(n);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const stages=['Paquete','Ajustes','Datos','Consentimiento','Contrato','Reserva'];
let catalog,q,step=0,id='',payState=null,seq=0,working=false;
let person={name:'',age:'',gender:'Prefiero no indicarlo',profile:'Primera sesión',email:'',notes:'',permissions:[],signature:'',accept:false};
const terms={portfolio:'Portafolio del estudio',licencia:'Licencia compartida de uso personal',terceros:'Solicitar licencia a terceros',ia:'Solicitar acuerdo para IA'};
function suggested(){const d=new Date();d.setDate(d.getDate()+7);while(![2,3,4].includes(d.getDay()))d.setDate(d.getDate()+1);return [d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-')}
const defaults=pack=>({pack,fotos:0,looks:0,estudio:0,makeup:0,deep:false,driver:false,portfolio:true,licencia:true,beach:true,date:suggested()});
let s=defaults(0),idem=crypto.randomUUID();
async function api(path,data){const r=await fetch(path,data===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});const v=await r.json();if(!r.ok)throw Error(v.error||'No se pudo completar la acción.');return v}
function error(e){$('error').textContent=e?.message||String(e||'')}
function summary(){const p=q.pack;$('chosen').textContent=p.nombre;$('total').textContent=fmt(q.total);$('meta').textContent='IVA incluido · Reserva '+fmt(q.reserve)+' · Saldo '+fmt(q.balance);$('lines').innerHTML=q.lines.map(([k,v])=>'<div class="row"><span>'+esc(k)+'</span><b>'+fmt(v)+'</b></div>').join('');const ml=q.clasificacion_ml;$('ml-result').innerHTML=ml?'<b>Clasificación ML de prueba:</b> '+esc(ml.label)+'.<small>Modelo académico entrenado con escenarios simulados. '+(ml.agrees_with_rules?'Coincide con la planificación exacta.':'Hay discrepancia; prevalece la comprobación exacta del horario.')+'</small>':'<b>Clasificación ML:</b> modelo no disponible. Ejecuta el entrenamiento documentado.';$('target').textContent=fmt(+$('budget').value);$('capbox').hidden=step>1}
async function refresh(fit=false){
 const ticket=++seq;let next={...s},value=await api('/quote',next),changes=[];
 if(fit&&$('cap').checked){
 const limit=+$('budget').value;
 for(const k of ['deep','driver','makeup','estudio','looks']){
   while(value.total>limit&&next[k]){next[k]=typeof next[k]==='boolean'?false:next[k]-1;value=await api('/quote',next);if(!changes.includes(k))changes.push(k)}
 }
 while(value.total>limit&&next.pack>0){next.pack--;if(!next.pack)next.date=suggested();value=await api('/quote',next);if(!changes.includes('pack'))changes.push('pack')}
 }
 if(ticket!==seq)return;
 if(changes.includes('pack'))catalogueView=catalog.packs[next.pack].estudio?'studio':'exterior';
 s=next;q=value;summary();const labels={deep:'edición',driver:'transporte',makeup:'maquillaje',estudio:'estudio',looks:'looks extra',fotos:'fotos extra',pack:'paquete'};
 $('capInfo').textContent=$('cap').checked&&q.total>+$('budget').value?'El mínimo con tus preferencias es '+fmt(q.total)+'. Aumenta el límite para continuar.':changes.length?'Ajustado a tu límite: '+changes.map(k=>labels[k]).join(', ')+'.':'';
 draw();changes.forEach(k=>document.querySelector(k==='pack'?'.active':'[data-key="'+k+'"]')?.closest('label,article')?.classList.add('changed'));
}
function title(t,sub){return '<h1>'+t+'</h1><p class="hint">'+sub+'</p>'}
function timeline(){return '<details><summary>Línea de tiempo · '+q.start+'–'+q.end+'</summary><ul class="timeline">'+q.events.map(([a,b,t])=>'<li><b>'+a+'–'+b+'</b>'+esc(t)+'</li>').join('')+'</ul></details>'}
let catalogueView='exterior';
function cards(){
 const groups=[['exterior','Exteriores'],['studio','Con estudio']];
 const descriptions=[
  'Retrato en exteriores, con fecha y selección de fotos propuestas por el estudio.',
  'Media jornada en exteriores para fotografiar cuatro looks.',
  'Una sesión en exteriores con más tiempo y una galería más amplia.',
  'Retrato con una hora de estudio y dos maquillajes incluidos.',
  'Dos horas de estudio y tres maquillajes para seis looks.',
  'Una jornada de ocho horas con estudio, maquillaje y ocho looks.'
 ];
 const tabs=groups.map(([key,label])=>'<button data-group="'+key+'" aria-pressed="'+(key===catalogueView)+'">'+label+'</button>').join('');
 const articles=catalog.packs.map((p,i)=>{
  if((p.estudio?'studio':'exterior')!==catalogueView)return '';
  const active=s.pack===i;
  const exclusions=['Transporte','Edición profunda'];if(!p.estudio)exclusions.unshift('Estudio','Maquillaje profesional');if(!i)exclusions.push('Elección de fecha, hora y fotos');
  return '<article class="card'+(active?' active':'')+'"><div class="card-head"><h3>'+p.nombre+'</h3>'+(active?'<span class="picked">Tu selección</span>':'')+'</div><p class="description">'+descriptions[i]+'</p><div class="price">'+fmt(p.precio)+' <small>/ sesión</small></div><div class="benefit" data-tip="Fotografías finales editadas incluidas en la entrega."><b>'+p.fotos+' fotografías</b> editadas</div><div class="benefit production" data-tip="La duración incluye los cambios de vestuario."><b>'+p.horas+' h de fotografía</b> · '+p.looks+' looks'+(p.estudio?'<small>'+p.estudio+' h de estudio · '+p.basicos+' básico(s) + '+p.fashion+' fashion</small>':'')+'</div><button class="pick" data-pack="'+i+'" aria-pressed="'+active+'">'+(active?'Seleccionado':'Elegir '+p.nombre)+'</button><details><summary>Lo que no incluye</summary><p>'+exclusions.join(' · ')+'</p></details></article>'
 }).join('');
 return '<div class="intro">'+title('Elige tu sesión fotográfica','Compara los paquetes y personaliza tu sesión en Málaga.')+'</div><div class="catalog-tools"><div class="switch" aria-label="Tipo de sesión">'+tabs+'</div><span>Precios con IVA incluido</span></div><div class="cards">'+articles+'</div>'
}
function num(k,title,max,help){return '<label data-tip="'+help+'">'+title+'<input type="number" min="0" max="'+max+'" step="1" data-key="'+k+'" value="'+s[k]+'"></label>'}
function check(k,title,help){return '<label data-tip="'+help+'"><input type="checkbox" data-key="'+k+'" '+(s[k]?'checked':'')+'> '+title+'</label>'}
function adjusts(){const p=q.pack;return title('Personaliza la sesión','Los extras se suman a lo que incluye tu paquete.')+'<div class="form"><fieldset><legend>Producción</legend>'+num('looks','Looks extra · '+fmt(p.precio/p.looks)+'/look',8,'Cada conjunto adicional suma la parte proporcional del precio del paquete.')+num('fotos','Fotos extra · 5 €/foto',50,'Fotografías editadas que se añaden a la entrega.')+num('estudio','Estudio extra · 50 €/h',p.horas-p.estudio,'Horas adicionales dentro de la jornada.')+num('makeup','Maquillajes extra · 65 €/ud.',4,'Cada cambio necesita tiempo dentro de la jornada.')+'</fieldset><fieldset><legend>Preferencias</legend>'+check('driver','Transporte · +30 €','Traslado de producción estimado para la simulación.')+check('deep','Edición profunda · +35 €/foto','Retoque manual de todas las imágenes finales.')+check('beach','Terminar en la playa','La hora final se calcula desde el atardecer en Málaga.')+check('portfolio','Modalidad con portafolio','La modalidad privada suma el 15 % del precio base en la simulación.')+check('licencia','Licencia compartida','La modalidad personalizada suma el 20 % del precio base y requiere acuerdo específico.')+'<label>Fecha '+(!s.pack?'propuesta por el estudio':'preferida')+'<input type="date" data-key="date" value="'+s.date+'" '+(!s.pack?'disabled':'')+'></label><p class="hint">Privacidad +15 % y licencia personalizada +20 % sobre el precio base. Tarifas propuestas para la prueba.</p></fieldset></div>'+timeline()+(!q.valid?'<p role="alert">Los cambios exceden el tiempo disponible. Reduce looks o maquillaje, ajusta el estudio o elige otro paquete.</p>':'')}
function field(k,t,type='text',extra=''){return '<label>'+t+'<input id="'+k+'" type="'+type+'" value="'+esc(person[k])+'" '+extra+'></label>'}
function select(k,t,opts){return '<label>'+t+'<select id="'+k+'">'+opts.map(v=>'<option '+(person[k]===v?'selected':'')+'>'+v+'</option>').join('')+'</select></label>'}
function form(){return title('Cuéntanos sobre ti','Usa datos ficticios para esta simulación individual.')+'<form class="form" id="client">'+field('name','Nombre completo','text','required minlength="2" maxlength="120"')+field('email','Correo para la reserva','email','required maxlength="254"')+field('age','Edad en años','number','required min="18" max="110"')+select('gender','Género (opcional)',['Prefiero no indicarlo','Mujer','Hombre','No binario','Otra identidad'])+select('profile','Experiencia ante la cámara',['Primera sesión','Tengo un estilo definido','Modelo profesional'])+'<label class="wide">Estilo, referencias y necesidades<textarea id="notes" maxlength="800">'+esc(person.notes)+'</textarea></label></form>'}
function consent(){return title('Revisa tus autorizaciones','Confirma cada preferencia expresamente. Puedes modificar la modalidad y su precio en Ajustes.')+'<div class="box">'+Object.entries(terms).filter(([k])=>!(k in s)||s[k]).map(([k,v])=>'<label><input type="checkbox" data-perm="'+k+'" '+(person.permissions.includes(k)?'checked':'')+'> '+v+'</label>').join('')+'<p class="hint">El portafolio comprende la web y redes del estudio. La licencia compartida permite uso personal con crédito. Terceros e IA se tramitan por separado. Aquí solo se registra el interés.</p></div>'}
function contract(){return title('Contrato de la sesión','Revisa el encargo antes de firmar la simulación.')+'<div class="box"><b>'+q.pack.nombre+' · '+fmt(q.total)+'</b><p>'+esc(catalog.contract)+'</p><p>'+esc(person.name)+' · '+q.date+' · '+q.looks+' looks · '+q.photos+' fotos</p><p>Autorizaciones: '+(person.permissions.map(k=>terms[k]).join(' · ')||'Ninguna')+'</p>'+timeline()+field('signature','Firma con tu nombre completo','text','maxlength="120"')+'<label><input id="accept" type="checkbox" '+(person.accept?'checked':'')+'> He leído y acepto este acuerdo de simulación.</label></div>'}
function booking(){let base='/r/'+id+'/';return title(payState.paid?'Reserva simulada':'Tu reserva está preparada','Referencia '+esc(id.slice(0,8).toUpperCase())+' · '+q.pack.nombre)+'<div class="box"><h3>'+ (payState.paid?'Señal registrada · '+fmt(q.reserve):'Señal pendiente · '+fmt(q.reserve))+'</h3><p>Saldo después de la señal: '+fmt(q.balance)+'.</p>'+(payState.paid?'':('<button id="pay">'+(payState.stripe?'Abrir Stripe de prueba':'Simular pago aprobado')+'</button> '+(payState.stripe?'':'<button class="secondary" id="decline">Probar pago rechazado</button>')))+'<p><a href="'+base+'pdf" target="_blank">Abrir PDF de la sesión</a> · <a href="'+base+'email" download="Reserva-Magnific.eml">Descargar correo con PDF</a></p><p class="hint">'+(payState.sent?'Correo enviado.':payState.smtp?'Envío pendiente. El correo está disponible para descargar.':'Buzón de prueba local. El correo incluye la guía, el contrato y el enlace de pago.')+'</p></div>'+timeline()}
function draw(){
 document.body.dataset.stage=step;
 $('steps').innerHTML=stages.map((v,i)=>'<button data-step="'+i+'" '+(i>=step||id?'disabled':'')+' '+(i===step?'aria-current="step"':'')+'>'+v+'</button>').join('');
 $('page').innerHTML=[cards,adjusts,form,consent,contract,booking][step]();$('back').hidden=step===0||step===5;$('next').hidden=step===5;$('next').textContent=step===4?'Firmar y crear reserva':'Continuar →';$('next').disabled=working||(!q.valid&&step===1)||($('cap').checked&&q.total>+$('budget').value&&step<2);$('capbox').hidden=step>1;
 document.querySelectorAll('#page label,#page summary,#page .card li').forEach(el=>{if(!el.dataset.tip){const label=el.textContent.trim();el.dataset.tip=({'Edad en años':'Escribe tu edad actual en años completos.','Género (opcional)':'Elige la opción con la que te identificas o reserva tu respuesta.','Lo que no incluye':'Servicios excluidos del precio base de este paquete.'})[label]|| (label.includes('look')?'Un look es un conjunto de ropa y accesorios.':label.includes('editadas')?'Imágenes seleccionadas y procesadas para la entrega.':label.includes('estudio')?'Espacio interior reservado para la sesión.':label.includes('fotografía')?'Duración de la jornada contratada.':label)}});
}
function move(i){error('');step=i;draw();$('page').scrollTop=0}
async function status(){payState=await api('/r/'+id+'/status');q=payState.quote;summary();move(5)}
async function action(fn){if(working)return;working=true;error('');try{await fn()}catch(e){error(e)}finally{working=false;if(q)draw()}}
$('next').onclick=()=>action(async()=>{
 if(step===2&&!$('client').reportValidity())return;
 if(step===3&&['portfolio','licencia'].some(k=>s[k]!==person.permissions.includes(k)))throw Error('Confirma las modalidades seleccionadas o vuelve a Ajustes para cambiarlas.');
 if(step===4){if(!person.accept||person.signature.trim().toLocaleLowerCase()!==person.name.trim().toLocaleLowerCase())throw Error('Firma con tu nombre completo y acepta el acuerdo.');
 const r=await api('/booking',{settings:s,person,idem});id=r.id;history.replaceState({},'','?reserva='+id);await status();return}move(step+1)
});
$('back').onclick=()=>move(step-1);
document.addEventListener('input',e=>{if(e.target.id in person){const k=e.target.id;person[k]=k==='age'?Number(e.target.value):k==='accept'?e.target.checked:e.target.value;idem=crypto.randomUUID()}});
document.addEventListener('change',async e=>{try{
 let k=e.target.dataset.key;
 if(k){if(!e.target.reportValidity())return;const old={...s};s[k]=e.target.type==='checkbox'?e.target.checked:k==='date'?e.target.value:Number(e.target.value);if(k in terms)person.permissions=person.permissions.filter(x=>x!==k);try{await refresh(true)}catch(err){s=old;draw();throw err}}
 if(e.target.dataset.perm){k=e.target.dataset.perm;person.permissions=person.permissions.filter(x=>x!==k);if(e.target.checked)person.permissions.push(k)}
 if(['cap','budget'].includes(e.target.id)){if(e.target.id==='budget')$('cap').checked=true;await refresh(true)}
 }catch(err){error(err)}});
$('budget').oninput=()=>{$('target').textContent=fmt(+$('budget').value)};
document.addEventListener('click',e=>{const el=e.target.closest('button');if(!el)return;
 if(el.dataset.group){catalogueView=el.dataset.group;draw();return}
 if(el.dataset.pack!==undefined){s=defaults(+el.dataset.pack);person.permissions=[];refresh(true).catch(error)}
 if(el.dataset.step!==undefined)move(+el.dataset.step);
 if(el.id==='pay'||el.id==='decline')action(async()=>{const r=await api('/r/'+id+'/pay',{result:el.id==='pay'?'approved':'declined'});if(r.url)location.assign(r.url);else await status()})
});
const glossary=[
 [/nombre completo/i,'Escribe nombre y apellidos. Usa el mismo nombre para firmar la simulación.'],
 [/correo/i,'Dirección para recibir el presupuesto, el acuerdo y el enlace de la reserva.'],
 [/edad/i,'Edad actual en años completos, sin introducir fecha de nacimiento.'],
 [/género/i,'Dato opcional para personalizar la atención durante la sesión.'],
 [/experiencia/i,'Indica si necesitas guía para posar o si ya trabajas ante la cámara.'],
 [/referencias/i,'Puedes describir el estilo, las prendas o los ajustes de accesibilidad que necesitas.'],
 [/acuerdo para IA/i,'Solicitud de información sobre usos con inteligencia artificial. Requiere acuerdo posterior.'],
 [/terceros/i,'Solicitud para licenciar imágenes a otra persona o empresa bajo condiciones específicas.'],
 [/portafolio/i,'Selección de imágenes que el estudio podría mostrar en su web o redes.'],
 [/licencia/i,'Define los usos de las imágenes autorizados entre el cliente y el fotógrafo.'],
 [/línea de tiempo/i,'Despliega el horario orientativo de vestuario, fotografía, traslados y descansos.'],
 [/fecha/i,'Día previsto para la producción, sujeto a disponibilidad del equipo.'],
 [/he leído/i,'Registra tu aceptación de las condiciones que aparecen en este documento.'],
 [/maquillaje/i,'Servicio de preparación o cambio de maquillaje para un look.'],
 [/IVA/i,'El precio mostrado ya incluye el impuesto.'],
 [/presupuesto objetivo|no superar/i,'Límite para buscar una combinación de servicios y paquete dentro del importe elegido.'],
 [/desglose/i,'Detalle del precio base y los suplementos que forman el total.']
];
let timer;function hide(){clearTimeout(timer);$('tip').hidden=true}
function tooltip(e){const el=e.target.closest('[data-tip],aside label,aside summary');if(!el)return;hide();timer=setTimeout(()=>{let r=el.getBoundingClientRect(),tip=$('tip');tip.textContent=glossary.find(([r])=>r.test(el.textContent))?.[1]||el.dataset.tip||el.textContent;tip.hidden=false;tip.style.left=Math.max(5,Math.min(innerWidth-tip.offsetWidth-8,r.left))+'px';tip.style.top=Math.max(5,Math.min(innerHeight-tip.offsetHeight-8,r.bottom+4))+'px'},2000)}
document.addEventListener('mouseover',tooltip);document.addEventListener('mouseout',hide);document.addEventListener('focusin',tooltip);document.addEventListener('focusout',hide);
(async()=>{catalog=await api('/catalogo');const params=new URLSearchParams(location.search);id=params.get('reserva')||'';if(id){if(params.has('retorno'))await api('/r/'+id+'/confirm',{});await status()}else await refresh()})().catch(error);
