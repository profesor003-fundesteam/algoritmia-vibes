# PanaQuake Analytics

**Algoritmia Vibes | Samsung Innovation Campus | Proyecto final del módulo de Python**

Aplicación desarrollada en Python para analizar, visualizar y consultar la actividad sísmica histórica de Panamá a partir de los registros del catálogo del United States Geological Survey (USGS).

El sistema integra la limpieza de datos, el análisis estadístico, la aplicación de algoritmos y estructuras de datos, la generación de gráficas y una interfaz en Streamlit que permite explorar el catálogo y realizar consultas en lenguaje natural mediante un chatbot conectado a Gemini.

## Planteamiento del problema

Consultar un catálogo sísmico directamente desde un archivo CSV dificulta la identificación de patrones geográficos y temporales. PanaQuake Analytics organiza los registros y presenta la información mediante estadísticas, gráficas, filtros y mapas, facilitando su interpretación sin requerir conocimientos de programación.

## Objetivos

- Analizar la distribución histórica de los registros sísmicos de Panamá.
- Identificar los eventos de mayor magnitud y las zonas de referencia con más registros.
- Comparar la frecuencia de los registros por año, década y mes.
- Explorar la relación entre magnitud y profundidad.
- Facilitar la consulta de la información mediante una interfaz gráfica y un asistente especializado.

## Fuente de datos

Los registros proceden del [catálogo de terremotos del USGS](https://earthquake.usgs.gov/earthquakes/search/).

| Archivo | Registros | Columnas | Periodo |
|---|---:|---:|---|
| `data/query.csv` | 3171 | 22 | 01/01/1970 – 17/11/2026 |
| `data/sismos_limpio.csv` | 2097 | 12 | 01/06/1970 – 17/11/2026 |

El proceso de limpieza conserva los eventos de tipo `earthquake` cuyo campo `place` contiene el texto `Panama`. Este criterio utiliza las descripciones de ubicación del catálogo y no equivale a un filtro exacto por límites territoriales.

Las categorías de magnitud utilizadas en el proyecto son:

| Categoría | Magnitud |
|---|---|
| Leve | 2.5 a menos de 4.0 |
| Moderado | 4.0 a menos de 5.0 |
| Fuerte | 5.0 a menos de 6.0 |
| Mayor | 6.0 o más |

## Estructura del proyecto

```text
algoritmia-vibes/
├── app.py
├── README.md
├── requirements.txt
├── LICENSE
├── .gitignore
├── .env.example
├── .streamlit/
│   └── config.toml
├── assets/
│   └── atlas.css
├── data/
│   ├── query.csv
│   └── sismos_limpio.csv
├── src/
│   ├── __init__.py
│   ├── limpieza.py
│   ├── analisis.py
│   ├── algoritmos.py
│   ├── visualizacion.py
│   └── chatbot.py
├── resultados/
│   ├── estadisticas_descriptivas.csv
│   ├── matriz_correlacion.csv
│   ├── resumen_analisis.json
│   ├── sismos_por_ano.csv
│   ├── sismos_por_categoria.csv
│   ├── sismos_por_decada.csv
│   ├── sismos_por_magtype.csv
│   ├── sismos_por_mes.csv
│   ├── top10_zonas.csv
│   └── top5_sismos_fuertes.csv
└── graficas/
    ├── 01_frecuencia_anual.png
    ├── 02_distribucion_magnitudes.png
    ├── 03_frecuencia_mensual.png
    ├── 04_top10_zonas.png
    ├── 05_profundidad_magnitud.png
    ├── 06_mapa_sismos.png
    ├── 07_matriz_correlacion.png
    └── 08_dashboard_completo.png
```

`app.py` es el punto de entrada de la aplicación. Los módulos del proyecto se encuentran en `src/`, los datos en `data/`, los resultados estadísticos en `resultados/` y las visualizaciones exportadas en `graficas/`. El diseño de la interfaz se define mediante `assets/atlas.css` y `.streamlit/config.toml`.

## Instalación

Se requiere Python 3 y Git. Para descargar el repositorio:

```powershell
git clone https://github.com/profesor003-fundesteam/algoritmia-vibes.git
cd algoritmia-vibes
```

Si el repositorio ya fue clonado mediante GitHub Desktop, abrir una terminal en su carpeta principal.

Crear un entorno virtual:

```powershell
python -m venv .venv
```

Activar el entorno virtual en Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

En Linux o macOS:

```bash
source .venv/bin/activate
```

Instalar las dependencias:

```powershell
python -m pip install -r requirements.txt
```

Si el archivo `requirements.txt` de la copia descargada aún no incluye las dependencias de visualización e interfaz, instalarlas también:

```powershell
python -m pip install streamlit matplotlib seaborn numpy pydeck
```

### Configuración del chatbot

El asistente requiere una clave de API de Gemini válida. Crear un archivo `.env` en la raíz del proyecto a partir de `.env.example`.

En Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

En Linux o macOS:

```bash
cp .env.example .env
```

Editar el archivo `.env` y configurar la variable:

```env
GEMINI_API_KEY=TU_CLAVE_DE_API
```

La clave real no debe escribirse en el código ni publicarse en GitHub. El archivo `.env` se encuentra excluido mediante `.gitignore`. Las funciones de exploración del catálogo, estadísticas y gráficas no requieren una clave de Gemini.

## Ejecución de la aplicación

Desde la raíz del repositorio, con el entorno virtual activado:

```powershell
python -m streamlit run app.py
```

La aplicación se abrirá en el navegador, normalmente en `http://localhost:8501`.

Los datos limpios, los resultados y las gráficas ya están incluidos en el repositorio, por lo que no es necesario regenerarlos para iniciar la aplicación.

### Secciones de la interfaz

| Sección | Funcionalidad |
|---|---|
| Catálogo sísmico | Consulta de registros, filtros y descarga de la selección en CSV. |
| Panorama histórico | Indicadores generales, frecuencia anual, distribución de magnitudes, zonas con más registros y descarga del dashboard. |
| Análisis estadístico | Exploración de gráficas y correlaciones a partir de los filtros seleccionados. |
| Cartografía sísmica | Mapa interactivo de epicentros con información de fecha, ubicación, magnitud y profundidad. |
| Asistente | Chatbot especializado en consultas sobre el catálogo histórico mediante Gemini. |

Los filtros permiten seleccionar el periodo, el rango de magnitud, las categorías y la zona de referencia. Las gráficas correspondientes se generan a partir de los registros seleccionados. El mapa base utiliza CARTO y OpenStreetMap y requiere conexión a Internet. El asistente también requiere conexión a Internet.

## Módulos del proyecto

### 1. Limpieza de datos

`src/limpieza.py` lee el catálogo original, revisa las dimensiones, columnas y valores nulos, convierte las fechas, obtiene el año y el mes, filtra los registros correspondientes a Panamá según el campo `place` y clasifica los eventos por magnitud.

```powershell
python src/limpieza.py
```

Por defecto utiliza `data/query.csv` como entrada y guarda el resultado en `data/sismos_limpio.csv`. También permite indicar ambas rutas mediante argumentos.

### 2. Análisis estadístico

`src/analisis.py` procesa los datos limpios utilizando Pandas y SciPy. Calcula estadísticas descriptivas, frecuencias por periodo, categorías de magnitud, zonas con más registros, eventos de mayor magnitud y correlaciones de Pearson y Spearman.

```powershell
python src/analisis.py
```

Los resultados se guardan en nueve archivos CSV y un archivo JSON dentro de `resultados/`. El JSON reúne las estadísticas que utiliza el asistente.

| Archivo | Contenido |
|---|---|
| `estadisticas_descriptivas.csv` | Estadísticas de las variables numéricas. |
| `matriz_correlacion.csv` | Matriz de correlación de las variables seleccionadas. |
| `sismos_por_ano.csv` | Frecuencia anual. |
| `sismos_por_decada.csv` | Frecuencia y magnitudes por década. |
| `sismos_por_mes.csv` | Distribución mensual. |
| `sismos_por_categoria.csv` | Cantidad y porcentaje por categoría. |
| `sismos_por_magtype.csv` | Frecuencia por tipo de magnitud. |
| `top10_zonas.csv` | Diez zonas de referencia con más registros. |
| `top5_sismos_fuertes.csv` | Cinco eventos de mayor magnitud. |
| `resumen_analisis.json` | Resumen estructurado del análisis. |

### 3. Algoritmos y estructuras de datos

`src/algoritmos.py` aplica los conocimientos del módulo de Python al catálogo sísmico mediante listas, diccionarios, conjuntos y algoritmos implementados en el proyecto.

- Merge Sort: ordenamiento por magnitud.
- Quick Sort: ordenamiento por profundidad.
- Búsqueda binaria: consulta de registros dentro de un rango de magnitud.
- Conjuntos: identificación de zonas únicas.
- Diccionarios: agrupación de registros por zona y clasificación de zonas por categoría de magnitud.

```powershell
python src/algoritmos.py
```

Este módulo presenta un menú interactivo en la consola. Sus algoritmos no se encuentran conectados directamente al menú de Streamlit en esta versión.

### 4. Visualización de datos

`src/visualizacion.py` genera las gráficas mediante Matplotlib, Seaborn y NumPy. Sus funciones pueden utilizarse de forma independiente o desde `app.py`.

```powershell
python src/visualizacion.py
```

El módulo exporta ocho imágenes PNG a la carpeta `graficas/`: frecuencia anual, distribución de magnitudes, frecuencia mensual, zonas con más registros, relación entre profundidad y magnitud, mapa de sismos, matriz de correlación y dashboard completo.

### 5. Chatbot de consulta sísmica

`src/chatbot.py` utiliza la API de Gemini para responder preguntas relacionadas con los datos históricos del proyecto. El asistente recibe el resumen de `resultados/resumen_analisis.json` y puede consultar `data/sismos_limpio.csv` mediante filtros de año, mes, zona y rango de magnitud.

Los cálculos estadísticos se realizan en Python. Gemini interpreta las preguntas y presenta los resultados en lenguaje natural. El asistente cuenta con instrucciones que delimitan su alcance y no tiene acceso a registros en tiempo real ni ofrece predicciones sísmicas.

La aplicación importa las funciones `crear_conversacion()` y `preguntar()` y mantiene la sesión de cada usuario mediante `st.session_state`. Es posible iniciar una nueva conversación desde la interfaz.

El módulo también puede probarse de manera independiente desde la consola:

```powershell
python src/chatbot.py
```

Para finalizar la conversación desde la consola, escribir `salir`.

## Regeneración de datos y resultados

Si se reemplaza el catálogo original, ejecutar los siguientes comandos en este orden antes de reiniciar la aplicación:

```powershell
python src/limpieza.py
python src/analisis.py
python src/visualizacion.py
```

Esto mantiene actualizados el CSV limpio, el resumen estadístico y las gráficas que utiliza la aplicación. El módulo de algoritmos puede ejecutarse por separado.

## Resultados del análisis

De acuerdo con el archivo `resultados/resumen_analisis.json` incluido en el repositorio:

| Indicador | Resultado |
|---|---:|
| Registros analizados | 2097 |
| Magnitud promedio | 4.51 |
| Magnitud máxima | 7.7 |
| Profundidad promedio | 20.0 km |
| Registros de magnitud igual o superior a 5.0 | 375 |
| Año con más registros | 1998 (209 registros) |
| Zona de referencia con más registros | Punta de Burica (384 registros) |
| Correlación de Pearson entre profundidad y magnitud | -0.0345 |
| Correlación de Spearman entre profundidad y magnitud | 0.0517 |

Las correlaciones obtenidas son cercanas a cero. Los resultados no muestran una asociación lineal o monotónica clara entre la profundidad y la magnitud en el conjunto de datos analizado.

### Dashboard general

![Dashboard de actividad sísmica histórica de Panamá](graficas/08_dashboard_completo.png)

## Herramientas utilizadas

| Herramienta | Uso |
|---|---|
| Python | Desarrollo de los módulos, funciones y algoritmos. |
| Pandas | Limpieza, procesamiento y análisis de datos. |
| SciPy | Cálculos estadísticos y correlación de Spearman. |
| NumPy | Operaciones numéricas para las visualizaciones. |
| Matplotlib | Generación y exportación de gráficas. |
| Seaborn | Visualizaciones estadísticas. |
| Streamlit | Desarrollo de la interfaz gráfica. |
| PyDeck | Visualización interactiva de datos geográficos. |
| python-dotenv | Lectura de variables de entorno. |
| Google GenAI | Comunicación con la API de Gemini. |
| CSS y TOML | Estilos y configuración visual de la aplicación. |
| CSV y JSON | Almacenamiento de datos y resultados. |
| Git y GitHub | Control de versiones y colaboración del equipo. |

## Alcance y limitaciones

PanaQuake Analytics tiene un propósito educativo e informativo. Los resultados describen los registros disponibles en el catálogo, cuya cobertura puede variar con el tiempo. Una mayor cantidad de registros no implica necesariamente un mayor riesgo sísmico. El sistema no predice terremotos, no emite alertas en tiempo real y no sustituye evaluaciones profesionales de riesgo.

## Equipo

**Algoritmia Vibes**

Proyecto desarrollado de manera colaborativa como parte del módulo de Python de Samsung Innovation Campus. El trabajo se divide en limpieza de datos, análisis estadístico, visualización, algoritmos y estructuras de datos, e integración de los componentes en la aplicación.

## Licencia

Distribuido bajo la licencia MIT. Consultar el archivo [LICENSE](LICENSE).
