import random
from constantes import PALOS, VALORES_CARTAS, RUTA_CARTAS


def crear_carta(palo: str, num: int) -> dict:
    """
    Crea el diccionario de una carta española con sus atributos logicos.
    """
    carta = {}
    carta["palo"] = palo
    carta["numero"] = num
    carta["ruta"] = RUTA_CARTAS + str(num) + "_" + palo + ".PNG"
    carta["boca_arriba"] = False
    return carta


def crear_mazo() -> list:
    """
    Genera las 40 cartas de la baraja española.
    """
    cartas = []
    for palo in PALOS:
        for num in VALORES_CARTAS:
            carta_nueva = crear_carta(palo, num)
            cartas.append(carta_nueva)
    return cartas


def barajar_mazo(mazo: list) -> list:
    """
    Mezcla las cartas del mazo de forma aleatoria.
    """
    random.shuffle(mazo)
    return mazo


def iniciar_partida() -> dict:
    """
    Prepara el estado inicial del tablero: 7 pilas, 4 bases vacias,
    mazo de reserva y descarte.
    """
    mazo = barajar_mazo(crear_mazo())
    pilas = [[], [], [], [], [], [], []]

    indice = 0
    for i in range(7):
        for j in range(i + 1):
            carta = mazo[indice]
            if j == i:
                carta["boca_arriba"] = True
            else:
                carta["boca_arriba"] = False
            pilas[i].append(carta)
            indice += 1

    reserva = []
    for k in range(indice, len(mazo)):
        mazo[k]["boca_arriba"] = False
        reserva.append(mazo[k])

    bases = [[], [], [], []]
    descarte = []

    estado = {
        "pilas": pilas,
        "bases": bases,
        "reserva": reserva,
        "descarte": descarte
    }
    return estado


def obtener_indice_valor(numero: int) -> int:
    """
    Devuelve la posicion del numero en la baraja española (0 a 9).
    Sirve para validar escaleras sin 8 ni 9 (ej: 7 seguido de 10).
    """
    for i in range(len(VALORES_CARTAS)):
        if VALORES_CARTAS[i] == numero:
            return i
    return -1


def puede_mover_a_pila(carta: dict, pila_destino: list) -> bool:
    """
    Valida si una carta se puede colocar en una pila del tablero:
    - Pila vacia: solo acepta un 12 (Rey).
    - Pila con cartas: debe ser de distinto palo y un valor menor en la escala.
    """
    if len(pila_destino) == 0:
        return carta["numero"] == 12

    ultima = pila_destino[-1]
    if ultima["boca_arriba"] == False:
        return False

    distinto_palo = carta["palo"] != ultima["palo"]
    idx_carta = obtener_indice_valor(carta["numero"])
    idx_ultima = obtener_indice_valor(ultima["numero"])
    es_descendente = (idx_carta == idx_ultima - 1)

    return distinto_palo and es_descendente


def puede_mover_a_base(carta: dict, base_destino: list) -> bool:
    """
    Valida si una carta se puede colocar en una base (fundacion):
    - Base vacia: solo acepta un 1 (As).
    - Base con cartas: mismo palo y orden ascendente.
    """
    if len(base_destino) == 0:
        return carta["numero"] == 1

    ultima = base_destino[-1]
    mismo_palo = carta["palo"] == ultima["palo"]
    idx_carta = obtener_indice_valor(carta["numero"])
    idx_ultima = obtener_indice_valor(ultima["numero"])
    es_ascendente = (idx_carta == idx_ultima + 1)

    return mismo_palo and es_ascendente


def sacar_carta_reserva(estado: dict) -> None:
    """
    Saca una carta de la reserva hacia el descarte.
    Si la reserva esta vacia, recicla el descarte boca abajo.
    """
    reserva = estado["reserva"]
    descarte = estado["descarte"]

    if len(reserva) > 0:
        carta = reserva.pop()
        carta["boca_arriba"] = True
        descarte.append(carta)
    elif len(descarte) > 0:
        while len(descarte) > 0:
            carta = descarte.pop()
            carta["boca_arriba"] = False
            reserva.append(carta)


def voltear_ultima_carta(pila: list) -> None:
    """
    Si la pila quedo con una carta boca abajo en la cima, la da vuelta.
    """
    if len(pila) > 0:
        if pila[-1]["boca_arriba"] == False:
            pila[-1]["boca_arriba"] = True


def mover_cartas(estado: dict, origen_tipo: str, origen_idx: int,
                 carta_idx: int, destino_tipo: str, destino_idx: int) -> bool:
    """
    Intenta mover una carta (o subpila de cartas boca arriba) desde el origen
    hacia el destino. Devuelve True si el movimiento fue valido.
    """
    if origen_tipo == "descarte":
        if len(estado["descarte"]) == 0:
            return False
        cartas_a_mover = [estado["descarte"][-1]]
    elif origen_tipo == "pila":
        pila_origen = estado["pilas"][origen_idx]
        if carta_idx < 0 or carta_idx >= len(pila_origen):
            return False
        if pila_origen[carta_idx]["boca_arriba"] == False:
            return False
        cartas_a_mover = pila_origen[carta_idx:]
    else:
        return False

    carta_base_mov = cartas_a_mover[0]

    if destino_tipo == "base":
        if len(cartas_a_mover) != 1:
            return False
        base_dest = estado["bases"][destino_idx]
        if puede_mover_a_base(carta_base_mov, base_dest):
            if origen_tipo == "descarte":
                estado["descarte"].pop()
            else:
                estado["pilas"][origen_idx] = estado["pilas"][origen_idx][:carta_idx]
                voltear_ultima_carta(estado["pilas"][origen_idx])
            base_dest.append(carta_base_mov)
            return True

    elif destino_tipo == "pila":
        if origen_tipo == "pila" and origen_idx == destino_idx:
            return False
        pila_dest = estado["pilas"][destino_idx]
        if puede_mover_a_pila(carta_base_mov, pila_dest):
            if origen_tipo == "descarte":
                estado["descarte"].pop()
            else:
                estado["pilas"][origen_idx] = estado["pilas"][origen_idx][:carta_idx]
                voltear_ultima_carta(estado["pilas"][origen_idx])
            for c in cartas_a_mover:
                pila_dest.append(c)
            return True

    return False


def verificar_victoria(estado: dict) -> bool:
    """
    Retorna True si las 4 bases tienen las 10 cartas cada una (40 cartas en total).
    """
    total = 0
    for base in estado["bases"]:
        total += len(base)
    return total == 40