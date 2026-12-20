# Privacidad y datos

Este repo analiza el padrón del
[buscador oficial de administradores de consorcios](https://buscador-admin-consorcio.buenosaires.gob.ar/administradores)
del GCBA. El buscador es público, pero reúne datos de miles de personas. Este documento explica qué
publica el repo, qué no publica y cómo pedir una corrección.

## Qué se publica

| Archivo | Contenido | Nivel |
|---|---|---|
| `data/agregados/*.csv` | Conteos por categoría (estado, tipo de persona, comuna, barrio, código postal, año de alta, disposiciones…) | Agregado |
| `data/snapshots/YYYY-MM/*.csv` | Los mismos conteos, congelados a la fecha de cada corte | Agregado |
| `data/snapshots/YYYY-MM/metadata.json` | Totales del corte y nombres de columna del endpoint | Agregado |
| `data/snapshots/YYYY-MM/matriculas.csv` | Panel seudonimizado y generalizado (ver abajo) | Una fila por matrícula, sin identificar |
| `data/evolutivo/*` | Series de tiempo y reportes construidos con lo anterior | Agregado |

## Qué no se publica

- El CSV crudo del scraper (nombre, CUIT, domicilio): se genera en el runner efímero de GitHub
  Actions o en una máquina local y se descarta. Está en `.gitignore`.
- El CSV del registro de BA Data (trae nombres y correos): solo se usan la matrícula y la fecha de
  inscripción para medir la cobertura del buscador.
- Ningún nombre, CUIT, domicilio, teléfono ni correo, en ningún archivo.
- Ningún atributo inferido sobre las personas.

## El panel de matrículas

`matriculas.csv` permite contar altas, bajas y cambios de estado entre meses. Para que no se pueda
asociar una fila a una persona, ni siquiera cruzándola con el buscador:

1. **Seudónimo con clave.** La matrícula se reemplaza por un HMAC-SHA256 con una clave secreta que
   vive como secret del repo (`PANEL_HMAC_KEY`). Sin la clave no se puede recuperar la matrícula.
2. **Atributos mínimos.** Solo estado, cantidad de consorcios y si tiene sanciones.
3. **Generalización (k-anonimato, k = 5).** La cantidad de consorcios se topea en "3 o más". Si una
   combinación de atributos la comparten menos de 5 matrículas, esos atributos se dejan vacíos.
   `validar_snapshot.py` impide publicar un panel que no cumpla esta regla.

## Qué queda en el historial de git

Un repo de git conserva todas las versiones anteriores de sus archivos. Hay dos cosas en el
historial que hoy no se publicarían:

- **Hasta octubre de 2026**, el seudónimo del panel era un SHA-256 *sin* clave: como las matrículas
  son números chicos y secuenciales, se puede revertir. Esas versiones asocian un número de
  matrícula con su estado, cantidad de consorcios, sanciones y año de alta en cada corte.
- **Hasta diciembre de 2026**, el panel no estaba generalizado y el análisis incluía una estimación
  de género por prefijo de CUIT, solo como conteo agregado.

Lo que esas versiones asocian a cada matrícula es lo que el buscador oficial mostraba públicamente
en la misma fecha. Aun así, si te afecta y querés que se elimine del historial, escribinos (ver
abajo) y lo evaluamos.

## Ley 941, art. 7

La reforma del art. 7 de la Ley 941 (2026) obliga al GCBA a publicar nombre, matrícula, estado,
fechas, capacitaciones, declaración jurada y sanciones de los últimos dos años de cada administrador.
Que esos datos sean públicos en la fuente oficial **no cambia lo que publica este repo**:

- La fuente oficial es la que corresponde consultar, y la que se corrige cuando un dato cambia.
- Una copia versionada en git no se puede corregir ni borrar, y la norma limita la publicidad de las
  sanciones a dos años.

Por eso el repo solo publica estadísticas agregadas y registra *qué campos* ofrece el buscador, no
su contenido individual.

## Contacto

Para pedir una corrección, señalar un dato que permita identificar a alguien o reportar un problema
de seguridad, usá el
[reporte privado de GitHub](https://github.com/PabloAlaniz/administradores-consorcios-caba/security/advisories/new)
(pestaña *Security* → *Report a vulnerability*). No lo publiques en un issue: los issues son públicos.
Para todo lo demás, los issues están abiertos.
