# algoritmia-vibes

## Proyecto 1: limpieza de datos de sismos en Panamá

Script en Python que limpia un catálogo de sismos en formato CSV y guarda los registros de Panamá.

## Estructura

```
.
├── Proyecto1/
│   ├── data/
│   │   └── query.csv        # Datos crudos
│   └── src/
│       └── 01_limpieza.py   # Script de limpieza
├── requirements.txt
├── .gitignore
└── LICENSE
```

## Datos

`query.csv` tiene 3171 registros y 22 columnas, con fechas entre 1970 y noviembre de 2026 y magnitudes entre 2.5 y 7.7. Las columnas siguen el formato de exportación del catálogo de sismos del [USGS](https://earthquake.usgs.gov/earthquakes/search/).

## Instalación

Requiere Python 3. Desde la raíz del repositorio:

```powershell
python -m venv .venv
```

```powershell
.venv\Scripts\Activate.ps1
```

En Linux o macOS se activa con `source .venv/bin/activate`.

```powershell
pip install -r requirements.txt
```

## Uso

Desde la raíz del repositorio:

```powershell
python Proyecto1/src/01_limpieza.py Proyecto1/data/query.csv -o Proyecto1/data/sismos_limpio.csv
```

Hay que indicar la ruta de entrada, porque sin argumentos el script busca `query.csv` en `Proyecto1/src/`. Si se omite `-o`, el resultado se guarda en esa misma carpeta.

## Qué hace el script

1. Muestra las dimensiones, las columnas, las primeras filas y los nulos del archivo original.
2. Verifica que existan las columnas requeridas.
3. Convierte `time` a fecha y agrega las columnas `ano`, `mes` y `mes_nombre`.
4. Conserva solo los registros de tipo `earthquake` cuyo campo `place` contiene "Panama".
5. Clasifica cada sismo según su magnitud.
6. Muestra un resumen y guarda el CSV limpio.

Con los datos incluidos, el resultado tiene 2097 filas y 12 columnas.

| Categoría | Magnitud (`mag`) |
|-----------|------------------|
| Leve      | 2.5 a menos de 4.0 |
| Moderado  | 4.0 a menos de 5.0 |
| Fuerte    | 5.0 a menos de 6.0 |
| Mayor     | 6.0 o más |

## Columnas del resultado

`time`, `ano`, `mes`, `mes_nombre`, `latitude`, `longitude`, `depth`, `mag`, `magType`, `place`, `status`, `categoria_magnitud`

## Licencia

Distribuido bajo la licencia MIT. Ver [LICENSE](LICENSE).
