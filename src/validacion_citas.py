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
        if not distances(claim['texto'])<=distances(' '.join(quotes)):
            raise ProviderFailure('distancia_sin_ancla')
    return answer
