"""
03_algoritmos.py
Algoritmos y estructuras de datos aplicados al análisis de sismos en Panamá.

Contenido:
    * Merge Sort   → ordena sismos por magnitud
    * Quick Sort   → ordena sismos por profundidad
    * Búsqueda binaria → encuentra sismos dentro de un rango de magnitud
    * Diccionarios y Sets → agrupan y filtran zonas únicas afectadas
"""

import csv
from pathlib import Path


# ══════════════════════════════════════════════════════════════
#  CARGA DE DATOS
# ══════════════════════════════════════════════════════════════

def cargar_sismos(ruta):
    """Lee el CSV limpio y devuelve una lista de diccionarios.
    Convierte los campos numéricos a float para poder operar con ellos."""
    sismos = []
    with open(ruta, encoding="utf-8") as f:
        lector = csv.DictReader(f)
        for fila in lector:
            fila["mag"] = float(fila["mag"])
            fila["depth"] = float(fila["depth"])
            fila["latitude"] = float(fila["latitude"])
            fila["longitude"] = float(fila["longitude"])
            sismos.append(fila)
    return sismos


# ══════════════════════════════════════════════════════════════
#  MERGE SORT (ordena por magnitud)
#  Divide la lista a la mitad recursivamente, ordena cada mitad
#  y luego las fusiona comparando elemento por elemento.
#  Complejidad: O(n log n)
# ══════════════════════════════════════════════════════════════

def merge_sort(lista, clave="mag"):
    """Ordena una lista de diccionarios con Merge Sort según la clave dada."""
    # Caso base: una lista de 0 o 1 elementos ya está ordenada
    if len(lista) <= 1:
        return lista

    # Paso 1: dividir la lista en dos mitades
    medio = len(lista) // 2
    izquierda = merge_sort(lista[:medio], clave)
    derecha = merge_sort(lista[medio:], clave)

    # Paso 2: fusionar ambas mitades ordenadamente
    return _merge(izquierda, derecha, clave)


def _merge(izq, der, clave):
    """Fusiona dos listas ordenadas en una sola lista ordenada."""
    resultado = []
    i = j = 0

    # Comparar elemento a elemento y agregar el menor
    while i < len(izq) and j < len(der):
        if izq[i][clave] <= der[j][clave]:
            resultado.append(izq[i])
            i += 1
        else:
            resultado.append(der[j])
            j += 1

    # Agregar los elementos restantes
    resultado.extend(izq[i:])
    resultado.extend(der[j:])
    return resultado


# ══════════════════════════════════════════════════════════════
#  QUICK SORT (ordena por profundidad)
#  Escoge un pivote, particiona los elementos en menores,
#  iguales y mayores, y ordena recursivamente cada grupo.
#  Complejidad promedio: O(n log n)
# ══════════════════════════════════════════════════════════════

def quick_sort(lista, clave="depth"):
    """Ordena una lista de diccionarios con Quick Sort según la clave dada."""
    # Caso base
    if len(lista) <= 1:
        return lista

    # Elegir el pivote (elemento central)
    pivote = lista[len(lista) // 2][clave]

    # Particionar en tres grupos
    menores = [x for x in lista if x[clave] < pivote]
    iguales = [x for x in lista if x[clave] == pivote]
    mayores = [x for x in lista if x[clave] > pivote]

    # Ordenar recursivamente y concatenar
    return quick_sort(menores, clave) + iguales + quick_sort(mayores, clave)


# ══════════════════════════════════════════════════════════════
#  BÚSQUEDA BINARIA POR RANGO DE MAGNITUD
#  Sobre la lista ya ordenada, localiza en O(log n) los índices
#  donde comienza y termina el rango [mag_min, mag_max].
# ══════════════════════════════════════════════════════════════

def busqueda_binaria_limite(lista_ordenada, valor, lado="izquierdo"):
    """Encuentra el índice del primer elemento >= valor (izquierdo)
    o del primer elemento > valor (derecho)."""
    lo, hi = 0, len(lista_ordenada)

    while lo < hi:
        mid = (lo + hi) // 2
        mag = lista_ordenada[mid]["mag"]

        # Si buscamos el límite derecho, incluimos los iguales al valor
        if mag < valor or (lado == "derecho" and mag == valor):
            lo = mid + 1
        else:
            hi = mid

    return lo


def buscar_por_rango_magnitud(lista_ordenada, mag_min, mag_max):
    """Devuelve los sismos cuya magnitud está en [mag_min, mag_max].
    La lista debe estar previamente ordenada por magnitud."""
    inicio = busqueda_binaria_limite(lista_ordenada, mag_min, "izquierdo")
    fin = busqueda_binaria_limite(lista_ordenada, mag_max, "derecho")
    return lista_ordenada[inicio:fin]


# ══════════════════════════════════════════════════════════════
#  DICCIONARIOS Y SETS PARA AGRUPAR ZONAS
#  - Set: colección sin duplicados → zonas únicas
#  - Diccionario: mapea cada zona a su lista de sismos
# ══════════════════════════════════════════════════════════════

def extraer_zona(place):
    """Extrae la localidad de referencia del campo 'place'.
    Ejemplo: '39 km WSW of Jaqué, Panama' → 'Jaqué'"""
    if " of " in place:
        parte = place.split(" of ", 1)[1]
        if "," in parte:
            return parte.rsplit(",", 1)[0].strip()
        return parte.strip()
    return place.strip()


def agrupar_por_zona(sismos):
    """Agrupa sismos en un diccionario {zona: [lista de sismos]}."""
    zonas = {}
    for s in sismos:
        zona = extraer_zona(s["place"])
        if zona not in zonas:
            zonas[zona] = []
        zonas[zona].append(s)
    return zonas


def zonas_unicas(sismos):
    """Retorna un set con todas las zonas sin repetir."""
    return {extraer_zona(s["place"]) for s in sismos}


def zonas_por_categoria(sismos):
    """Crea un diccionario {categoría: set de zonas únicas}.
    Permite ver qué zonas se ven afectadas por cada nivel de magnitud."""
    cat_zonas = {}
    for s in sismos:
        cat = s["categoria_magnitud"]
        zona = extraer_zona(s["place"])
        if cat not in cat_zonas:
            cat_zonas[cat] = set()
        cat_zonas[cat].add(zona)
    return cat_zonas


# ══════════════════════════════════════════════════════════════
#  MENÚ INTERACTIVO
# ══════════════════════════════════════════════════════════════

def titulo(texto):
    """Imprime un encabezado decorado para cada sección."""
    print(f"\n{'═' * 60}")
    print(f"  {texto}")
    print(f"{'═' * 60}")


def mostrar_menu():
    """Muestra las opciones disponibles al usuario."""
    print(f"\n╔{'═' * 58}╗")
    print(f"║{'ALGORITMOS Y ESTRUCTURAS — Sismos de Panamá':^58}║")
    print(f"╠{'═' * 58}╣")
    print(f"║  1 │ Merge Sort      ► Ordenar por magnitud              ║")
    print(f"║  2 │ Quick Sort      ► Ordenar por profundidad           ║")
    print(f"║  3 │ Búsqueda binaria ► Buscar por rango de magnitud     ║")
    print(f"║  4 │ Set             ► Ver zonas únicas                  ║")
    print(f"║  5 │ Diccionario     ► Top 10 zonas con más sismos       ║")
    print(f"║  6 │ Dict + Set      ► Zonas por categoría               ║")
    print(f"║  7 │ Ejecutar todo                                       ║")
    print(f"║  0 │ Salir                                               ║")
    print(f"╚{'═' * 58}╝")


def opcion_merge_sort(sismos):
    """Ejecuta Merge Sort y muestra los extremos de magnitud."""
    titulo("MERGE SORT ► Sismos ordenados por magnitud")
    ordenados = merge_sort(sismos, clave="mag")

    print("\n  5 de menor magnitud:")
    for s in ordenados[:5]:
        print(f"    mag = {s['mag']:.1f}  │  {s['place']}")

    print("\n  5 de mayor magnitud:")
    for s in ordenados[-5:]:
        print(f"    mag = {s['mag']:.1f}  │  {s['place']}")

    return ordenados


def opcion_quick_sort(sismos):
    """Ejecuta Quick Sort y muestra los extremos de profundidad."""
    titulo("QUICK SORT ► Sismos ordenados por profundidad")
    ordenados = quick_sort(sismos, clave="depth")

    print("\n  5 más superficiales:")
    for s in ordenados[:5]:
        print(f"    {s['depth']:6.1f} km  │  mag {s['mag']:.1f}  │  {s['place']}")

    print("\n  5 más profundos:")
    for s in ordenados[-5:]:
        print(f"    {s['depth']:6.1f} km  │  mag {s['mag']:.1f}  │  {s['place']}")


def opcion_busqueda_binaria(ordenados_mag):
    """Pide un rango al usuario y busca sismos con búsqueda binaria."""
    titulo("BÚSQUEDA BINARIA ► Buscar por rango de magnitud")
    try:
        mag_min = float(input("  Magnitud mínima: "))
        mag_max = float(input("  Magnitud máxima: "))
    except ValueError:
        print("  ⚠ Error: ingresa valores numéricos.")
        return

    # Corregir si el usuario invirtió los valores
    if mag_min > mag_max:
        mag_min, mag_max = mag_max, mag_min

    resultados = buscar_por_rango_magnitud(ordenados_mag, mag_min, mag_max)
    print(f"\n  Encontrados: {len(resultados)} sismos entre {mag_min} y {mag_max}\n")

    for s in resultados[:15]:
        print(f"    mag = {s['mag']:.1f}  │  {s['place']}")
    if len(resultados) > 15:
        print(f"\n    ... y {len(resultados) - 15} más")


def opcion_zonas_unicas(sismos):
    """Muestra todas las zonas únicas usando un set."""
    titulo("SET ► Zonas únicas afectadas por sismos")
    zonas = zonas_unicas(sismos)
    print(f"\n  Total de zonas únicas: {len(zonas)}\n")
    for z in sorted(zonas):
        print(f"    ● {z}")


def opcion_agrupar_zonas(sismos):
    """Muestra el top 10 de zonas con más sismos usando un diccionario."""
    titulo("DICCIONARIO ► Top 10 zonas con más sismos")
    agrupados = agrupar_por_zona(sismos)
    top = sorted(agrupados.items(), key=lambda x: len(x[1]), reverse=True)

    print()
    for i, (zona, lista) in enumerate(top[:10], 1):
        barra = "█" * (len(lista) // 10)
        print(f"    {i:>2}. {zona:<30} {len(lista):>4} sismos  {barra}")


def opcion_zonas_categoria(sismos):
    """Muestra zonas por categoría usando diccionario + set."""
    titulo("DICCIONARIO + SET ► Zonas por categoría de magnitud")
    cat_z = zonas_por_categoria(sismos)

    for cat in ["Leve", "Moderado", "Fuerte", "Mayor"]:
        if cat in cat_z:
            print(f"\n  ◆ {cat} ({len(cat_z[cat])} zonas):")
            for z in sorted(cat_z[cat]):
                print(f"      ● {z}")


# ══════════════════════════════════════════════════════════════
#  PROGRAMA PRINCIPAL
# ══════════════════════════════════════════════════════════════

def main():
    # Cargar datos desde el CSV
    ruta = Path(__file__).resolve().parent.parent / "data" / "sismos_limpio.csv"
    sismos = cargar_sismos(ruta)
    print(f"\n  ✔ Datos cargados: {len(sismos)} sismos de Panamá")

    # Pre-ordenar por magnitud para la búsqueda binaria
    ordenados_mag = merge_sort(sismos, clave="mag")

    while True:
        mostrar_menu()
        opcion = input("\n  ► Selecciona una opción: ").strip()

        if opcion == "1":
            ordenados_mag = opcion_merge_sort(sismos)
        elif opcion == "2":
            opcion_quick_sort(sismos)
        elif opcion == "3":
            opcion_busqueda_binaria(ordenados_mag)
        elif opcion == "4":
            opcion_zonas_unicas(sismos)
        elif opcion == "5":
            opcion_agrupar_zonas(sismos)
        elif opcion == "6":
            opcion_zonas_categoria(sismos)
        elif opcion == "7":
            opcion_merge_sort(sismos)
            opcion_quick_sort(sismos)
            opcion_busqueda_binaria(ordenados_mag)
            opcion_zonas_unicas(sismos)
            opcion_agrupar_zonas(sismos)
            opcion_zonas_categoria(sismos)
        elif opcion == "0":
            print("\n  ¡Hasta luego!\n")
            break
        else:
            print("\n  ⚠ Opción no válida. Intenta de nuevo.")

        input("\n  Presiona Enter para volver al menú...")


if __name__ == "__main__":
    main()
