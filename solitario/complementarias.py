from constantes import ARCHIVO_RANKING


def ordenar_por_burbujeo(lista: list) -> list:
    """
    Recorre una lista de registros de ranking y ordena elementos adyacentes
    por tiempo de menor a mayor usando Bubble Sort Mejorado.
    """
    if type(lista) != list:
        print("El parametro que recibe la funcion debe ser una lista")
        return []

    n = len(lista)

    for i in range(n):
        intercambio = False

        for j in range(0, n - i - 1):
            if lista[j]["tiempo"] > lista[j + 1]["tiempo"]:
                intercambio = True
                menor = lista[j + 1]
                lista[j + 1] = lista[j]
                lista[j] = menor

        if intercambio == False:
            break

    return lista


def leer_ranking(ruta_archivo: str = ARCHIVO_RANKING) -> list:
    """
    Lee el archivo CSV de ranking y devuelve una lista de diccionarios ordenada por tiempo.
    Si el archivo no existe todavia, devuelve una lista vacia.
    """
    ranking = []

    try:
        archivo = open(ruta_archivo, "r", encoding="utf-8")
        lineas = archivo.readlines()
        archivo.close()
    except FileNotFoundError:
        return ranking

    for i in range(len(lineas)):
        linea = lineas[i].strip()
        if linea == "" or (i == 0 and linea.startswith("nombre,")):
            continue

        partes = linea.split(",")
        if len(partes) >= 2:
            nombre = partes[0].strip()
            tiempo_str = partes[1].strip()
            if tiempo_str.isdigit():
                registro = {
                    "nombre": nombre,
                    "tiempo": int(tiempo_str)
                }
                ranking.append(registro)

    return ordenar_por_burbujeo(ranking)


def guardar_ranking(nombre: str, tiempo: int, ruta_archivo: str = ARCHIVO_RANKING) -> None:
    """
    Agrega un nuevo resultado al ranking, lo ordena por tiempo y lo guarda en el CSV.
    """
    nombre_limpio = nombre.replace(",", "").strip()
    if nombre_limpio == "":
        nombre_limpio = "Jugador"

    ranking = leer_ranking(ruta_archivo)
    ranking.append({"nombre": nombre_limpio, "tiempo": tiempo})
    ranking = ordenar_por_burbujeo(ranking)

    archivo = open(ruta_archivo, "w", encoding="utf-8")
    archivo.write("nombre,tiempo\n")
    for registro in ranking:
        linea = f"{registro['nombre']},{registro['tiempo']}\n"
        archivo.write(linea)
    archivo.close()
