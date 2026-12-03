# Algoritmia Vibes

## Proyecto 1: análisis de datos sísmicos de Panamá

Proyecto desarrollado en Python para procesar, analizar y consultar registros históricos de actividad sísmica de Panamá. Se utilizan datos del catálogo de terremotos del United States Geological Survey (USGS).

El proyecto contempla la limpieza de datos, el análisis estadístico, la identificación de patrones en los registros y la consulta de información mediante un chatbot conectado a Gemini.

## Estructura del proyecto

```text
algoritmia-vibes/
│
├── README.md
├── requirements.txt
├── LICENSE
├── .gitignore
├── .env.example
│
├── data/
│   ├── query.csv
│   └── sismos_limpio.csv
│
├── src/
│   ├── __init__.py
│   ├── limpieza.py
│   ├── analisis.py
│   ├── algoritmos.py
│   └── chatbot.py
│
└── resultados/
    ├── estadisticas_descriptivas.csv
    ├── matriz_correlacion.csv
    ├── resumen_analisis.json
    ├── sismos_por_ano.csv
    ├── sismos_por_categoria.csv
    ├── sismos_por_decada.csv
    ├── sismos_por_magtype.csv
    ├── sismos_por_mes.csv
    ├── top10_zonas.csv
    └── top5_sismos_fuertes.csv
```

## Fuente de datos

Los registros utilizados proceden del catálogo sísmico del [United States Geological Survey (USGS)](https://earthquake.usgs.gov/earthquakes/search/).

El archivo `data/query.csv` contiene 3171 registros y 22 columnas, con fechas comprendidas entre 1970 y noviembre de 2026.

El archivo `data/sismos_limpio.csv` contiene 2097 registros y 12 columnas después del proceso de limpieza.

En la versión actual, el proceso de limpieza conserva los registros cuyo tipo es `earthquake` y cuyo campo `place` contiene el nombre `Panama`.

## Flujo recomendado

Para reproducir el proyecto desde el principio.

1. Limpiar el catálogo original con `src/limpieza.py`.
2. Ejecutar `src/analisis.py` para generar los archivos estadísticos.
3. Usar `src/algoritmos.py` para explorar los datos con algoritmos de ordenamiento y búsqueda.
4. Configurar la clave de Gemini y ejecutar `src/chatbot.py` para realizar consultas.

## Instalación

Se requiere Python 3.

Clonar el repositorio:

```powershell
git clone https://github.com/profesor003-fundesteam/algoritmia-vibes.git
```

Entrar en la carpeta:

```powershell
cd algoritmia-vibes
```

Desde la carpeta principal del repositorio, crear un entorno virtual:

```powershell
python -m venv .venv
```

Activar el entorno virtual:

```powershell
.venv\Scripts\Activate.ps1
```

En Linux o macOS:

```bash
source .venv/bin/activate
```

Instalar las dependencias:

```powershell
python -m pip install -r requirements.txt
```

## Módulo de limpieza de datos

El archivo `src/limpieza.py` procesa el catálogo original y genera el archivo de datos limpios.

Sus principales funciones son:

1. Leer el archivo CSV original.
2. Verificar las columnas requeridas.
3. Convertir las fechas y obtener el año y el mes.
4. Filtrar los registros de tipo `earthquake` correspondientes a Panamá según el campo `place`.
5. Clasificar los sismos según su magnitud.
6. Guardar el resultado en formato CSV.

### Ejecución

Desde la raíz del repositorio:

```powershell
python src/limpieza.py data/query.csv -o data/sismos_limpio.csv
```

El resultado se guarda en `data/sismos_limpio.csv`.

### Categorías de magnitud

| Categoría | Magnitud |
|---|---|
| Leve | 2.5 a menos de 4.0 |
| Moderado | 4.0 a menos de 5.0 |
| Fuerte | 5.0 a menos de 6.0 |
| Mayor | 6.0 o más |

## Módulo de análisis estadístico

El archivo `src/analisis.py` utiliza los datos limpios para realizar diferentes análisis estadísticos mediante Pandas y SciPy.

Sus principales funciones son:

- Calcular estadísticas descriptivas de magnitud, profundidad y coordenadas.
- Clasificar los registros por categoría de magnitud.
- Identificar los cinco sismos de mayor magnitud.
- Analizar la frecuencia de sismos por año y década.
- Analizar la distribución de registros por mes.
- Identificar las diez zonas con mayor cantidad de registros.
- Calcular las correlaciones de Pearson y Spearman entre profundidad y magnitud.
- Analizar los diferentes tipos de magnitud registrados (`magType`).

### Ejecución

Desde la raíz del repositorio:

```powershell
python src/analisis.py
```

El módulo utiliza `data/sismos_limpio.csv` como entrada y guarda automáticamente los resultados en la carpeta `resultados/`.

### Archivos generados

| Archivo | Descripción |
|---|---|
| `estadisticas_descriptivas.csv` | Estadísticas generales de las variables numéricas. |
| `matriz_correlacion.csv` | Matriz de correlación entre las variables seleccionadas. |
| `resumen_analisis.json` | Resumen estructurado de los resultados estadísticos. |
| `sismos_por_ano.csv` | Cantidad de sismos registrados por año. |
| `sismos_por_categoria.csv` | Cantidad y porcentaje por categoría de magnitud. |
| `sismos_por_decada.csv` | Frecuencia y magnitudes agrupadas por década. |
| `sismos_por_magtype.csv` | Cantidad de registros por tipo de magnitud. |
| `sismos_por_mes.csv` | Cantidad de sismos registrados por mes. |
| `top10_zonas.csv` | Diez zonas con mayor cantidad de registros. |
| `top5_sismos_fuertes.csv` | Cinco registros de mayor magnitud. |

## Algoritmos y estructuras de datos

El archivo `src/algoritmos.py` ofrece un menú interactivo basado en el conjunto de datos limpio. Incluye:

- Merge Sort para ordenar sismos por magnitud.
- Quick Sort para ordenar sismos por profundidad.
- Búsqueda binaria para encontrar sismos dentro de un rango de magnitud.
- Sets para identificar zonas únicas.
- Diccionarios para agrupar zonas y cantidades de sismos.
- Clasificación de zonas por categoría de magnitud.

### Ejecución

Desde la raíz del repositorio:

```powershell
python src/algoritmos.py
```

El programa carga `data/sismos_limpio.csv` y presenta un menú con las operaciones disponibles.

## Chatbot de consulta sísmica

El archivo `src/chatbot.py` contiene el módulo de consulta mediante la API de Gemini.

Su objetivo es permitir que los usuarios realicen preguntas sobre los registros sísmicos sin necesitar conocimientos de programación o estadística.

El chatbot utiliza dos fuentes de información:

- `resultados/resumen_analisis.json`: contiene el resumen estadístico general.
- `data/sismos_limpio.csv`: permite consultar registros específicos mediante filtros de año, mes, zona y magnitud.

El chatbot utiliza la API de Gemini para interpretar las preguntas y generar respuestas basadas en los datos disponibles en el proyecto.

### Configuración de la API

Crear un archivo `.env` en la raíz del repositorio, tomando como referencia `.env.example`.

En Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Abrir el archivo `.env` y colocar la clave de API:

```env
GEMINI_API_KEY=TU_CLAVE_DE_API
```

La clave es privada y no debe publicarse en GitHub.

### Ejecución

Desde la raíz del repositorio:

```powershell
python src/chatbot.py
```

El chatbot se ejecuta desde la consola. Para finalizar la sesión, escribir `salir`.

## Dependencias

Las principales bibliotecas utilizadas son:

| Biblioteca | Uso |
|---|---|
| Pandas | Limpieza y análisis de datos. |
| SciPy | Cálculos estadísticos y correlación de Spearman. |
| python-dotenv | Lectura de variables de entorno. |
| google-genai | Conexión con la API de Gemini. |

Las dependencias se encuentran declaradas en `requirements.txt`.

## Licencia

Distribuido bajo la licencia MIT. Consultar el archivo [LICENSE](LICENSE).