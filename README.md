# 🏢 Administradores de Consorcios de CABA — Scraper & Análisis de datos

[![CI](https://github.com/PabloAlaniz/administradores-consorcios-caba/actions/workflows/ci.yml/badge.svg)](https://github.com/PabloAlaniz/administradores-consorcios-caba/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11-blue)
![License](https://img.shields.io/badge/license-MIT-green)

Scraper en **Python** del [buscador oficial de administradores de consorcios](https://buscador-admin-consorcio.buenosaires.gob.ar/administradores)
del Gobierno de la Ciudad de Buenos Aires, con un **análisis exploratorio** de los ~3.900 administradores
registrados (corte julio 2026) y un **evolutivo** con snapshots mensuales del padrón.

> **Stack:** Python · requests · BeautifulSoup · pandas · matplotlib · seaborn · pytest

---

## 📊 Análisis de datos

A partir de los datos públicos se construyó un dataset de **3.856 administradores únicos**
(corte **julio 2026**, verificado con un doble check contra el endpoint: devuelve el padrón
completo, sin paginación, estable entre requests). El análisis completo, reproducible y narrado
está en [`notebooks/analisis_administradores.ipynb`](notebooks/analisis_administradores.ipynb).

> ⚠️ **El buscador muestra menos de la mitad del registro.** El CSV que el propio GCBA publica en
> BA Data (corte 25/02/2026) lista **8.505 administradores activos**; el buscador devuelve 3.823, y
> **4.683 matrículas del CSV oficial no aparecen en él** (entre ellas todas las ≥ 20.000 y las altas
> de 2026). Los números de abajo describen *lo que muestra el buscador*, no el universo del registro.
> Ver [Cobertura del buscador](#-cobertura-del-buscador).

Algunos hallazgos del corte de julio 2026:

### Concentración moderada (según el endpoint actual)

![Concentración del mercado](docs/img/concentracion.png)

El **top 5% de los administradores (≈193 personas) maneja el 28,8% de los consorcios** y nadie
supera los **6** a cargo. El corte de 2024 mostraba otra escala (top 5% = 67%, administradores con
+100 consorcios): un cambio tan drástico sugiere que el campo `CANTIDADCONSORCIOS` del endpoint
cambió de semántica — está documentado en el evolutivo.

![Distribución de consorcios por administrador](docs/img/distribucion_consorcios.png)

### El boom de inscripciones se mudó a 2021–2024

![Altas por año](docs/img/altas_por_anio.png)

Las altas se aceleran desde **2021** y tocan su máximo en **2024** (595). En 2025 se frenan (237)
y **el buscador no muestra altas de 2026**, aunque el CSV oficial de BA Data registra 50 en los
primeros dos meses del año (ver [Cobertura](#-cobertura-del-buscador)).
Ojo con el sesgo de supervivencia: las cohortes viejas están subrepresentadas porque el corte
actual ya no incluye a quienes salieron del padrón.

### Padrón depurado pero aún inflado

![Estado de la matrícula](docs/img/estado_matricula.png)

El **72% de las matrículas están "sin actualizar"** y ~68% no administra ningún consorcio. Además:
~84% cobra honorarios y solo el **1,3% registra sanciones**.

> 🔒 **Privacidad:** el análisis usa exclusivamente datos **agregados y anonimizados**
> (`data/agregados/`). El dataset crudo contiene datos personales (nombre, CUIT, domicilio) y **no se
> versiona ni se publica** — se genera localmente y se descarta. Ver [Privacidad y datos](#-privacidad-y-datos).

---

## 🚀 Quick Start

```bash
# 1. Clonar e instalar
git clone https://github.com/PabloAlaniz/administradores-consorcios-caba.git
cd administradores-consorcios-caba
python3 -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 2. Reproducir el análisis (sin scrapear: usa los agregados versionados)
jupyter notebook notebooks/analisis_administradores.ipynb
```

Para **regenerar la data desde cero**:

```bash
export PANEL_HMAC_KEY=...                 # clave del seudónimo del panel (en CI es un secret)
python administradores_scraper.py         # 1. scrapea  -> administradores.csv (local, gitignored)
python datos_abiertos.py                  # 2. registro oficial de BA Data -> registro_oficial.csv (gitignored)
python generar_agregados.py --snapshot --datos-abiertos registro_oficial.csv
                                          # 3. anonimiza -> data/agregados/ + snapshot del mes
python validar_snapshot.py 2026-11        # 4. control de calidad contra el corte anterior
python generar_evolutivo.py               # 5. consolida los snapshots -> data/evolutivo/
python generar_graficos_evolutivo.py      # 6. gráficos de tendencia -> docs/img/evolucion_*.png
```

---

## 🔁 Pipeline de datos

```
buscador GCBA
     │  administradores_scraper.py  (requests + BeautifulSoup + pandas)
     ▼
administradores.csv          ← crudo, con PII, LOCAL y gitignored
     │  generar_agregados.py --snapshot  (dedup por matrícula + anonimización)
     ▼
data/agregados/*.csv         ← foto ACTUAL sin PII, versionada
data/snapshots/YYYY-MM/      ← cortes mensuales fechados (agregados + panel pseudonimizado + metadata)
     │  generar_evolutivo.py  (consolida todos los cortes)
     ▼
data/evolutivo/*.csv + .md   ← series de tiempo, flujos, Gini/HHI y reporte mensual narrado
     │  generar_graficos_evolutivo.py / notebook  (matplotlib + seaborn)
     ▼
docs/img/*.png + insights    ← gráficos para el README
```

---

## 📈 Evolutivo: snapshots mensuales

El padrón cambia todos los meses (altas, bajas, matrículas que se actualizan, sanciones nuevas).
Para poder analizar esa **evolución en el tiempo**, cada corrida puede guardar un **snapshot fechado**:

```bash
python generar_agregados.py --snapshot           # snapshot del mes actual
python generar_agregados.py --snapshot 2026-07   # o con fecha explícita
python generar_evolutivo.py                      # reconstruye data/evolutivo/
python generar_graficos_evolutivo.py             # gráficos de tendencia en docs/img/
```

**Qué guarda cada snapshot** (`data/snapshots/YYYY-MM/`):

- Los agregados anonimizados de siempre, congelados a la fecha del corte, más un `metadata.json`
  con los totales.
- Dimensión **geográfica**: administradores por comuna (USIG) y por código postal del domicilio
  del administrador. La comuna todavía tiene poca cobertura en el padrón oficial; el CP cubre ~94%,
  y el evolutivo permite ver cómo mejora esa cobertura con el tiempo.
- `matriculas.csv`: un **panel seudonimizado** (HMAC de la matrícula con clave secreta + estado +
  cantidad de consorcios + sanciones; nunca nombre, CUIT ni domicilio). Antes de publicarse se
  **generaliza**: los consorcios se topean en "3 o más" y, si una combinación de atributos la
  comparten menos de 5 matrículas, esos atributos se suprimen. Así ninguna fila se puede asociar a
  una persona cruzándola con el buscador. Es lo que permite calcular flujos reales entre meses.
- Calendario de renovaciones (`actualizaciones_por_mes.csv` y la última renovación registrada en
  `metadata.json`), sanciones por número de disposición (`disposiciones_por_anio.csv`,
  `disposiciones_por_administrador.csv`) y administradores por barrio.
- Si se pasa `--datos-abiertos`, la cobertura contra el CSV oficial de BA Data
  (`cobertura_por_tramo.csv`, `cobertura_por_anio_alta.csv`).

**Qué produce el evolutivo** (`data/evolutivo/`):

- `resumen.csv` — un registro por snapshot con los KPIs principales (total de administradores,
  matrículas activas, concentración del top 1/5/10%, **índices de Gini y HHI**, sanciones…) y su
  **variación contra el mes anterior** (`var_*`). Gini y HHI se calculan desde la distribución
  agregada, así que funcionan retroactivamente para todos los snapshots.
- `flujos.csv` — movimientos **brutos** entre cortes consecutivos (con `meses_entre_cortes`, para
  no leer como mensual un salto de dos meses si falta un snapshot): altas y bajas del padrón,
  matrículas que se activaron o desactivaron, sancionados nuevos y administradores que ganaron
  o perdieron consorcios. Un +20 neto puede ser 25 altas y 5 bajas: esto lo hace visible.
- `evolucion_*.csv` — cada dimensión categórica (estado, tipo de persona, comuna, CP…) en formato
  largo (`snapshot, categoría, cantidad`), lista para graficar líneas de tendencia.
- `reporte_YYYY-MM.md` — **reporte narrado** del último corte con todas las variaciones,
  regenerado en cada corrida.

**Gráficos de tendencia**: `generar_graficos_evolutivo.py` produce `docs/img/evolucion_padron.png`
y `docs/img/evolucion_concentracion.png` a partir del resumen (con un solo snapshot son puntos;
las líneas aparecen a medida que se acumulan cortes).

### 🔍 El evolutivo en acción: el padrón se achicó un tercio entre 2024 y 2026

El primer corte scrapeado en vivo (julio 2026) devolvió un padrón **muy** distinto al del análisis
original. Lejos de esconder la discrepancia, es exactamente el tipo de cambio que este sistema
existe para registrar — ambos cortes están versionados como snapshots y el salto queda a la vista:

| Métrica | ~2024-03 | 2026-07 | Δ |
|---|---:|---:|---:|
| Administradores registrados | 5.671 | 3.856 | **−1.815 (−32%)** |
| Consorcios informados | 7.744 | 1.560 | **−6.184** |
| Matrículas activas | 2.184 | 1.071 | −1.113 |
| Máx. consorcios por administrador | 100+ | 6 | — |
| Top 5% concentra | 67,4% | 28,8% | −38,6 pp |

![Evolución del padrón](docs/img/evolucion_padron.png)

**El doble check que hicimos antes de creer los números:**

- El corte de julio 2026 se verificó contra el endpoint: **ignora todos los filtros del payload**
  y devuelve siempre el padrón completo — 3.856 matrículas únicas, sin paginación, estable en
  5 requests consecutivos. El número es real, no un truncamiento.
- La fecha del corte original estaba mal atribuida: el dataset entró al repo en junio 2026, pero
  la distribución de altas lo delata — su cohorte 2024 estaba ~19% completa (115 de 595 altas) y
  2025 no existía. **El scrape original es de ~marzo 2024**, así que la caída ocurrió a lo largo
  de ~2 años, no de un mes.

**Qué muestra la evidencia:**

1. **Depuración gradual del padrón**: la pérdida se concentra en las cohortes 2010–2020
   (−50/65%), mientras las recientes (2021–2023) apenas pierden 9–16% — consistente con bajas
   por falta de renovación anual acumuladas en dos años.
2. **Cambio de semántica del endpoint**: la respuesta pasó de pares *(administrador, consorcio)*
   a una fila por administrador, y `CANTIDADCONSORCIOS` cambió de escala (máx. 6 vs +100), algo
   que la depuración sola no explica — posiblemente ahora cuente solo consorcios con declaración
   vigente.

La política del repo es **documentar lo observado tal cual**: cada snapshot lleva su `nota`
metodológica en `metadata.json`, que se propaga automáticamente al reporte mensual
([`reporte_2026-07.md`](data/evolutivo/reporte_2026-07.md)). Los próximos cortes mensuales van a
mostrar si los números se estabilizan en el nuevo nivel o siguen moviéndose.

### 🔎 Cobertura del buscador

En octubre de 2026 cruzamos el buscador con el CSV del registro que el GCBA publica en
[BA Data](https://data.buenosaires.gob.ar/) ("activos" al 25/02/2026), matrícula por matrícula:

| Tramo de matrícula | En ambos | Solo en BA Data |
|---|---:|---:|
| 1–4.999 | 73 | 1.160 |
| 5.000–9.999 | 314 | 1.185 |
| 10.000–14.999 | 865 | 1.288 |
| 15.000–19.999 | 2.570 | 665 |
| 20.000+ | 0 | 385 |

El buscador es casi un subconjunto exacto del CSV oficial (solo 1 matrícula está en el buscador y
no en el CSV), pero le faltan 4.683. Las ausencias se concentran en las matrículas viejas, en las
≥ 20.000 (el buscador oficial avisa que todavía no las muestra) y en las altas de 2026. No sabemos
qué criterio usa el buscador para excluirlas. Esto obliga a releer la caída 2024 → 2026: puede
ser una depuración del registro, un recorte de lo que el buscador expone, o ambas cosas.

Además, la última renovación registrada en el buscador es del **4/05/2026**: desde entonces no
entran renovaciones, y las matrículas activas se van venciendo sin reemplazo (1.071 → 583 entre
julio y octubre, con 0 reactivaciones). Cada reporte mensual incluye ahora una sección de
*renovaciones procesadas* y otra de *cobertura*.

La captura mensual está automatizada con **GitHub Actions**
([`.github/workflows/snapshot-mensual.yml`](.github/workflows/snapshot-mensual.yml)): el día 1 de
cada mes scrapea el padrón, genera el snapshot, lo **valida contra el corte anterior**
(`validar_snapshot.py`: si faltan archivos, si el total varía más de ±15% o si el panel tiene
combinaciones de menos de 5 matrículas, no commitea y abre un issue) y commitea solo los agregados
sin PII (el CSV crudo vive únicamente en el runner efímero y se descarta). Si el endpoint agrega o
quita columnas, el snapshot se publica igual y se abre un issue para revisarlo. Si el día 1 falla,
el día 2 reintenta. También se puede disparar a mano desde la pestaña *Actions* (`workflow_dispatch`).

---

## ⚖️ Marco normativo: art. 7 de la Ley 941

La [Ley 941](https://conso.com.ar/ley-941) crea el Registro Público de Administradores de Consorcios
de Propiedad Horizontal de la Ciudad. Su art. 7 establece que el registro es de consulta pública y
gratuita en la web del GCBA.

En **diciembre de 2026** la Legislatura aprobó una reforma de ese artículo (expediente
**2266-D-2026**), según
[la cobertura de prensa](https://www.puraciudad.com.ar/administradores-de-consorcios-el-gcba-publicara-sus-matriculas-antecedentes-y-sanciones/).
La reforma enumera los datos que se deben publicar de cada administrador, de forma permanente,
gratuita, actualizada y, en lo posible, en formatos abiertos. Al momento de escribir esto no
verificamos su promulgación ni el texto publicado en el Boletín Oficial; la autoridad de aplicación
define los plazos y modalidades.

Este repo registra, corte a corte, si el buscador ofrece un campo para cada uno de esos datos
([`cumplimiento_art7.py`](cumplimiento_art7.py) → `data/evolutivo/cumplimiento_art7.csv` y una
sección en cada reporte mensual). El punto de partida, según las columnas que usa hoy el pipeline:

| Dato que enumera la reforma | Buscador (dic. 2026) |
|---|---|
| Nombre o razón social | Sí |
| Matrícula y estado | Sí (estados observados: "Activa" y "Sin actualizar") |
| Fechas de inscripción y de renovación | Sí |
| Antecedentes formativos y capacitaciones | No |
| Presentación de la declaración jurada anual | No como campo propio |
| Sanciones firmes de los últimos 2 años, con tipo y fecha | Parcial: indicador sí/no y número de disposición |

A eso se suman dos indicadores que el repo ya mide: la **cobertura** del buscador frente al registro
publicado en BA Data y la **fecha de la última renovación procesada**.

El seguimiento mide si existe cada campo, no si el dato es completo o está al día, y no evalúa el
cumplimiento de la norma: describe lo que el buscador muestra.

**Que la ley haga públicos estos datos no cambia lo que publica este repo.** La fuente oficial para
consultar a un administrador es el buscador del GCBA; este repo solo publica estadísticas agregadas.
No republica nombres ni datos individuales: una copia versionada en git no se puede corregir ni
borrar, y la norma limita la publicidad de las sanciones a los últimos dos años.

---

## ⚠️ Limitaciones

- **Lo que se mide es lo que muestra el buscador**, que hoy expone menos de la mitad del registro
  publicado en BA Data. No sabemos qué criterio usa para incluir o excluir matrículas.
- **El endpoint cambió de semántica** entre 2024 y 2026 (ver arriba); las comparaciones entre esos
  cortes son orientativas.
- **El corte 2024-03 tiene fecha estimada**: se reconstruyó a partir de la distribución de altas y
  no tiene panel de matrículas, así que no permite calcular flujos.
- **El panel está generalizado** (ver [Privacidad](#-privacidad-y-datos)): los flujos de
  consorcios topean en "3 o más" y algunas transiciones de filas con atributos suprimidos no se
  cuentan.
- Los datos dependen de un endpoint no documentado: un cambio en el buscador puede romper la captura
  de un mes.

Si encontrás un error, abrí un issue.

---

## 🛠️ Estructura del proyecto

```
administradores-consorcios-caba/
├── administradores_scraper.py   # Scraper modular (recomendado)
├── generar_agregados.py         # Anonimiza y agrega el CSV crudo (--snapshot para corte mensual)
├── generar_evolutivo.py         # Series de tiempo, flujos, Gini/HHI y reporte mensual
├── generar_graficos_evolutivo.py # Gráficos de tendencia desde el evolutivo
├── datos_abiertos.py            # Descarga y reconcilia el CSV oficial de BA Data
├── validar_snapshot.py          # Control de calidad del snapshot antes de commitear
├── cumplimiento_art7.py         # Qué datos del art. 7 de la Ley 941 publica el buscador
├── migrar_panel_hmac.py         # Migración única de los paneles al seudónimo con HMAC
├── generalizar_paneles_publicados.py # Migración única: generaliza los paneles ya publicados
├── notebooks/
│   └── analisis_administradores.ipynb
├── data/
│   ├── agregados/               # Foto actual (sin PII, versionada)
│   ├── README.md                # Diccionario de datos
│   ├── snapshots/YYYY-MM/       # Cortes mensuales fechados
│   └── evolutivo/               # Series de tiempo consolidadas
├── docs/img/                    # Gráficos generados por el notebook
├── tests/                       # Tests unitarios (pytest)
├── .github/workflows/ci.yml     # CI: ruff + pytest
├── requirements.txt
├── PRIVACY.md                   # Qué se publica, qué no y cómo pedir una corrección
├── CITATION.cff
├── LICENSE
└── README.md
```

### Cómo funciona el scraper

El buscador del GCBA usa protección CSRF y responde vía un endpoint AJAX que devuelve JSON.
El flujo (`administradores_scraper.py`):

```python
csrf_token = get_csrf_token(url)              # 1. token CSRF del <meta> del HTML
data       = build_post_data(csrf_token)      # 2. payload de búsqueda
headers    = build_headers()                  # 3. headers del pedido AJAX
json_data  = fetch_administradores_data(...)  # 4. POST al endpoint
df         = process_data_to_dataframe(...)   # 5. JSON -> DataFrame (pd.json_normalize)
save_to_csv(df)                               # 6. export a CSV UTF-8
```

Cada fila del endpoint es un par *(administrador, consorcio)*, por lo que una matrícula aparece
repetida; `generar_agregados.py` deduplica por `MATRICULAID`.

El scraper se identifica con un `User-Agent` propio que enlaza a este repo, y hace un GET y un POST
por corrida, una vez por mes (con hasta 3 reintentos espaciados si el servicio falla).

---

## 🧪 Testing & CI

```bash
pytest                              # corre los tests
```

El repo tiene **CI en GitHub Actions** (`.github/workflows/ci.yml`) que ejecuta `ruff` y `pytest`
con Python 3.11 y 3.12 en cada push y PR; cualquiera de los dos que falle rompe el build.
Dependencias de desarrollo en `requirements-dev.txt`.

---

## 🔒 Privacidad y datos

Resumen; el detalle está en [PRIVACY.md](PRIVACY.md).

- La fuente es un **portal público** del GCBA; aun así, el dataset crudo compila datos personales
  (nombre, CUIT, domicilio) de miles de personas.
- Por respeto a la privacidad (y a la Ley 25.326 de Protección de Datos Personales), **este repo no
  publica el dataset crudo**: está excluido por `.gitignore` y purgado del historial de git.
- Se versionan **agregados estadísticos** (`data/agregados/`, `data/snapshots/`) y un **panel
  seudonimizado y generalizado** (`matriculas.csv`) en el que cada combinación de atributos la
  comparten al menos 5 matrículas.
- No se infieren atributos personales. Hasta diciembre de 2026 el análisis estimaba el género a
  partir del prefijo del CUIT; se quitó.
- Campos de contacto (teléfono, email) y documento **no son expuestos por el endpoint público**, por lo
  que no forman parte del análisis. El CSV oficial de BA Data sí trae nombre y correo: se usan solo la
  matrícula y la fecha de inscripción, y el archivo nunca se versiona.
- Versiones anteriores de los paneles (con hash sin clave, año de alta y consorcios exactos) siguen
  en el historial de git. PRIVACY.md explica qué contienen y por qué no se reescribió el historial.

**Uso educativo y de análisis de datos públicos.** No hacer scraping masivo que afecte el servicio del GCBA.
Para pedir una corrección o señalar un problema de privacidad, ver [PRIVACY.md](PRIVACY.md).

---

## 📄 Licencia

[MIT](LICENSE) © 2026 Pablo Alaniz

---

**Hecho por [@PabloAlaniz](https://github.com/PabloAlaniz)**
