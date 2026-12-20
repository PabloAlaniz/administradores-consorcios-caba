"""
Seguimiento de lo que exige el art. 7 de la Ley 941 (reforma 2026) frente a lo
que publica el buscador oficial.

En diciembre de 2026 la Legislatura porteña aprobó una reforma del art. 7 de la
Ley 941 (expediente 2266-D-2026) que obliga a publicar, de forma permanente,
gratuita y en lo posible en formatos abiertos, una serie de datos de cada
administrador inscripto. Este módulo compara esa lista con los campos que
devuelve el endpoint del buscador en cada corte.

Solo mira la *presencia* de los campos en el endpoint, no la calidad ni la
completitud de su contenido. Los nombres de columna no son datos personales:
se guardan en `metadata.json` (`campos_endpoint`) desde el corte en que se
incorporó este seguimiento.
"""
import re

import pandas as pd

FUENTE_NORMA = (
    'Ley 941 de la Ciudad de Buenos Aires, art. 7, según la reforma aprobada por la '
    'Legislatura en diciembre de 2026 (expediente 2266-D-2026)'
)

# (clave, descripción del requisito, [grupos de patrones]).
# Cada grupo es una regex que alguna columna tiene que cumplir. Si se
# cumplen todos los grupos el requisito figura como publicado; si se cumple
# alguno, como parcial.
REQUISITOS = [
    ('nombre', 'Nombre o razón social',
     [r'RAZONSOCIAL|NOMBRE|APELLIDO']),
    ('matricula_estado', 'Número de matrícula y estado (vigente, suspendida o inhabilitada)',
     [r'^MATRICULA(ID)?$', r'ESTADOMATRICULA']),
    ('fechas', 'Fechas de inscripción y de renovación',
     [r'^FECHAALTA$|INSCRIPCION', r'^FECHAACTUALIZACION$|RENOVACION']),
    ('capacitaciones', 'Antecedentes formativos y capacitaciones acreditadas',
     [r'CAPACITACION|CURSO|FORMACION']),
    ('ddjj', 'Presentación de la declaración jurada anual',
     [r'DDJJ|DECLARACION|JURADA']),
    ('sanciones', 'Sanciones firmes de los últimos dos años, con tipo y fecha',
     [r'SANCION|DISPOSICION', r'TIPO.*SANCION|SANCION.*TIPO', r'FECHA.*SANCION|SANCION.*FECHA']),
]

PUBLICADO, PARCIAL, NO_PUBLICADO, SIN_REGISTRO = 'Publicado', 'Parcial', 'No publicado', 'Sin registro'


def _grupo_presente(patron, campos):
    return any(re.search(patron, c.upper()) for c in campos)


def evaluar(campos):
    """Estado de cada requisito según la lista de columnas del endpoint.

    Devuelve un DataFrame (requisito, descripcion, estado, campos). Si
    `campos` es None (corte sin registro de columnas), todo queda como
    "Sin registro".
    """
    filas = []
    for clave, descripcion, grupos in REQUISITOS:
        if campos is None:
            estado, encontrados = SIN_REGISTRO, []
        else:
            presentes = [_grupo_presente(g, campos) for g in grupos]
            encontrados = sorted(c for c in campos if any(re.search(g, c.upper()) for g in grupos))
            if all(presentes):
                estado = PUBLICADO
            elif any(presentes):
                estado = PARCIAL
            else:
                estado = NO_PUBLICADO
        filas.append({'requisito': clave, 'descripcion': descripcion, 'estado': estado,
                      'campos': ' '.join(encontrados)})
    return pd.DataFrame(filas)


def cambios_de_campos(campos_previos, campos_actuales):
    """Columnas que aparecieron y desaparecieron entre dos cortes."""
    if campos_previos is None or campos_actuales is None:
        return [], []
    previos, actuales = set(campos_previos), set(campos_actuales)
    return sorted(actuales - previos), sorted(previos - actuales)
