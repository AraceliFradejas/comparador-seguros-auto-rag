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
    return ' '.join(text.split())


def distances(text):
    text=normalize(text)
    numbers={'cero':'0','quince':'15','veinticinco':'25','diez':'10','cien':'100'}
    unit=r'(?:km\.?|kilometros?)'
    number=r'(?:\d+(?:[.,]\d+)?|cero|quince|veinticinco|diez|cien)'
    found=[]
    for pat in [rf'\b{unit}\s+({number})\b',rf'\b({number})\s*{unit}\b']:
        found += re.findall(pat,text)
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
            if normalize(quote) not in normalize(evidence[key]):raise ProviderFailure('ancla_no_literal')
            supported.add(key);quotes.append(quote)
        if supported!=set(claim['evidencias']):raise ProviderFailure('cita_sin_ancla')
        if not distances(claim['texto'])<=distances(' '.join(quotes)):
            raise ProviderFailure('distancia_sin_ancla')
    return answer
