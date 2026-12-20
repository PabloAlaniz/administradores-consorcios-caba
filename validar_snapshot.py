"""
Control de calidad de un snapshot antes de commitearlo.

Compara el snapshot nuevo contra el anterior y falla (exit 1) si algo indica
que el endpoint cambió o devolvió basura. El workflow mensual no commitea y
abre un issue cuando este script falla.

Uso:
    python validar_snapshot.py YYYY-MM
"""
import argparse
import json
import os
import sys

import pandas as pd

import cumplimiento_art7
from generar_agregados import K_MINIMO, tamanio_minimo_de_clase
from generar_evolutivo import SNAPSHOTS_DIR, listar_snapshots

ARCHIVOS_REQUERIDOS = [
    'metadata.json', 'matriculas.csv', 'estado_matricula.csv', 'distribucion_consorcios.csv',
    'concentracion.csv', 'sanciones.csv',
]
# Caída o suba máxima tolerada del total de administradores entre cortes.
VARIACION_MAXIMA = 0.15


def _metadata(snapshots_dir, snapshot):
    with open(os.path.join(snapshots_dir, snapshot, 'metadata.json'), encoding='utf-8') as fh:
        return json.load(fh)


def validar(snapshot, snapshots_dir=SNAPSHOTS_DIR, variacion_maxima=VARIACION_MAXIMA):
    """Devuelve la lista de problemas encontrados (vacía si el snapshot está sano)."""
    directorio = os.path.join(snapshots_dir, snapshot)
    faltantes = [a for a in ARCHIVOS_REQUERIDOS if not os.path.exists(os.path.join(directorio, a))]
    if faltantes:
        return [f'faltan archivos en {directorio}: {faltantes}']

    problemas = []
    actual = _metadata(snapshots_dir, snapshot)
    total = actual.get('total_administradores') or 0
    if total == 0:
        problemas.append('el snapshot no tiene administradores')

    panel = pd.read_csv(os.path.join(directorio, 'matriculas.csv'), dtype={'matricula_hash': str})
    if 'anio_alta' in panel.columns:
        problemas.append('el panel de matrículas publica el año de alta')
    k = tamanio_minimo_de_clase(panel)
    if k is not None and k < K_MINIMO:
        problemas.append(f'el panel tiene combinaciones de atributos compartidas por solo {k} '
                         f'matrícula(s) (mínimo {K_MINIMO})')

    anteriores = [s for s in listar_snapshots(snapshots_dir) if s < snapshot]
    if anteriores and total:
        previo = _metadata(snapshots_dir, anteriores[-1])
        total_previo = previo.get('total_administradores') or 0
        if total_previo:
            variacion = (total - total_previo) / total_previo
            if abs(variacion) > variacion_maxima:
                problemas.append(
                    f'el total de administradores pasó de {total_previo} ({anteriores[-1]}) '
                    f'a {total} ({variacion:+.0%}), más que el ±{variacion_maxima:.0%} tolerado'
                )
    return problemas


def avisos(snapshot, snapshots_dir=SNAPSHOTS_DIR):
    """Cambios que no impiden publicar el snapshot pero conviene revisar.

    Hoy: columnas que aparecieron o desaparecieron en el endpoint respecto del
    corte anterior que las registró. La reforma del art. 7 de la Ley 941
    obliga a publicar datos nuevos, así que es esperable que el buscador
    cambie; el pipeline sigue, pero el workflow abre un issue para revisarlo.
    """
    actuales = _metadata(snapshots_dir, snapshot).get('campos_endpoint')
    anteriores = [s for s in listar_snapshots(snapshots_dir) if s < snapshot]
    previos = None
    for previo in reversed(anteriores):
        previos = _metadata(snapshots_dir, previo).get('campos_endpoint')
        if previos is not None:
            break
    nuevos, quitados = cumplimiento_art7.cambios_de_campos(previos, actuales)
    mensajes = []
    if nuevos:
        mensajes.append(f"el endpoint devuelve campos nuevos: {', '.join(nuevos)}")
    if quitados:
        mensajes.append(f"el endpoint dejó de devolver: {', '.join(quitados)}")
    return mensajes


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('snapshot', help='snapshot a validar (YYYY-MM)')
    args = parser.parse_args(argv)
    problemas = validar(args.snapshot)
    if not problemas:
        for aviso in avisos(args.snapshot):
            print(f'⚠ {aviso}')
    for problema in problemas:
        print(f'✗ {problema}')
    if problemas:
        return 1
    print(f'✓ snapshot {args.snapshot} sano')
    return 0


if __name__ == '__main__':
    sys.exit(main())
