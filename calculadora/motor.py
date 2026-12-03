import json
import math
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CAT = json.loads((ROOT / 'catalogo.json').read_text())
TERMS = 'Simulación v1 · 24.11.2026'
GUIDE = [
 ('Antes de la sesión', 'Prepara cada conjunto con su calzado y accesorios. Trae agua, un espejo pequeño y una prenda de abrigo para el último exterior. Comparte tus referencias y necesidades de accesibilidad antes de confirmar el punto de encuentro.'),
 ('Durante la sesión', 'Revisaremos vestuario y referencias juntos. El fotógrafo te guiará en las poses, con tiempo para cambiarte en privado. Puedes pedir una pausa o descartar una pose. Si hay maquillaje, se comienza con el más sencillo. Los traslados entre localizaciones cuentan dentro de la jornada.'),
 ('Después', 'Recibirás una galería privada. Essential incluye la selección del fotógrafo. En los demás paquetes podrás indicar tus favoritas. La entrega básica se estima en 14 días desde la selección. Para retoque profundo se proponen 20 días hábiles.'),
 ('Fecha y cambios', 'La fecha y las localizaciones son una propuesta pendiente de disponibilidad. En caso de lluvia o cambios de equipo, el estudio propondrá otra fecha antes de confirmar cualquier gasto adicional.')
]
CONTRACT = 'El encargo comprende el paquete, cantidades, horario orientativo, servicios e importes desglosados en este documento. La señal se descuenta del total. El saldo se abonaría según lo acordado en la confirmación definitiva. La sesión de prueba no bloquea agenda. El cliente recibe una licencia personal para las fotografías entregadas, con crédito al fotógrafo en redes. Cualquier explotación por terceros, uso en IA o cesión exclusiva requiere un acuerdo específico que identifique obras, medios, territorio, duración y precio. La autoría corresponde al fotógrafo.'
FLAGS = {'portfolio':'Portafolio del estudio','licencia':'Licencia compartida de uso personal'}
def integer(data,key,low,high):
    val=data.get(key)
    if type(val) is not int or not low<=val<=high: raise ValueError('Revisa el campo '+key)
    return val

def clock(m): return f'{m//60:02d}:{m%60:02d}'

def sunset(d):
    n=d.timetuple().tm_yday
    g=2*math.pi/365*(n-.5)
    eq=229.18*(.000075+.001868*math.cos(g)-.032077*math.sin(g)-.014615*math.cos(2*g)-.040849*math.sin(2*g))
    dec=.006918-.399912*math.cos(g)+.070257*math.sin(g)-.006758*math.cos(2*g)+.000907*math.sin(2*g)-.002697*math.cos(3*g)+.00148*math.sin(3*g)
    lat=math.radians(36.7202)
    angle=math.acos(math.cos(math.radians(90.833))/(math.cos(lat)*math.cos(dec))-math.tan(lat)*math.tan(dec))
    last_sunday=lambda m: date(d.year,m,31)-timedelta(days=(date(d.year,m,31).weekday()+1)%7)
    offset=120 if last_sunday(3)<=d<last_sunday(10) else 60
    return round(720+4*(4.4203+math.degrees(angle))-eq+offset)

def quote(s):
    idx=integer(s,'pack',0,len(CAT)-1)
    p=CAT[idx]
    for k in ('portfolio','licencia','beach','deep','driver'):
        if type(s.get(k)) is not bool: raise ValueError('Revisa '+k)
    d=date.fromisoformat(s['date'])
    if idx==0 and d.weekday() not in (1,2,3): raise ValueError('Essential se propone de martes a jueves.')
    looks=integer(s,'looks',0,8); fotos=integer(s,'fotos',0,50)
    estudio=integer(s,'estudio',0,p['horas']-p['estudio'])
    makeup=integer(s,'makeup',0,4)
    price=p['precio']
    lines=[(p['nombre'],price),('Looks adicionales',round(price*looks/p['looks']+1e-8,2)),('Fotos adicionales',5*fotos),('Estudio adicional',50*estudio),('Maquillajes adicionales',65*makeup),('Transporte',30*int(s['driver'])),('Edición profunda',35*(p['fotos']+fotos)*int(s['deep'])),('Modalidad privada',round(price*.15,2)*int(not s['portfolio'])),('Licencia personalizada pendiente de acuerdo',round(price*.20,2)*int(not s['licencia']))]
    lines=[(k,v) for k,v in lines if v]; total=round(sum(v for _,v in lines),2)
    start=(sunset(d)-60*p['horas']) if s['beach'] else 600
    end=start+60*p['horas']
    blocks=[]
    for a,b,label in [(780,840,'Almuerzo'),(990,1020,'Merienda')]:
        if start<a<end and (label!='Almuerzo' or start<720): blocks.append((a,min(b,end),label))
    count=p['looks']+looks; studio=p['estudio']+estudio
    agenda=[('Recepción y vestuario',10)]
    # Primer maquillaje antes de iniciar. Los cambios posteriores ocupan la jornada.
    changes=max(0,p['basicos']+p['fashion']+makeup-1)
    transfer=20 if s['beach'] and (studio or count>1) else 0
    available=end-start-sum(b-a for a,b,_ in blocks)-10-(count-1)*10-changes*20-transfer
    valid=available>=count*10 and changes<count and (not s['beach'] or studio<p['horas'])
    for i in range(count):
        if i: agenda.append(('Cambio de vestuario',10))
        if i and i<=changes: agenda.append(('Cambio de maquillaje',20))
        if i==count-1 and transfer: agenda.append(('Traslado al último exterior',transfer))
        venue='playa' if s['beach'] and i==count-1 else ('estudio' if studio and i<max(1,round(count*studio/p['horas'])) else 'exterior')
        agenda.append((f'Fotografía · look {i+1} · {venue}',max(0,available//count+(i<available%count))))
    t=start; events=[]
    if p['basicos']+p['fashion']+makeup: events.append((clock(start-40),clock(start),'Preparación y primer maquillaje'))
    for name,mins in agenda:
        while mins>0:
            pause=next(((a,b,l) for a,b,l in blocks if a==t),None)
            if pause:
                events.append((clock(t),clock(pause[1]),pause[2]));t=pause[1];continue
            length=min([mins]+[a-t for a,b,l in blocks if a>t])
            events.append((clock(t),clock(t+length),name));t+=length;mins-=length
    return dict(pack=p,lines=lines,total=total,reserve=p['reserva'],balance=round(total-p['reserva'],2),events=events,valid=valid,start=clock(start),end=clock(end),date=d.isoformat(),photos=p['fotos']+fotos,looks=count,studio=studio,makeups=p['basicos']+p['fashion']+makeup)
