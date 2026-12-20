# Diccionario de datos

Todos los archivos son CSV en UTF-8 con encabezado. Ninguno contiene datos personales (ver
[PRIVACY.md](../PRIVACY.md)). La fuente es el
[buscador oficial](https://buscador-admin-consorcio.buenosaires.gob.ar/administradores) del GCBA,
salvo donde se indica BA Data.

## `agregados/` y `snapshots/YYYY-MM/`

`agregados/` es la foto del último corte; cada `snapshots/YYYY-MM/` guarda la misma foto congelada a
esa fecha. No todos los snapshots tienen todos los archivos: los más viejos se generaron antes de que
existieran algunas tablas.

| Archivo | Columnas | Qué cuenta |
|---|---|---|
| `estado_matricula.csv` | `estado`, `cantidad` | Matrículas por estado en el buscador |
| `tipo_persona.csv` | `tipo_persona`, `cantidad` | Personas humanas y jurídicas |
| `onerosidad.csv` | `oneroso`, `cantidad` | Si declaran cobrar honorarios |
| `sanciones.csv` | `tiene_sanciones`, `cantidad` | Si el buscador indica sanciones |
| `distribucion_consorcios.csv` | `cantidad_consorcios`, `administradores` | Administradores según cuántos consorcios tienen a cargo |
| `concentracion.csv` | `top_pct`, `top_n_administradores`, `consorcios_concentrados`, `pct_del_total` | Qué parte de los consorcios concentra el top 1/5/10% (la fila con `top_pct` vacío es el total) |
| `altas_por_anio.csv` | `anio`, `altas` | Matrículas presentes en el corte según su año de alta |
| `comuna_administrador.csv` | `comuna`, `cantidad` | Por comuna del domicilio del administrador |
| `barrio_administrador.csv` | `barrio`, `cantidad` | Por barrio del domicilio del administrador |
| `cp_administrador.csv` | `codigo_postal`, `cantidad` | Por código postal (4 dígitos) del domicilio del administrador |
| `actualizaciones_por_mes.csv` | `mes`, `matriculas` | Matrículas según el mes de su última actualización |
| `disposiciones_por_anio.csv` | `anio`, `disposiciones` | Disposiciones sancionatorias distintas por año de emisión |
| `disposiciones_por_administrador.csv` | `disposiciones`, `administradores` | Sancionados con 1, 2 o 3+ disposiciones |
| `cobertura_por_tramo.csv` | `tramo_matricula`, `en_ambos`, `solo_buscador`, `solo_datos_abiertos` | Cruce con el registro de BA Data por tramo de número de matrícula |
| `cobertura_por_anio_alta.csv` | `anio_alta`, `en_ambos`, `solo_buscador`, `solo_datos_abiertos` | El mismo cruce por año de inscripción (según BA Data) |

Solo en `snapshots/YYYY-MM/`:

| Archivo | Contenido |
|---|---|
| `metadata.json` | Totales del corte, fecha de la última renovación registrada, datos del cruce con BA Data, nombres de columna del endpoint (`campos_endpoint`, desde 2027-01) y, si corresponde, una `nota` metodológica |
| `matriculas.csv` | Panel seudonimizado y generalizado: `matricula_hash` (HMAC con clave secreta), `estado`, `cantidad_consorcios` (3 = "3 o más"), `tiene_sanciones`. Un valor vacío es un dato suprimido para que ninguna combinación de atributos la compartan menos de 5 matrículas |

## `evolutivo/`

| Archivo | Contenido |
|---|---|
| `resumen.csv` | Una fila por snapshot con los indicadores principales (totales, activas, sancionados, concentración, Gini, HHI, cobertura) y sus variaciones (`var_*`) |
| `flujos.csv` | Altas, bajas y cambios entre cortes consecutivos, calculados con el panel. `meses_entre_cortes` indica si falta algún mes en el medio |
| `evolucion_<dimension>.csv` | Cada tabla de arriba en formato largo: `snapshot`, categoría, valor |
| `cumplimiento_art7.csv` | Por snapshot y por dato que enumera el art. 7 de la Ley 941: `estado` (Publicado, Parcial, No publicado o Sin registro) y los `campos` del endpoint que lo cubren |
| `reporte_YYYY-MM.md` | Reporte narrado del corte |

## Cómo citar

Ver [`CITATION.cff`](../CITATION.cff). Si usás estos datos, aclará que describen lo que muestra el
buscador oficial en cada fecha, no el universo del registro.
