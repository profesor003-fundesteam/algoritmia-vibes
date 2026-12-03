import argparse
from pathlib import Path

import pandas as pd


USEFUL_COLUMNS = [
    "time",
    "latitude",
    "longitude",
    "depth",
    "mag",
    "magType",
    "place",
    "type",
    "status",
]
OUTPUT_COLUMNS = [
    "time",
    "ano",
    "mes",
    "mes_nombre",
    "latitude",
    "longitude",
    "depth",
    "mag",
    "magType",
    "place",
    "status",
    "categoria_magnitud",
]
MONTH_NAMES = [
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
]


def main():
    raiz = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Limpia el CSV de sismos y guarda los registros de Panamá."
    )
    parser.add_argument(
        "input_csv",
        nargs="?",
        type=Path,
        default=raiz / "data" / "query.csv",
        help="CSV crudo (por defecto: query.csv junto a este script)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=raiz / "data" / "sismos_limpio.csv",
        help="Ruta del CSV limpio (por defecto: sismos_limpio.csv junto al script)",
    )
    args = parser.parse_args()

    df = pd.read_csv(args.input_csv)
    print("Dimensiones originales:", df.shape)
    print("Columnas originales:", df.columns.tolist())
    print("Primeras filas:")
    print(df.head())

    print("\nNulos por columna:")
    print(df.isnull().sum())

    missing_columns = sorted(set(USEFUL_COLUMNS) - set(df.columns))
    if missing_columns:
        raise ValueError(f"Faltan columnas requeridas: {missing_columns}")

    df = df[USEFUL_COLUMNS].copy()
    df["time"] = pd.to_datetime(df["time"])
    df["ano"] = df["time"].dt.year
    df["mes"] = df["time"].dt.month
    df["mes_nombre"] = df["mes"].map(lambda month: MONTH_NAMES[month - 1])

    df = df[df["type"] == "earthquake"]
    df = df[df["place"].str.contains("Panama", na=False)]

    df["categoria_magnitud"] = pd.cut(
        df["mag"],
        bins=[2.5, 4.0, 5.0, 6.0, float("inf")],
        labels=["Leve", "Moderado", "Fuerte", "Mayor"],
        right=False,
    )
    df = df[OUTPUT_COLUMNS]

    print("\nDimensiones después de filtrar sismos de Panamá:", df.shape)
    print("\nInformación del DataFrame limpio:")
    df.info()
    print("\nEstadísticas descriptivas:")
    print(df.describe())

    args.output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.output, index=False)
    print(f"\nDataFrame limpio guardado en: {args.output}")


if __name__ == "__main__":
    main()
