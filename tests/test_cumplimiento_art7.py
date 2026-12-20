"""Tests del seguimiento de los datos que exige el art. 7 de la Ley 941."""
import json

import cumplimiento_art7
import generar_evolutivo
import validar_snapshot
from tests.test_validacion_y_migracion import _snapshot

CAMPOS_ACTUALES = ['MATRICULAID', 'RAZONSOCIAL', 'CUIT', 'ESTADOMATRICULADESC', 'FECHAALTA',
                   'FECHAACTUALIZACION', 'TIENESANCIONES', 'DISPOSICION', 'CANTIDADCONSORCIOS']


def _estados(campos):
    tabla = cumplimiento_art7.evaluar(campos)
    return dict(zip(tabla['requisito'], tabla['estado']))


def test_evalua_campos_actuales():
    estados = _estados(CAMPOS_ACTUALES)
    assert estados['nombre'] == 'Publicado'
    assert estados['matricula_estado'] == 'Publicado'
    assert estados['fechas'] == 'Publicado'
    assert estados['capacitaciones'] == 'No publicado'
    assert estados['ddjj'] == 'No publicado'
    # Hay sanciones y número de disposición, pero no tipo ni fecha de la sanción.
    assert estados['sanciones'] == 'Parcial'


def test_campos_nuevos_completan_requisitos():
    estados = _estados(CAMPOS_ACTUALES + ['PRESENTODDJJ', 'CAPACITACIONES',
                                          'TIPOSANCION', 'FECHASANCION'])
    assert set(estados.values()) == {'Publicado'}


def test_sin_registro_de_campos():
    assert set(_estados(None).values()) == {'Sin registro'}


def test_cambios_de_campos():
    nuevos, quitados = cumplimiento_art7.cambios_de_campos(['A', 'B'], ['B', 'C'])
    assert (nuevos, quitados) == (['C'], ['A'])
    assert cumplimiento_art7.cambios_de_campos(None, ['A']) == ([], [])


def _con_campos(directorio, nombre, campos):
    path = directorio / nombre / 'metadata.json'
    meta = json.loads(path.read_text(encoding='utf-8'))
    meta['campos_endpoint'] = campos
    path.write_text(json.dumps(meta), encoding='utf-8')


def test_avisos_por_cambio_de_campos(tmp_path):
    _snapshot(tmp_path, '2026-11', 3818)
    _snapshot(tmp_path, '2026-12', 3818)
    _snapshot(tmp_path, '2027-01', 3818)
    _con_campos(tmp_path, '2026-11', ['MATRICULAID', 'DISPOSICION'])
    # 2026-12 sin registro: se compara contra el último corte que lo tenga.
    _con_campos(tmp_path, '2027-01', ['MATRICULAID', 'PRESENTODDJJ'])
    avisos = validar_snapshot.avisos('2027-01', str(tmp_path))
    assert any('PRESENTODDJJ' in a for a in avisos)
    assert any('DISPOSICION' in a for a in avisos)
    # Los avisos no bloquean la publicación.
    assert validar_snapshot.validar('2027-01', str(tmp_path)) == []


def test_reporte_incluye_tabla_art7(tmp_path):
    _snapshot(tmp_path, '2027-01', 3818)
    _con_campos(tmp_path, '2027-01', CAMPOS_ACTUALES)
    cumplimiento = generar_evolutivo.construir_cumplimiento(['2027-01'], str(tmp_path))
    lineas = generar_evolutivo._seccion_art7(cumplimiento, '2027-01', CAMPOS_ACTUALES, None)
    texto = '\n'.join(lineas)
    assert 'art. 7 de la Ley 941' in texto
    assert '| Presentación de la declaración jurada anual | No publicado | — |' in texto
