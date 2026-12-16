import pygame
from pygame import mixer
from constantes import ANCHO, ALTO, FPS, TITULO, RUTA_MUSICA, CARTA_ANCHO, CARTA_ALTO, SEPARACION_Y
from complementarias import leer_ranking, guardar_ranking
from logica import iniciar_partida, sacar_carta_reserva, mover_cartas, verificar_victoria
from graficos import (
    cargar_imagenes, dibujar_menu, dibujar_ranking,
    dibujar_tablero, dibujar_victoria, obtener_rects_tablero
)


def crear_botones() -> dict:
    """
    Define los rectangulos de todos los botones del juego.
    """
    botones = {
        "jugar": pygame.Rect(375, 290, 250, 60),
        "ranking": pygame.Rect(375, 375, 250, 60),
        "salir": pygame.Rect(400, 465, 200, 50),
        "volver": pygame.Rect(375, 615, 250, 50),
        "reiniciar": pygame.Rect(610, 12, 110, 38),
        "menu_juego": pygame.Rect(730, 12, 95, 38),
        "sonido": pygame.Rect(840, 12, 130, 38),
        "guardar": pygame.Rect(350, 430, 300, 55)
    }
    return botones


def alternar_sonido(sonido_activo: bool) -> bool:
    """
    Pausa o reanuda la musica de fondo segun el estado actual.
    """
    if sonido_activo:
        mixer.music.pause()
        return False
    else:
        mixer.music.unpause()
        return True


def manejar_click_tablero(pos: tuple, estado: dict, seleccion: dict) -> dict:
    """
    Procesa los clics sobre el mazo, descarte, bases y pilas durante la partida.
    Retorna la nueva seleccion activa (o None).
    """
    rects = obtener_rects_tablero()

    # 1. Click en mazo de reserva
    if rects["reserva"].collidepoint(pos):
        sacar_carta_reserva(estado)
        return None

    # 2. Click en descarte
    if rects["descarte"].collidepoint(pos):
        if len(estado["descarte"]) > 0:
            return {"tipo": "descarte", "indice": 0, "carta_idx": len(estado["descarte"]) - 1}
        return None

    # 3. Click en alguna de las 4 bases
    for i in range(4):
        if rects["bases"][i].collidepoint(pos):
            if seleccion != None:
                mover_cartas(
                    estado,
                    seleccion["tipo"],
                    seleccion["indice"],
                    seleccion["carta_idx"],
                    "base",
                    i
                )
            return None

    # 4. Click en alguna de las 7 pilas del tablero
    for i in range(7):
        pila = estado["pilas"][i]
        rect_base_pila = rects["pilas"][i]

        if len(pila) == 0:
            if rect_base_pila.collidepoint(pos):
                if seleccion != None:
                    mover_cartas(
                        estado,
                        seleccion["tipo"],
                        seleccion["indice"],
                        seleccion["carta_idx"],
                        "pila",
                        i
                    )
                return None
        else:
            # Recorremos de arriba hacia abajo (la ultima carta tiene prioridad visual)
            for j in range(len(pila) - 1, -1, -1):
                y_carta = rect_base_pila.y + j * SEPARACION_Y
                rect_carta = pygame.Rect(rect_base_pila.x, y_carta, CARTA_ANCHO, CARTA_ALTO)

                if rect_carta.collidepoint(pos):
                    if seleccion == None:
                        if pila[j]["boca_arriba"]:
                            return {"tipo": "pila", "indice": i, "carta_idx": j}
                        return None
                    else:
                        exito = mover_cartas(
                            estado,
                            seleccion["tipo"],
                            seleccion["indice"],
                            seleccion["carta_idx"],
                            "pila",
                            i
                        )
                        if not exito and pila[j]["boca_arriba"]:
                            return {"tipo": "pila", "indice": i, "carta_idx": j}
                        return None

    return None


def main() -> None:
    pygame.init()
    mixer.init()

    pantalla = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption(TITULO)

    mixer.music.load(RUTA_MUSICA)
    mixer.music.play(-1)
    mixer.music.set_volume(0.4)
    sonido_activo = True

    imagenes = cargar_imagenes()
    botones = crear_botones()
    reloj = pygame.time.Clock()

    estado_pantalla = "menu"
    estado_juego = None
    seleccion = None
    tiempo_inicio = 0
    tiempo_final = 0
    nombre_usuario = ""
    ranking_cache = []

    ejecutar = True
    while ejecutar:
        reloj.tick(FPS)

        tiempo_actual = 0
        if estado_pantalla == "jugando":
            tiempo_actual = (pygame.time.get_ticks() - tiempo_inicio) // 1000

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                ejecutar = False

            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                pos = evento.pos

                # Boton de silenciar disponible en todas las pantallas
                if botones["sonido"].collidepoint(pos):
                    sonido_activo = alternar_sonido(sonido_activo)

                elif estado_pantalla == "menu":
                    if botones["jugar"].collidepoint(pos):
                        estado_juego = iniciar_partida()
                        seleccion = None
                        tiempo_inicio = pygame.time.get_ticks()
                        estado_pantalla = "jugando"
                    elif botones["ranking"].collidepoint(pos):
                        ranking_cache = leer_ranking()
                        estado_pantalla = "ranking"
                    elif botones["salir"].collidepoint(pos):
                        ejecutar = False

                elif estado_pantalla == "ranking":
                    if botones["volver"].collidepoint(pos):
                        estado_pantalla = "menu"

                elif estado_pantalla == "jugando":
                    if botones["menu_juego"].collidepoint(pos):
                        estado_pantalla = "menu"
                    elif botones["reiniciar"].collidepoint(pos):
                        estado_juego = iniciar_partida()
                        seleccion = None
                        tiempo_inicio = pygame.time.get_ticks()
                    else:
                        seleccion = manejar_click_tablero(pos, estado_juego, seleccion)
                        if verificar_victoria(estado_juego):
                            tiempo_final = (pygame.time.get_ticks() - tiempo_inicio) // 1000
                            nombre_usuario = ""
                            estado_pantalla = "victoria"

                elif estado_pantalla == "victoria":
                    if botones["guardar"].collidepoint(pos):
                        guardar_ranking(nombre_usuario, tiempo_final)
                        ranking_cache = leer_ranking()
                        estado_pantalla = "ranking"

            elif evento.type == pygame.KEYDOWN and estado_pantalla == "victoria":
                if evento.key == pygame.K_BACKSPACE:
                    nombre_usuario = nombre_usuario[:-1]
                elif evento.key == pygame.K_RETURN:
                    guardar_ranking(nombre_usuario, tiempo_final)
                    ranking_cache = leer_ranking()
                    estado_pantalla = "ranking"
                else:
                    if len(nombre_usuario) < 15 and evento.unicode.isprintable():
                        nombre_usuario += evento.unicode

        if estado_pantalla == "menu":
            dibujar_menu(pantalla, imagenes, botones, sonido_activo)
        elif estado_pantalla == "ranking":
            dibujar_ranking(pantalla, imagenes, ranking_cache, botones, sonido_activo)
        elif estado_pantalla == "jugando":
            dibujar_tablero(pantalla, imagenes, estado_juego, seleccion, tiempo_actual, botones, sonido_activo)
        elif estado_pantalla == "victoria":
            dibujar_victoria(pantalla, imagenes, tiempo_final, nombre_usuario, botones, sonido_activo)

        pygame.display.flip()

    pygame.quit()



main()
