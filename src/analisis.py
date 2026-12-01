import argparse
import json
from pathlib import Path

import pandas as pd

CATEGORIAS = ["Leve", "Moderado", "Fuerte", "Mayor"]  #de menor a mayor magnitud
MESES = [
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
]


def titulo(texto):
    print("\n" + "=" * 60)
    print(texto)
    print("=" * 60)


def extraer_zona(lugares):
    #extrae el nombre de referencia del lugar, sin la distancia ni la dirección
    #si no coincide con el formato, conserva el texto original
    zona = lugares.str.extract(r"\bof\s+(.+),\s*[^,]+$")[0]
    return zona.fillna(lugares).str.strip()


def interpretar_correlacion(coeficiente):
    fuerza = abs(coeficiente)  #valor absoluto del coeficiente

    if fuerza < 0.1:
        return "Correlación prácticamente nula, no hay relación lineal clara entre profundidad y magnitud."

    if fuerza < 0.3:
        nivel = "débil"
    elif fuerza < 0.5:
        nivel = "moderada"
    else:
        nivel = "fuerte"

    sentido = "más profundo, más fuerte" if coeficiente > 0 else "más profundo, más débil"
    return f"Correlación {nivel} ({sentido})."


def cargar_datos(ruta_csv):
    datos = pd.read_csv(ruta_csv)

    #formato para leer fechas con y sin fracciones de segundo
    datos["time"] = pd.to_datetime(datos["time"], utc=True, format="ISO8601")

    #mantiene las categorías ordenadas de menor a mayor magnitud
    datos["categoria_magnitud"] = pd.Categorical(
        datos["categoria_magnitud"], categories=CATEGORIAS, ordered=True
    )

    #agrupa los lugares por su nombre de referencia
    datos["zona"] = extraer_zona(datos["place"])
    return datos


def analizar_generales(datos, carpeta):
    titulo("Estadísticas generales")
    print("Total de sismos:", len(datos))
    print(datos[["mag", "depth"]].describe().round(2))

    #guarda las estadísticas descriptivas de magnitud, profundidad y coordenadas
    datos[["mag", "depth", "latitude", "longitude"]].describe().round(3).to_csv(
        carpeta / "estadisticas_descriptivas.csv"
    )

    return {
        "total_sismos": len(datos),
        "rango_fechas": {
            "desde": str(datos["time"].min().date()),
            "hasta": str(datos["time"].max().date()),
        },
        "magnitud": {
            "min": float(datos["mag"].min()),
            "max": float(datos["mag"].max()),
            "promedio": round(float(datos["mag"].mean()), 2),
            "mediana": round(float(datos["mag"].median()), 2),
        },
        "profundidad_km": {
            "min": float(datos["depth"].min()),
            "max": float(datos["depth"].max()),
            "promedio": round(float(datos["depth"].mean()), 2),
            "mediana": round(float(datos["depth"].median()), 2),
        },
    }


def analizar_categorias(datos, carpeta):
    titulo("Análisis por categoría de magnitud")
    total_sismos = len(datos)

    #incluye todas las categorías aunque alguna no tenga registros
    cantidades = datos["categoria_magnitud"].value_counts().reindex(CATEGORIAS).fillna(0).astype(int)
    tabla = pd.DataFrame({
        "cantidad": cantidades,
        "porcentaje": (cantidades / total_sismos * 100).round(2),
    })
    print(tabla)
    tabla.to_csv(carpeta / "sismos_por_categoria.csv")

    #el primer registro del top 5 es el de mayor magnitud
    cinco_mayores = datos.nlargest(5, "mag")[["time", "place", "mag", "depth"]].copy()
    cinco_mayores["time"] = cinco_mayores["time"].dt.strftime("%Y-%m-%d")
    print("\nTop 5 sismos más fuertes:")
    print(cinco_mayores.to_string(index=False))
    cinco_mayores.to_csv(carpeta / "top5_sismos_fuertes.csv", index=False)

    #cantidad de sismos de magnitud 5 o más y promedio anual de registros
    cantidad_magnitud_5 = int((datos["mag"] >= 5.0).sum())
    anios_cubiertos = int(datos["ano"].max() - datos["ano"].min() + 1)
    promedio_anual_m5 = round(cantidad_magnitud_5 / anios_cubiertos, 2)
    print(f"\nSismos de magnitud >= 5.0: {cantidad_magnitud_5} (~{promedio_anual_m5} por año)")

    return {
        "por_categoria": tabla.to_dict(orient="index"),
        "top5_sismos_fuertes": cinco_mayores.to_dict(orient="records"),
        "sismo_maximo": cinco_mayores.iloc[0].to_dict(),
        "sismos_mag_5_o_mas": {"cantidad": cantidad_magnitud_5, "promedio_por_ano": promedio_anual_m5},
    }


def analizar_por_ano(datos, carpeta):
    titulo("Análisis por año y por década")

    #reindex incluye los años sin registros con valor 0
    anios = range(int(datos["ano"].min()), int(datos["ano"].max()) + 1)
    por_ano = datos.groupby("ano").size().reindex(anios, fill_value=0).rename("sismos")
    print(por_ano.describe().round(2))
    print("Año con más sismos:", por_ano.idxmax(), "con", por_ano.max())
    print("Año con menos sismos:", por_ano.idxmin(), "con", por_ano.min())
    print("Promedio por año:", round(por_ano.mean(), 2))
    por_ano.to_csv(carpeta / "sismos_por_ano.csv")

    #la división entera permite obtener el inicio de cada década
    decada = (datos["ano"] // 10) * 10
    por_decada = datos.groupby(decada).agg(
        sismos=("mag", "size"),
        mag_promedio=("mag", "mean"),
        mag_maxima=("mag", "max"),
    ).round(2).rename_axis("decada")
    print("\nPor década:")
    print(por_decada)
    por_decada.to_csv(carpeta / "sismos_por_decada.csv")

    return {
        "por_ano": {
            "mas_sismos": {"ano": int(por_ano.idxmax()), "cantidad": int(por_ano.max())},
            "menos_sismos": {"ano": int(por_ano.idxmin()), "cantidad": int(por_ano.min())},
            "promedio": round(float(por_ano.mean()), 2),
            "nota": "El último año puede estar incompleto y el catálogo cambia su cobertura con el tiempo.",
        },
        "por_decada": {str(decada_numero): estadisticas for decada_numero, estadisticas in por_decada.to_dict(orient="index").items()},
    }


def analizar_por_mes(datos, carpeta):
    #suma los registros de cada mes sin distinguir el año
    titulo("Análisis por mes")

    por_mes = datos.groupby("mes").size().reindex(range(1, 13), fill_value=0)
    por_mes.index = MESES  #reemplaza los números por nombres de meses
    por_mes = por_mes.rename("sismos")
    print(por_mes)
    print("Mes con más sismos:", por_mes.idxmax(), "con", por_mes.max())
    print("Mes con menos sismos:", por_mes.idxmin(), "con", por_mes.min())
    por_mes.to_csv(carpeta / "sismos_por_mes.csv")

    return {
        "por_mes": {
            "mas_sismos": {"mes": por_mes.idxmax(), "cantidad": int(por_mes.max())},
            "menos_sismos": {"mes": por_mes.idxmin(), "cantidad": int(por_mes.min())},
        }
    }


def analizar_por_zona(datos, carpeta):
    titulo("Análisis por zona geográfica")

    por_zona = (
        datos.groupby("zona")
        .agg(sismos=("mag", "size"), mag_promedio=("mag", "mean"), mag_maxima=("mag", "max"))
        .round(2)
        .sort_values("sismos", ascending=False)
    )
    diez_zonas = por_zona.head(10)
    print(diez_zonas)
    diez_zonas.to_csv(carpeta / "top10_zonas.csv")

    return {
        "top10_zonas": diez_zonas.reset_index().to_dict(orient="records"),
        "lugares_unicos_place": int(datos["place"].nunique()),  #descripciones originales
        "zonas_unicas": int(datos["zona"].nunique()),           #nombres agrupados
    }


def analizar_correlacion(datos, carpeta):
    titulo("Correlación profundidad vs magnitud")

    #pearson mide la relación lineal y spearman la relación monotónica
    pearson = float(datos["depth"].corr(datos["mag"]))
    spearman = float(datos["depth"].corr(datos["mag"], method="spearman"))
    interpretacion = interpretar_correlacion(pearson)
    print(f"Pearson : {pearson:.4f}")
    print(f"Spearman: {spearman:.4f}")
    print(interpretacion)

    #matriz que utilizará el rol 3 para el heatmap
    datos[["mag", "depth", "latitude", "longitude"]].corr().round(4).to_csv(
        carpeta / "matriz_correlacion.csv"
    )

    return {
        "correlacion_profundidad_magnitud": {
            "pearson": round(pearson, 4),
            "spearman": round(spearman, 4),
            "interpretacion": interpretacion,
        }
    }


def analizar_magtype(datos, carpeta):
    titulo("Tipos de magnitud (magType)")

    por_tipo = datos["magType"].value_counts()
    print(por_tipo)
    por_tipo.to_csv(carpeta / "sismos_por_magtype.csv")

    return {
        "magtype": {
            "tipos_distintos": int(por_tipo.size),
            "mas_comun": por_tipo.idxmax(),
            "conteo": {tipo: int(cantidad) for tipo, cantidad in por_tipo.items()},
        }
    }


def imprimir_resumen_final(resumen):
    titulo("Resumen final")
    fechas = resumen["rango_fechas"]
    magnitud = resumen["magnitud"]
    profundidad = resumen["profundidad_km"]
    zona_principal = resumen["top10_zonas"][0]

    print(f"- {resumen['total_sismos']} sismos entre {fechas['desde']} y {fechas['hasta']}")
    print(f"- Magnitud: mín {magnitud['min']}, máx {magnitud['max']}, promedio {magnitud['promedio']}")
    print(f"- Profundidad: mín {profundidad['min']} km, máx {profundidad['max']} km, promedio {profundidad['promedio']} km")
    print(f"- Año con más sismos: {resumen['por_ano']['mas_sismos']['ano']} "
          f"({resumen['por_ano']['mas_sismos']['cantidad']})")
    print(f"- Mes con más sismos: {resumen['por_mes']['mas_sismos']['mes']}")
    print(f"- Zona con más sismos: {zona_principal['zona']} ({zona_principal['sismos']})")
    print(f"- Correlación profundidad-magnitud (Pearson): "
          f"{resumen['correlacion_profundidad_magnitud']['pearson']}")


def main():
    #rutas por defecto del proyecto
    raiz = Path(__file__).resolve().parent.parent  #carpeta del proyecto

    analizador = argparse.ArgumentParser(description="Análisis estadístico de sismos de Panamá.")
    analizador.add_argument("input_csv", nargs="?", type=Path,
                        default=raiz / "data" / "sismos_limpio.csv",
                        help="CSV limpio (por defecto data/sismos_limpio.csv)")
    analizador.add_argument("-o", "--output-dir", type=Path,
                        default=raiz / "resultados",
                        help="Carpeta de resultados (por defecto resultados/)")
    argumentos = analizador.parse_args()
    carpeta = argumentos.output_dir
    carpeta.mkdir(parents=True, exist_ok=True)


    titulo("Carga de datos limpios")
    datos = cargar_datos(argumentos.input_csv)
    print("Dimensiones:", datos.shape)
    print("Columnas:", datos.columns.tolist())

    #reúne los resultados de cada análisis en un diccionario
    resumen = {}
    resumen.update(analizar_generales(datos, carpeta))
    resumen.update(analizar_categorias(datos, carpeta))
    resumen.update(analizar_por_ano(datos, carpeta))
    resumen.update(analizar_por_mes(datos, carpeta))
    resumen.update(analizar_por_zona(datos, carpeta))
    resumen.update(analizar_correlacion(datos, carpeta))
    resumen.update(analizar_magtype(datos, carpeta))

    #guarda el resumen para las consultas del chatbot
    imprimir_resumen_final(resumen)

    ruta_json = carpeta / "resumen_analisis.json"
    with open(ruta_json, "w", encoding="utf-8") as archivo:
        json.dump(resumen, archivo, ensure_ascii=False, indent=2, default=str)
    print(f"\nResultados guardados en: {carpeta}")


if __name__ == "__main__":
    main()