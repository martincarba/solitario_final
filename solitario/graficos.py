import pygame
from constantes import (
    ANCHO, ALTO, VERDE, VERDE_OSCURO, NEGRO, BLANCO, GRIS,
    GRIS_OSCURO, DORADO, ROJO, AZUL, CARTA_ANCHO, CARTA_ALTO,
    SEPARACION_Y, PALOS, VALORES_CARTAS, RUTA_CARTAS, RUTA_REVERSO, RUTA_FONDO
)


def cargar_imagenes() -> dict:
    """
    Carga y escala todas las imagenes del juego (fondo, reverso y 40 cartas).
    """
    imagenes = {}

    fondo = pygame.image.load(RUTA_FONDO)
    imagenes["fondo"] = pygame.transform.scale(fondo, (ANCHO, ALTO))

    reverso = pygame.image.load(RUTA_REVERSO)
    imagenes["reverso"] = pygame.transform.scale(reverso, (CARTA_ANCHO, CARTA_ALTO))

    for palo in PALOS:
        for num in VALORES_CARTAS:
            clave = f"{num}_{palo}"
            ruta = RUTA_CARTAS + clave + ".PNG"
            img = pygame.image.load(ruta)
            imagenes[clave] = pygame.transform.scale(img, (CARTA_ANCHO, CARTA_ALTO))

    return imagenes


def dibujar_texto(pantalla: pygame.Surface, texto: str, tamano: int,
                  color: tuple, x: int, y: int, centrado: bool = True) -> None:
    """
    Funcion generica para renderizar texto en pantalla.
    """
    fuente = pygame.font.SysFont("arial", tamano, bold=True)
    superficie = fuente.render(texto, True, color)
    rect = superficie.get_rect()
    if centrado:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    pantalla.blit(superficie, rect)


def dibujar_boton(pantalla: pygame.Surface, rect: pygame.Rect, texto: str,
                  color_fondo: tuple, color_texto: tuple = BLANCO,
                  tamano_texto: int = 24) -> None:
    """
    Funcion generica para dibujar botones rectangulares con borde y texto centrado.
    """
    pygame.draw.rect(pantalla, color_fondo, rect, border_radius=8)
    pygame.draw.rect(pantalla, BLANCO, rect, 2, border_radius=8)
    dibujar_texto(pantalla, texto, tamano_texto, color_texto, rect.centerx, rect.centery)


def dibujar_ranura(pantalla: pygame.Surface, rect: pygame.Rect,
                   texto: str = "", resaltado: bool = False) -> None:
    """
    Dibuja un espacio vacio para mazo, base o pila del tablero.
    """
    color_borde = DORADO if resaltado else BLANCO
    grosor = 3 if resaltado else 2
    pygame.draw.rect(pantalla, VERDE_OSCURO, rect, border_radius=6)
    pygame.draw.rect(pantalla, color_borde, rect, grosor, border_radius=6)
    if texto != "":
        dibujar_texto(pantalla, texto, 18, GRIS, rect.centerx, rect.centery)


def dibujar_icono_sonido(pantalla: pygame.Surface, rect: pygame.Rect, sonido_activo: bool) -> None:
    """
    Dibuja el boton de silenciar/activar sonido visible en todas las pantallas.
    """
    if sonido_activo:
        dibujar_boton(pantalla, rect, "SONIDO: ON", AZUL, BLANCO, 14)
    else:
        dibujar_boton(pantalla, rect, "SONIDO: OFF", ROJO, BLANCO, 14)


def formatear_tiempo(segundos: int) -> str:
    """
    Convierte una cantidad de segundos a formato MM:SS.
    """
    minutos = segundos // 60
    segs = segundos % 60
    return f"{minutos:02d}:{segs:02d}"


def dibujar_menu(pantalla: pygame.Surface, imagenes: dict, botones: dict, sonido_activo: bool) -> None:
    """
    Dibuja la pantalla del menu principal.
    """
    pantalla.blit(imagenes["fondo"], (0, 0))
    dibujar_texto(pantalla, "SOLITARIO ESPAÑOL", 52, DORADO, ANCHO // 2, 140)
    dibujar_texto(pantalla, "Programacion 1 - UTN", 22, BLANCO, ANCHO // 2, 195)

    dibujar_boton(pantalla, botones["jugar"], "JUGAR", VERDE_OSCURO, BLANCO, 28)
    dibujar_boton(pantalla, botones["ranking"], "VER RANKING", AZUL, BLANCO, 28)
    dibujar_boton(pantalla, botones["salir"], "SALIR", ROJO, BLANCO, 24)
    dibujar_icono_sonido(pantalla, botones["sonido"], sonido_activo)


def dibujar_ranking(pantalla: pygame.Surface, imagenes: dict, ranking: list,
                    botones: dict, sonido_activo: bool) -> None:
    """
    Dibuja la tabla de posiciones ordenada por menor tiempo.
    """
    pantalla.blit(imagenes["fondo"], (0, 0))

    panel = pygame.Rect(180, 90, 640, 500)
    pygame.draw.rect(pantalla, GRIS_OSCURO, panel, border_radius=12)
    pygame.draw.rect(pantalla, DORADO, panel, 3, border_radius=12)

    dibujar_texto(pantalla, "RANKING DE TIEMPOS", 36, DORADO, ANCHO // 2, 140)

    if len(ranking) == 0:
        dibujar_texto(pantalla, "Todavia no hay partidas guardadas.", 24, BLANCO, ANCHO // 2, 320)
    else:
        dibujar_texto(pantalla, "POS", 20, DORADO, 260, 200)
        dibujar_texto(pantalla, "JUGADOR", 20, DORADO, 470, 200)
        dibujar_texto(pantalla, "TIEMPO", 20, DORADO, 700, 200)

        limite = len(ranking)
        if limite > 8:
            limite = 8

        y_fila = 245
        for i in range(limite):
            reg = ranking[i]
            dibujar_texto(pantalla, f"#{i + 1}", 22, BLANCO, 260, y_fila)
            dibujar_texto(pantalla, reg["nombre"], 22, BLANCO, 470, y_fila)
            dibujar_texto(pantalla, formatear_tiempo(reg["tiempo"]), 22, BLANCO, 700, y_fila)
            y_fila += 40

    dibujar_boton(pantalla, botones["volver"], "VOLVER AL MENU", AZUL, BLANCO, 22)
    dibujar_icono_sonido(pantalla, botones["sonido"], sonido_activo)


def obtener_rects_tablero() -> dict:
    """
    Calcula las posiciones base de reserva, descarte, 4 bases y 7 pilas.
    """
    rects = {
        "reserva": pygame.Rect(60, 70, CARTA_ANCHO, CARTA_ALTO),
        "descarte": pygame.Rect(170, 70, CARTA_ANCHO, CARTA_ALTO),
        "bases": [],
        "pilas": []
    }

    for i in range(4):
        x_base = 510 + i * 110
        rects["bases"].append(pygame.Rect(x_base, 70, CARTA_ANCHO, CARTA_ALTO))

    for i in range(7):
        x_pila = 60 + i * 130
        rects["pilas"].append(pygame.Rect(x_pila, 230, CARTA_ANCHO, CARTA_ALTO))

    return rects


def dibujar_tablero(pantalla: pygame.Surface, imagenes: dict, estado: dict,
                    seleccion: dict, tiempo_seg: int, botones: dict,
                    sonido_activo: bool) -> None:
    """
    Dibuja la mesa de juego completa: HUD, reserva, descarte, bases y pilas.
    """
    pantalla.blit(imagenes["fondo"], (0, 0))

    # Barra superior
    dibujar_texto(pantalla, f"Tiempo: {formatear_tiempo(tiempo_seg)}", 24, BLANCO, 130, 32)
    dibujar_boton(pantalla, botones["reiniciar"], "REINICIAR", VERDE_OSCURO, BLANCO, 16)
    dibujar_boton(pantalla, botones["menu_juego"], "MENU", AZUL, BLANCO, 16)
    dibujar_icono_sonido(pantalla, botones["sonido"], sonido_activo)

    rects = obtener_rects_tablero()

    # Mazo de reserva
    rect_res = rects["reserva"]
    if len(estado["reserva"]) > 0:
        pantalla.blit(imagenes["reverso"], rect_res)
        dibujar_texto(pantalla, str(len(estado["reserva"])), 16, BLANCO, rect_res.right - 15, rect_res.bottom - 15)
    else:
        dibujar_ranura(pantalla, rect_res, "VACIO")

    # Descarte
    rect_desc = rects["descarte"]
    if len(estado["descarte"]) > 0:
        carta_top = estado["descarte"][-1]
        clave = f"{carta_top['numero']}_{carta_top['palo']}"
        pantalla.blit(imagenes[clave], rect_desc)
        if seleccion != None and seleccion["tipo"] == "descarte":
            pygame.draw.rect(pantalla, DORADO, rect_desc, 4, border_radius=4)
    else:
        dibujar_ranura(pantalla, rect_desc, "")

    # 4 Bases / Fundaciones
    for i in range(4):
        rect_base = rects["bases"][i]
        base = estado["bases"][i]
        if len(base) > 0:
            carta_top = base[-1]
            clave = f"{carta_top['numero']}_{carta_top['palo']}"
            pantalla.blit(imagenes[clave], rect_base)
        else:
            dibujar_ranura(pantalla, rect_base, "AS")

    # 7 Pilas del tablero
    for i in range(7):
        pila = estado["pilas"][i]
        rect_base_pila = rects["pilas"][i]

        if len(pila) == 0:
            dibujar_ranura(pantalla, rect_base_pila, "12")
        else:
            for j in range(len(pila)):
                carta = pila[j]
                y_carta = rect_base_pila.y + j * SEPARACION_Y
                rect_carta = pygame.Rect(rect_base_pila.x, y_carta, CARTA_ANCHO, CARTA_ALTO)

                if carta["boca_arriba"]:
                    clave = f"{carta['numero']}_{carta['palo']}"
                    pantalla.blit(imagenes[clave], rect_carta)
                else:
                    pantalla.blit(imagenes["reverso"], rect_carta)

                if seleccion != None and seleccion["tipo"] == "pila":
                    if seleccion["indice"] == i and j >= seleccion["carta_idx"]:
                        pygame.draw.rect(pantalla, DORADO, rect_carta, 3, border_radius=4)


def dibujar_victoria(pantalla: pygame.Surface, imagenes: dict, tiempo_final: int,
                     nombre_usuario: str, botones: dict, sonido_activo: bool) -> None:
    """
    Dibuja la pantalla de victoria con caja de texto para guardar el nombre en el ranking.
    """
    pantalla.blit(imagenes["fondo"], (0, 0))

    panel = pygame.Rect(220, 140, 560, 400)
    pygame.draw.rect(pantalla, GRIS_OSCURO, panel, border_radius=12)
    pygame.draw.rect(pantalla, DORADO, panel, 3, border_radius=12)

    dibujar_texto(pantalla, "¡GANASTE!", 46, DORADO, ANCHO // 2, 200)
    dibujar_texto(pantalla, f"Tu tiempo: {formatear_tiempo(tiempo_final)}", 28, BLANCO, ANCHO // 2, 260)
    dibujar_texto(pantalla, "Ingresa tu nombre y presiona Guardar:", 20, BLANCO, ANCHO // 2, 315)

    caja_texto = pygame.Rect(320, 345, 360, 48)
    pygame.draw.rect(pantalla, BLANCO, caja_texto, border_radius=6)
    pygame.draw.rect(pantalla, NEGRO, caja_texto, 2, border_radius=6)
    dibujar_texto(pantalla, nombre_usuario, 24, NEGRO, caja_texto.centerx, caja_texto.centery)

    dibujar_boton(pantalla, botones["guardar"], "GUARDAR EN RANKING", VERDE_OSCURO, BLANCO, 22)
    dibujar_icono_sonido(pantalla, botones["sonido"], sonido_activo)
