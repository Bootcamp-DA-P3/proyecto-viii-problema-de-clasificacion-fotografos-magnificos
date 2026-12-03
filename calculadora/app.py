"""Servidor local de simulación de reservas Magnific."""
import io, json, os, re, secrets, smtplib, sqlite3, ssl, sys, uuid
from contextlib import closing
from datetime import datetime, timezone
from email.message import EmailMessage
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from motor import ROOT, CAT, FLAGS, TERMS, GUIDE, CONTRACT, quote

PROJECT_ROOT = ROOT.parent
sys.path.insert(0, str(PROJECT_ROOT))
try:
    import joblib
    from ml.viabilidad import FEATURES, LABELS, MODEL_PATH, features_from_quote
    CLASSIFIER = joblib.load(MODEL_PATH) if MODEL_PATH.exists() else None
except (ImportError, OSError, ValueError):
    CLASSIFIER = None

DATA=Path(os.getenv('MAGNIFIC_DATA',ROOT/'datos'))
DATA.mkdir(exist_ok=True)
PORT=int(os.getenv('PORT','8765'))
BASE=os.getenv('PUBLIC_BASE_URL',f'http://127.0.0.1:{PORT}').rstrip('/')
APIKEY=os.getenv('STRIPE_TEST_KEY','')
if APIKEY and not APIKEY.startswith('sk_test_'): raise SystemExit('Utiliza una clave Stripe de prueba.')
def connect():
    db=sqlite3.connect(DATA/'reservas.db',timeout=15)
    db.row_factory=sqlite3.Row
    return db
with closing(connect()) as db:
    db.execute('CREATE TABLE IF NOT EXISTS booking (id TEXT PRIMARY KEY, idem TEXT UNIQUE, payload TEXT, created TEXT, paid INTEGER DEFAULT 0, stripe TEXT, sent INTEGER DEFAULT 0)')
    db.commit()
def money(n):return f'{n:,.2f}'.replace(',','X').replace('.',',').replace('X','.')+' €'
def classify(settings, result):
    if CLASSIFIER is None:return None
    row=features_from_quote(settings,result)
    class_id=int(CLASSIFIER.predict(row)[0])
    return {
        'label':next(label for label,value in LABELS.items() if value==class_id),
        'agrees_with_rules':(class_id==int(result['valid'])),
    }
def validate(p):
    q=quote(p['settings']); person=p['person']
    for key in ('name','email','signature','profile','gender','notes'):
        if not isinstance(person.get(key),str) or len(person[key])>800: raise ValueError('Revisa '+key)
    if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',person['email']) or len(person['email'])>254: raise ValueError('Correo no válido')
    if not (2<=len(person['name'].strip())<=120 and person['name'].strip().casefold()==person['signature'].strip().casefold()):raise ValueError('Firma con tu nombre completo.')
    if type(person.get('age')) is not int or not 18<=person['age']<=110:raise ValueError('Simulación individual para mayores de edad.')
    if not q['valid'] or person.get('accept') is not True: raise ValueError('Revisa el horario y acepta el contrato de prueba.')
    if p['settings']['date']<datetime.now().date().isoformat(): raise ValueError('Selecciona una fecha futura.')
    if not person.get('profile') or not isinstance(person.get('permissions'),list) or any(v not in ('portfolio','licencia','terceros','ia') for v in person['permissions']): raise ValueError('Revisa las autorizaciones.')
    if p['settings']['portfolio']!=('portfolio' in person['permissions']) or p['settings']['licencia']!=('licencia' in person['permissions']): raise ValueError('Confirma la modalidad elegida o vuelve a los ajustes.')
    return q
def pdf(row):
    p=json.loads(row['payload']);q=quote(p['settings']);c=p['person']
    buf=io.BytesIO(); doc=SimpleDocTemplate(buf,title='Experiencia Magnific · Presupuesto y acuerdo',author='Fotógrafos Magníficos',pagesize=(210*mm,297*mm),topMargin=26*mm,bottomMargin=22*mm)
    styles=getSampleStyleSheet();story=[]
    def para(t,style='BodyText'):story.append(Paragraph(escape(str(t)),styles[style]))
    def table(rows):
        t=Table(rows,colWidths=[108*mm,48*mm]);t.setStyle(TableStyle([('ROWBACKGROUNDS',(0,0),(-1,-1),[colors.HexColor('#f3f1ed'),colors.white]),('ALIGN',(1,0),(1,-1),'RIGHT'),('PADDING',(0,0),(-1,-1),6)]));story.append(t)
    para(q['pack']['nombre']+' · Presupuesto','Title');para(c['name']+'  /  '+q['date']+'  /  Málaga');para('Referencia '+row['id'][:8].upper()+' · '+TERMS)
    para('Tu sesión','Heading2');para(f"{q['pack']['horas']} horas · {q['looks']} looks · {q['photos']} fotografías · {q['studio']} h de estudio · {q['makeups']} maquillajes.")
    table([(k,money(v)) for k,v in q['lines']]+[('Total con IVA',money(q['total'])),('Señal '+('simulada' if row['paid'] else 'pendiente'),money(q['reserve'])),('Saldo tras la señal',money(q['balance']))])
    para('Guía de la sesión','Heading2')
    for title,body in GUIDE:para(title,'Heading3');para(body)
    story.append(PageBreak());para('Guion de producción','Title');para('Horario orientativo de Málaga. La playa cierra la jornada al atardecer cuando está seleccionada.')
    for a,b,label in q['events']:para(f'{a} – {b}   {label}')
    story.append(PageBreak());para('Acuerdo de simulación','Title');para(CONTRACT)
    para('Cuestionario','Heading2');para(f"{c['email']} · {c['age']} años · {c['gender']} · {c['profile']}");para(c['notes'] or 'Sin observaciones.')
    para('Preferencias y autorizaciones','Heading2')
    for key,label in {**FLAGS,'terceros':'Solicitar licencia a terceros','ia':'Solicitar acuerdo para IA'}.items():para(label+' · '+('Sí' if key in c['permissions'] else 'No'))
    para('Aceptación registrada','Heading2');para(c['signature']+' · '+row['created']+' UTC · '+TERMS)
    para('Datos de prueba. Firma nominal y preferencias registradas para esta simulación. Las licencias específicas y la fecha requieren confirmación del estudio.')
    def frame(canvas,doc):
        canvas.setFillColor(colors.HexColor('#380908'));canvas.rect(0,277*mm,210*mm,20*mm,fill=1,stroke=0);canvas.setFillColor(colors.white);canvas.setFont('Helvetica-Bold',14);canvas.drawString(22*mm,284*mm,'REVOLUTION   /   MAGNIFIC');canvas.setFillColor(colors.HexColor('#171717'));canvas.setFont('Helvetica',9);canvas.drawString(22*mm,12*mm,'FOTÓGRAFOS MAGNÍFICOS   ·   SIMULACIÓN');canvas.drawRightString(187*mm,12*mm,str(doc.page))
    doc.build(story,onFirstPage=frame,onLaterPages=frame);return buf.getvalue()
def email_copy(r):
    p=json.loads(r['payload']);q=quote(p['settings']);msg=EmailMessage()
    msg['From']=os.getenv('SMTP_FROM','estudio@example.invalid');msg['To']=p['person']['email'];msg['Subject']='Tu sesión '+q['pack']['nombre']+' · Magnific | Simulación'
    msg.set_content(f"Hola, {p['person']['name']}.\n\nAdjuntamos tu presupuesto, guía, horario y acuerdo. Total {money(q['total'])}. Señal {money(q['reserve'])}.\n\nConsulta tu reserva y simula el pago aquí:\n{BASE}/?reserva={r['id']}\n\nFotógrafos Magníficos · Málaga")
    msg.add_attachment(pdf(r),maintype='application',subtype='pdf',filename='Experiencia-Magnific.pdf');return msg
def send_mail(r):
    if not os.getenv('SMTP_HOST'): return
    with smtplib.SMTP_SSL(os.environ['SMTP_HOST'],int(os.getenv('SMTP_PORT','465')),context=ssl.create_default_context(),timeout=10) as server:
        server.login(os.environ['SMTP_USER'],os.environ['SMTP_PASSWORD']);server.send_message(email_copy(r))
def stripe(path,fields=None,idem=None):
    headers={'Authorization':'Bearer '+APIKEY}
    if idem:headers['Idempotency-Key']=idem
    with urlopen(Request('https://api.stripe.com/v1/checkout/sessions'+path,data=urlencode(fields).encode() if fields else None,headers=headers),timeout=12) as resp:return json.load(resp)
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*_):pass
    def reply(self,body,kind='application/json',code=200):
        if kind=='application/json':body=json.dumps(body,ensure_ascii=False).encode()
        self.send_response(code);self.send_header('Content-Type',kind);self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
    def serve(self):
        path=urlsplit(self.path).path;post=self.command=='POST'
        if post:
            size=int(self.headers.get('Content-Length',0))
            if size>24000 or self.headers.get_content_type()!='application/json':return self.reply({'error':'Formato no válido'},code=400)
            data=json.loads(self.rfile.read(size))
        if not post and path in ('/','/site.css','/ui.js','/marca.png','/retrato.jpg'):
            f=ROOT/'static'/('index.html' if path=='/' else path[1:]);return self.reply(f.read_bytes(),{'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css','.png':'image/png','.jpg':'image/jpeg'}[f.suffix])
        if path=='/catalogo' and not post:return self.reply(dict(packs=CAT,contract=CONTRACT,guide=GUIDE,terms=TERMS))
        if path=='/quote' and post:
            result=quote(data)
            result['clasificacion_ml']=classify(data,result)
            return self.reply(result)
        with closing(connect()) as db:
            if path=='/booking' and post:
                validate(data); idem=str(uuid.UUID(data['idem'])); payload=json.dumps(data,sort_keys=True)
                db.execute('INSERT OR IGNORE INTO booking(id,idem,payload,created) VALUES(?,?,?,?)',(secrets.token_urlsafe(32),idem,payload,datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')));db.commit()
                r=db.execute('SELECT * FROM booking WHERE idem=?',(idem,)).fetchone()
                if r['payload']!=payload:raise ValueError('Solicitud modificada. Reabre la confirmación.')
                if os.getenv('SMTP_HOST') and not r['sent']:
                    db.execute('BEGIN IMMEDIATE')
                    try:
                        if not db.execute('SELECT sent FROM booking WHERE id=?',(r['id'],)).fetchone()[0]:
                            send_mail(r);db.execute('UPDATE booking SET sent=1 WHERE id=?',(r['id'],))
                        db.commit()
                    except (OSError,smtplib.SMTPException,KeyError):db.rollback()
                return self.reply({'id':r['id']})
            match=re.fullmatch(r'/r/([\w-]{43})/(status|pdf|email|pay|confirm)',path)
            if not match:return self.reply({'error':'Página desconocida'},code=404)
            ident,action=match.groups();r=db.execute('SELECT * FROM booking WHERE id=?',(ident,)).fetchone()
            if not r:return self.reply({'error':'Reserva desconocida'},code=404)
            q=quote(json.loads(r['payload'])['settings'])
            if not post and action=='pdf':return self.reply(pdf(r),'application/pdf')
            if not post and action=='email':return self.reply(email_copy(r).as_bytes(),'message/rfc822')
            if not post and action=='status':return self.reply(dict(quote=q,paid=bool(r['paid']),sent=bool(r['sent']),smtp=bool(os.getenv('SMTP_HOST')),stripe=bool(APIKEY)))
            if post and action=='pay' and not r['paid']:
                if APIKEY:
                    url=BASE+'/?reserva='+ident
                    fields={'mode':'payment','success_url':url+'&retorno=1','cancel_url':url,'client_reference_id':ident,'line_items[0][quantity]':1,'line_items[0][price_data][currency]':'eur','line_items[0][price_data][unit_amount]':q['reserve']*100,'line_items[0][price_data][product_data][name]':'Reserva Magnific · '+q['pack']['nombre']}
                    session=stripe('',fields,ident);db.execute('UPDATE booking SET stripe=? WHERE id=?',(session['id'],ident));db.commit();return self.reply({'url':session['url']})
                if data.get('result')=='declined':return self.reply({'error':'Pago de prueba rechazado. Puedes volver a intentarlo.'},code=402)
                if data.get('result')!='approved':raise ValueError('Selecciona un resultado.')
                db.execute('UPDATE booking SET paid=1 WHERE id=?',(ident,));db.commit()
            elif post and action=='confirm' and APIKEY and r['stripe']:
                session=stripe('/'+r['stripe'])
                if session['payment_status']=='paid' and session['amount_total']==q['reserve']*100 and session['currency']=='eur' and session['client_reference_id']==ident:
                    db.execute('UPDATE booking SET paid=1 WHERE id=?',(ident,));db.commit()
            elif not(post and action=='pay' and r['paid']):return self.reply({'error':'Acción desconocida'},code=404)
            return self.reply({'ok':True})
    def dispatch(self):
        try:self.serve()
        except (ValueError,TypeError,KeyError,OverflowError) as e:self.reply({'error':str(e)},code=400)
        except OSError:self.reply({'error':'Servicio temporalmente inaccesible. Vuelve a intentarlo.'},code=503)
    do_GET=do_POST=dispatch
if __name__=='__main__':
    print(f'Magnific · {BASE}',flush=True);ThreadingHTTPServer(('127.0.0.1',PORT),Handler).serve_forever()
