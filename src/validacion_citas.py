"""Compruebo anclas literales y distancias; no certifico automáticamente la semántica contractual."""
from copy import deepcopy
import re
import unicodedata
from generacion import SCHEMA, ProviderFailure, validate_answer

POLICY='''
Respondo a una consulta de distancias de asistencia. Separo vehículo, personas, modalidad y cada prestación con un umbral diferente.
Redacto afirmaciones breves: una regla territorial o de distancia por afirmación, con sus excepciones, sin listar importes o servicios ajenos a la pregunta.
Si una regla remite a artículos, conservo literalmente sus números y el alcance de la remisión. No traslado el ámbito de una definición de asegurado a otra prestación.
Distingo la regla general de kilometraje del requisito específico de robo, alojamiento, transporte, reparación o envío de recambios. No equiparo 'a partir de' con 'más de'.
Cada afirmación incluye apoyos: identificador de evidencia y una cita literal breve de la cláusula que respalda esa regla y sus condiciones.
No uso una cita que solo contenga el número o la palabra buscada; necesito la relación entre prestación, sujeto y umbral.
Si un supuesto requiere combinar regla y excepción en páginas distintas, cito ambas, sin introducir una excepción que ninguna fuente formule.
Para clasificar una remisión como asistencia al vehículo o a personas verifico el encabezado del artículo, no solo la definición de asegurado.
Si me preguntan desde qué kilómetro empieza la cobertura, explico umbrales mínimos de activación; no los confundo con radios máximos de remolque o distancias al taller.
No enumero importes, días ni listas de averías salvo que sean necesarios para explicar un umbral solicitado. Distingo todas las modalidades presentes, sin responder solo con la más amplia.
La cita debe existir en la evidencia suministrada. No corrijo, completo ni invento texto del documento. Mantengo abstención ante una prima o contratación individual desconocida.
'''

QUOTED_SCHEMA=deepcopy(SCHEMA)
claim=QUOTED_SCHEMA['properties']['afirmaciones']['items']
claim['properties']['apoyos']={'type':'array','items':{'type':'object','properties':{
    'evidencia':{'type':'string'},'cita_literal':{'type':'string'}},
    'required':['evidencia','cita_literal'],'additionalProperties':False}}
claim['required'].append('apoyos')


def normalize(text):
    text=''.join(c for c in unicodedata.normalize('NFKD',text.casefold()) if not unicodedata.combining(c))
    text=text.translate(str.maketrans({'–':'-','—':'-','−':'-','“':'\"','”':'\"','’':"'"}))
    return ' '.join(text.split())


def distances(text):
    text=normalize(text)
    units='cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciseis diecisiete dieciocho diecinueve veinte veintiuno veintidos veintitres veinticuatro veinticinco veintiseis veintisiete veintiocho veintinueve'.split()
    numbers={word:str(i) for i,word in enumerate(units)}
    for value,word in [(30,'treinta'),(40,'cuarenta'),(50,'cincuenta'),(60,'sesenta'),(70,'setenta'),(80,'ochenta'),(90,'noventa')]:
        numbers[word]=str(value)
        for i in range(1,10):numbers[word+' y '+units[i]]=str(value+i)
    numbers.update(cien='100',ciento='100')
    unit=r'(?:km\.?|kilometros?)'
    words='|'.join(re.escape(x) for x in sorted(numbers,key=len,reverse=True))
    number=rf'(?:\d+(?:[.,]\d+)?|{words})'
    found=[]
    for pat in [rf'\b{unit}\s+({number})\b',rf'\b({number})\s*{unit}\b']:
        found += re.findall(pat,text)
    # En una misma regla, una distancia entre paréntesis puede heredar la unidad: 25 km (15 en islas).
    if found:
        found+=re.findall(r'\(\s*(\d+(?:[.,]\d+)?)\s+(?:en|para)\b[^)]{0,100}\)',text)
    return {numbers.get(x,x.replace(',','.')) for x in found}


def validate_quoted(answer,evidence):
    if not isinstance(answer,dict):raise ProviderFailure("estructura_invalida")
    stripped=dict(answer)
    if isinstance(answer,dict) and isinstance(answer.get('afirmaciones'),list):
        stripped['afirmaciones']=[{k:c[k] for k in ['texto','evidencias'] if k in c} for c in answer['afirmaciones'] if isinstance(c,dict)]
    validate_answer(stripped,set(evidence))
    if len(stripped['afirmaciones'])!=len(answer['afirmaciones']):raise ProviderFailure('afirmacion_invalida')
    for claim in answer['afirmaciones']:
        if set(claim)!={'texto','evidencias','apoyos'} or not isinstance(claim['apoyos'],list) or not claim['apoyos']:
            raise ProviderFailure('apoyos_ausentes')
        supported=set();quotes=[]
        for support in claim['apoyos']:
            if not isinstance(support,dict) or set(support)!={'evidencia','cita_literal'}:raise ProviderFailure('apoyo_invalido')
            key=support['evidencia'];quote=support['cita_literal']
            if key not in evidence or not isinstance(quote,str) or not 20<=len(quote)<=650:
                raise ProviderFailure('ancla_invalida')
            fragments=re.split(r'\[(?:\.\.\.|…)\]',normalize(quote))
            source=normalize(evidence[key]);cursor=0
            for fragment in fragments:
                fragment=fragment.strip()
                if len(fragment)<20:raise ProviderFailure('ancla_no_literal')
                position=source.find(fragment,cursor)
                if position<0:raise ProviderFailure('ancla_no_literal')
                cursor=position+len(fragment)
            supported.add(key);quotes.append(quote)
        if supported!=set(claim['evidencias']):raise ProviderFailure('cita_sin_ancla')
        if not distances(claim['texto'])<=distances(' '.join(evidence[key] for key in supported)):
            raise ProviderFailure('distancia_sin_ancla')
    return answer

def minimum_distances(evidence):
    """Detecto candidatos mínimos por lenguaje, sin confundir radios máximos con acceso."""
    found=set()
    unit=r'(?:km\.?|kilometros?)'
    number=r'(?:\d+(?:[.,]\d+)?|[a-z]+(?: y [a-z]+)?)'
    mention=rf'(?:\b{unit}\s+{number}\b|\b{number}\s*{unit}\b)'
    prefix=r'(?:desde|a partir|mas(?: alla)? de|mayor a|superior a|y de)(?:\s+(?:el|de|del|una|distancia|domicilio|habitual|declarado|en|poliza|a|los|partir|asegurado)){0,10}\s*\(?$'
    for raw in evidence:
        text=normalize(raw)
        matches=[m for pat in [rf'\b{unit}\s+{number}\b',rf'\b{number}\s*{unit}\b'] for m in re.finditer(pat,text)]
        for match in matches:
            before=text[max(0,match.start()-120):match.start()]
            trigger=re.search(prefix,before)
            if not trigger:continue
            # «No esté a una distancia superior a» expresa un máximo, no un mínimo.
            if re.search(r'\bno\b[^.;]{0,80}(?:superior|mayor) a\s*$',before):continue
            phrase=match.group()
            tail=text[match.end():match.end()+110]
            parent=re.search(r'\(\s*\d+(?:[.,]\d+)?\s*(?:(?:km\.?|kilometros?)\s*)?(?:en|para)\b[^)]{0,80}\)',tail)
            if parent:phrase+=parent.group()
            found.update(distances(phrase))
    return found


def resolve_anchors(answer,evidence):
    """Reasocio solo coincidencias literales, incluido un salto entre páginas contiguas."""
    changes=[]
    if not isinstance(answer,dict):return answer,changes
    by_id={e['id']:e for e in evidence}
    for claim in answer.get('afirmaciones',[]):
        if not isinstance(claim,dict) or not isinstance(claim.get('apoyos'),list):continue
        resolved=[];before_changes=len(changes)
        for support in claim['apoyos']:
            if not isinstance(support,dict) or not isinstance(support.get('cita_literal'),str):
                resolved.append(support);continue
            key=support.get('evidencia');quote=normalize(support['cita_literal'])
            if key in by_id and quote in normalize(by_id[key]['text']):
                resolved.append(support);continue
            # Primero busco la misma cita completa en otra evidencia del mismo producto recuperado.
            matches=[e for e in evidence if quote in normalize(e['text'])]
            if len(matches)==1:
                resolved.append(dict(support,evidencia=matches[0]['id']))
                changes.append({'de':key,'a':[matches[0]['id']],'tipo':'coincidencia_literal_unica'})
                continue
            split=None;words=quote.split()
            for left in evidence:
                for right in evidence:
                    if left['document_id']!=right['document_id'] or right.get('page_pdf')!=left.get('page_pdf',0)+1:continue
                    ltext,rtext=normalize(left['text']),normalize(right['text'])
                    for cut in range(6,len(words)-5):
                        a,b=' '.join(words[:cut]),' '.join(words[cut:])
                        start=ltext.find(a);end=rtext.find(b)
                        if start>=0 and end>=0 and start+len(a)>=len(ltext)-350 and end<=350:
                            split=[{'evidencia':left['id'],'cita_literal':a},{'evidencia':right['id'],'cita_literal':b}]
                            break
                    if split:break
                if split:break
            if split:
                resolved.extend(split);changes.append({'de':key,'a':[p['evidencia'] for p in split],'tipo':'literal_dividida_entre_paginas_contiguas'})
            else:resolved.append(support)
        claim['apoyos']=resolved
        # No añado fuentes ajenas al contexto ni acepto citas inventadas.
        if all(isinstance(a,dict) and 'evidencia' in a for a in resolved):
            expected=list(dict.fromkeys(a['evidencia'] for a in resolved))
            if set(claim.get('evidencias',[]))!=set(expected):
                changes.append({'de':claim.get('evidencias',[]),'a':expected,'tipo':'conservo_solo_identificadores_con_apoyo_literal'})
            claim['evidencias']=expected
    return answer,changes
