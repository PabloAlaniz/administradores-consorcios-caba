"""
Migración única: generaliza los paneles de matrículas ya publicados.

Hasta diciembre de 2026, `matriculas.csv` publicaba por cada seudónimo el
estado, la cantidad exacta de consorcios, las sanciones y el año de alta.
Cruzando esas combinaciones con el buscador oficial, algunas filas se podían
asociar a una persona concreta. Este script aplica a los snapshots ya
publicados la misma generalización que hoy aplica `generar_agregados.py` a
los nuevos (ver `generalizar_panel`). No necesita la clave del HMAC ni el
CSV crudo: trabaja sobre los paneles publicados.

Las versiones anteriores de los paneles siguen en el historial de git (ver
PRIVACY.md).

Uso (una sola vez):
    python generalizar_paneles_publicados.py
"""
import glob
import os

import pandas as pd

from generar_agregados import SNAPSHOTS_DIR, generalizar_panel, tamanio_minimo_de_clase


def generalizar_archivo(path):
    """Reescribe un matriculas.csv generalizado. Devuelve el tamaño mínimo de clase."""
    panel = pd.read_csv(path, dtype={'matricula_hash': str})
    panel = generalizar_panel(panel)
    panel.to_csv(path, index=False, encoding='utf-8')
    return tamanio_minimo_de_clase(panel)


def main(snapshots_dir=SNAPSHOTS_DIR):
    for path in sorted(glob.glob(os.path.join(snapshots_dir, '*', 'matriculas.csv'))):
        k = generalizar_archivo(path)
        print(f'  ✓ {path}: combinación más chica = {k} matrículas')


if __name__ == '__main__':
    main()
