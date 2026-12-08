# LiftSafe - Interfaz y bucle principal: comprobar los datos, calcular, avisar y dibujar.
# El código lleva anotaciones de tipo en funciones, constantes y variables relevantes.
import textwrap
import pygame
import calculos

# Un color es una terna (rojo, verde, azul), cada valor de 0 a 255.
ColorRGB = tuple[int, int, int]

# --- Datos de la escena en unidades reales (kg, m, kN) ------------------
masa_kg: int = 2000
x_a_m: float = 0.0              # posición del punto de izado A
x_b_m: float = 2.0              # posición del punto de izado B
x_g_m: float = 1.0              # posición del centro de gravedad (CG)
altura_gancho_m: float = 1.0    # altura del gancho sobre la carga
capacidad_kn: float = 20.0      # capacidad de cada eslinga (la misma para las dos)
x_izq_carga_m: float = -0.2     # extremo izquierdo de la carga
largo_carga_m: float = 2.4
alto_carga_m: float = 0.6

# --- Límites y pasos de los controles -----------------------------------
MASA_MIN_KG: int = 500
MASA_MAX_KG: int = 5000
PASO_MASA_KG: int = 250
CG_MIN_M: float = x_izq_carga_m                  # el CG puede salirse de A y B, pero no de la carga
CG_MAX_M: float = x_izq_carga_m + largo_carga_m
PASO_CG_M: float = 0.1
ALTURA_MIN_M: float = 0.2
ALTURA_MAX_M: float = 1.6
PASO_ALTURA_M: float = 0.1
CAPACIDAD_MIN_KN: float = 5.0
CAPACIDAD_MAX_KN: float = 60.0
PASO_CAPACIDAD_KN: float = 5.0

# --- Ajustes de la ventana y del dibujo (píxeles) -----------------------
ANCHO_PX: int = 1000
ALTO_PX: int = 640
FOTOGRAMAS_POR_SEGUNDO: int = 60
PIXELES_POR_METRO: int = 200
ORIGEN_X_PX: int = 190        # columna de la ventana donde está x = 0 m
ORIGEN_Y_PX: int = 380        # fila de la ventana donde está el borde superior de la carga
PANEL_X_PX: int = 690         # columna donde empieza el texto de los paneles
CONTROLES_Y0_PX: int = 66     # fila de la ventana donde está el primer control
ALTO_FILA_PX: int = 40        # separación entre controles
LADO_BOTON_PX: int = 30
BOTON_MENOS_X_PX: int = 905
BOTON_MAS_X_PX: int = 945

# --- Colores (rojo, verde, azul) ----------------------------------------
COLOR_FONDO: ColorRGB = (245, 245, 240)
COLOR_PANEL: ColorRGB = (255, 255, 255)
COLOR_CARGA: ColorRGB = (205, 205, 198)
COLOR_LINEA: ColorRGB = (40, 40, 40)
COLOR_TEXTO: ColorRGB = (40, 40, 40)
COLOR_GRIS: ColorRGB = (110, 110, 110)
COLOR_NO_VALIDO: ColorRGB = (150, 150, 150)
COLOR_BOTON: ColorRGB = (235, 235, 230)
COLOR_SELECCION: ColorRGB = (222, 235, 250)
COLOR_CG: ColorRGB = (198, 40, 40)
COLOR_PUNTO: ColorRGB = (31, 95, 168)
COLOR_VERDE: ColorRGB = (46, 125, 50)
COLOR_AMBAR: ColorRGB = (230, 145, 0)
COLOR_ROJO: ColorRGB = (198, 40, 40)


def color_de_estado(estado: str) -> ColorRGB:
    """Devuelve el color que corresponde al estado de una eslinga."""
    if estado == "verde":
        return COLOR_VERDE
    elif estado == "ambar":
        return COLOR_AMBAR
    return COLOR_ROJO


def escribir(superficie: pygame.Surface, fuente: pygame.font.Font, texto: str,
             x_px: float, y_px: float, color: ColorRGB) -> None:
    """Dibuja un texto con su esquina superior izquierda en (x_px, y_px)."""
    imagen_texto: pygame.Surface = fuente.render(texto, True, color)
    superficie.blit(imagen_texto, (x_px, y_px))


def limitar(valor: float, minimo: float, maximo: float) -> float:
    """Devuelve el valor, pero sin salirse del intervalo entre minimo y maximo."""
    return max(minimo, min(maximo, valor))


def y_de_fila(fila: int) -> int:
    """Fila de la ventana (en píxeles) donde está el control número 'fila'."""
    return CONTROLES_Y0_PX + fila * ALTO_FILA_PX


def rectangulo_boton(fila: int, es_mas: bool) -> pygame.Rect:
    """Rectángulo del botón - (es_mas = False) o + (es_mas = True) de un control."""
    y_px: int = y_de_fila(fila) - 4
    if es_mas:
        return pygame.Rect(BOTON_MAS_X_PX, y_px, LADO_BOTON_PX, LADO_BOTON_PX)
    return pygame.Rect(BOTON_MENOS_X_PX, y_px, LADO_BOTON_PX, LADO_BOTON_PX)


def dibujar_boton(superficie: pygame.Surface, rectangulo: pygame.Rect, es_mas: bool) -> None:
    """Dibuja un botón cuadrado con el signo - o + en su interior."""
    pygame.draw.rect(superficie, COLOR_BOTON, rectangulo)
    pygame.draw.rect(superficie, COLOR_LINEA, rectangulo, 2)
    centro_x: int = rectangulo.centerx
    centro_y: int = rectangulo.centery
    pygame.draw.line(superficie, COLOR_LINEA, (centro_x - 7, centro_y), (centro_x + 7, centro_y), 3)
    if es_mas:
        pygame.draw.line(superficie, COLOR_LINEA, (centro_x, centro_y - 7), (centro_x, centro_y + 7), 3)


pygame.init()
pygame.key.set_repeat(300, 50)  # al mantener una tecla pulsada, se repite
pantalla: pygame.Surface = pygame.display.set_mode((ANCHO_PX, ALTO_PX))
pygame.display.set_caption("LiftSafe")
reloj: pygame.time.Clock = pygame.time.Clock()
fuente: pygame.font.Font = pygame.font.SysFont("arial", 22)
fuente_control: pygame.font.Font = pygame.font.SysFont("arial", 20)
fuente_pequena: pygame.font.Font = pygame.font.SysFont("arial", 16)
fuente_negrita: pygame.font.Font = pygame.font.SysFont("arial", 24, bold=True)
fuente_aviso: pygame.font.Font = pygame.font.SysFont("arial", 17, bold=True)

# --- Bucle principal ----------------------------------------------------
seleccionado: int = 0         # control elegido con el teclado: 0 masa, 1 CG, 2 altura, 3 capacidad
ejecutando: bool = True
while ejecutando:
    # 1. Leer los eventos (cerrar, clics, teclas)
    parametro: int = -1       # control que se cambia en este fotograma (-1 = ninguno)
    direccion: int = 0        # -1 = bajar el valor, 1 = subirlo
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            ejecutando = False
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            for fila in range(4):
                if rectangulo_boton(fila, False).collidepoint(evento.pos):
                    seleccionado = fila
                    parametro = fila
                    direccion = -1
                if rectangulo_boton(fila, True).collidepoint(evento.pos):
                    seleccionado = fila
                    parametro = fila
                    direccion = 1
        elif evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_UP:
                seleccionado = max(0, seleccionado - 1)
            elif evento.key == pygame.K_DOWN:
                seleccionado = min(3, seleccionado + 1)
            elif evento.key == pygame.K_LEFT:
                parametro = seleccionado
                direccion = -1
            elif evento.key == pygame.K_RIGHT:
                parametro = seleccionado
                direccion = 1

    # 2. Actualizar el valor que se haya cambiado, siempre dentro de sus límites
    if parametro == 0:
        masa_kg = int(limitar(masa_kg + direccion * PASO_MASA_KG, MASA_MIN_KG, MASA_MAX_KG))
    elif parametro == 1:
        x_g_m = round(limitar(x_g_m + direccion * PASO_CG_M, CG_MIN_M, CG_MAX_M), 1)
    elif parametro == 2:
        altura_gancho_m = round(
            limitar(altura_gancho_m + direccion * PASO_ALTURA_M, ALTURA_MIN_M, ALTURA_MAX_M), 1)
    elif parametro == 3:
        capacidad_kn = limitar(
            capacidad_kn + direccion * PASO_CAPACIDAD_KN, CAPACIDAD_MIN_KN, CAPACIDAD_MAX_KN)

    # 3. Comprobar los datos antes de calcular
    capacidad_n: float = capacidad_kn * 1000
    izado_ok: bool = calculos.izado_valido(x_a_m, x_g_m, x_b_m, altura_gancho_m, capacidad_n)

    # 4. Calcular (todo en unidades del SI) o preparar el aviso si los datos no valen
    if izado_ok:
        peso_n: float = calculos.calcular_peso_n(masa_kg)
        tension_a_n: float = calculos.calcular_tension_a_n(peso_n, x_a_m, x_g_m, x_b_m, altura_gancho_m)
        tension_b_n: float = calculos.calcular_tension_b_n(peso_n, x_a_m, x_g_m, x_b_m, altura_gancho_m)
        angulo_a_grados: float = calculos.calcular_angulo_a_grados(x_a_m, x_g_m, altura_gancho_m)
        angulo_b_grados: float = calculos.calcular_angulo_b_grados(x_g_m, x_b_m, altura_gancho_m)
        porcentaje_a: float = calculos.calcular_porcentaje_capacidad(tension_a_n, capacidad_n)
        porcentaje_b: float = calculos.calcular_porcentaje_capacidad(tension_b_n, capacidad_n)
        color_a: ColorRGB = color_de_estado(calculos.clasificar_eslinga(porcentaje_a))
        color_b: ColorRGB = color_de_estado(calculos.clasificar_eslinga(porcentaje_b))
        texto_tension_a: str = f"{tension_a_n / 1000:.2f} kN  ({porcentaje_a:.0f} % de uso)"
        texto_tension_b: str = f"{tension_b_n / 1000:.2f} kN  ({porcentaje_b:.0f} % de uso)"
        texto_angulo_a: str = f"Ángulo: {angulo_a_grados:.1f}°"
        texto_angulo_b: str = f"Ángulo: {angulo_b_grados:.1f}°"
        explicacion: str = calculos.redactar_explicacion(x_a_m, x_g_m, x_b_m, porcentaje_a, porcentaje_b)
    else:
        color_a = COLOR_NO_VALIDO
        color_b = COLOR_NO_VALIDO
        texto_tension_a = "Sin calcular"
        texto_tension_b = "Sin calcular"
        texto_angulo_a = "Ángulo: —"
        texto_angulo_b = "Ángulo: —"
        explicacion = calculos.EXPLICACION_CG_FUERA

    # 5. Convertir de metros a píxeles (los píxeles solo se usan para dibujar)
    x_gancho_m: float = x_g_m  # el gancho queda en la vertical del CG
    x_a_px: float = ORIGEN_X_PX + x_a_m * PIXELES_POR_METRO
    x_b_px: float = ORIGEN_X_PX + x_b_m * PIXELES_POR_METRO
    x_g_px: float = ORIGEN_X_PX + x_g_m * PIXELES_POR_METRO
    x_gancho_px: float = ORIGEN_X_PX + x_gancho_m * PIXELES_POR_METRO
    # En la pantalla la y crece hacia abajo, por eso la altura se resta.
    y_gancho_px: float = ORIGEN_Y_PX - altura_gancho_m * PIXELES_POR_METRO
    y_g_px: float = ORIGEN_Y_PX + (alto_carga_m / 2) * PIXELES_POR_METRO
    x_carga_px: float = ORIGEN_X_PX + x_izq_carga_m * PIXELES_POR_METRO
    largo_carga_px: float = largo_carga_m * PIXELES_POR_METRO
    alto_carga_px: float = alto_carga_m * PIXELES_POR_METRO

    # 6. Dibujar el fotograma, de atrás hacia delante
    pantalla.fill(COLOR_FONDO)
    rectangulo_carga: tuple[float, float, float, float] = (x_carga_px, ORIGEN_Y_PX, largo_carga_px, alto_carga_px)
    pygame.draw.rect(pantalla, COLOR_CARGA, rectangulo_carga)
    pygame.draw.rect(pantalla, COLOR_LINEA, rectangulo_carga, 3)
    pygame.draw.line(pantalla, color_a, (x_a_px, ORIGEN_Y_PX), (x_gancho_px, y_gancho_px), 5)
    pygame.draw.line(pantalla, color_b, (x_b_px, ORIGEN_Y_PX), (x_gancho_px, y_gancho_px), 5)
    pygame.draw.circle(pantalla, COLOR_PUNTO, (x_a_px, ORIGEN_Y_PX), 8)
    pygame.draw.circle(pantalla, COLOR_PUNTO, (x_b_px, ORIGEN_Y_PX), 8)
    pygame.draw.circle(pantalla, COLOR_LINEA, (x_gancho_px, y_gancho_px), 10, 4)
    pygame.draw.line(pantalla, COLOR_CG, (x_g_px - 10, y_g_px - 10), (x_g_px + 10, y_g_px + 10), 4)
    pygame.draw.line(pantalla, COLOR_CG, (x_g_px - 10, y_g_px + 10), (x_g_px + 10, y_g_px - 10), 4)
    escribir(pantalla, fuente_negrita, "A", x_a_px - 8, ORIGEN_Y_PX + 14, COLOR_TEXTO)
    escribir(pantalla, fuente_negrita, "B", x_b_px - 8, ORIGEN_Y_PX + 14, COLOR_TEXTO)
    escribir(pantalla, fuente_negrita, "CG", x_g_px + 16, y_g_px - 12, COLOR_CG)

    # Explicación, debajo de la escena (el texto largo se reparte en varias líneas)
    escribir(pantalla, fuente_negrita, "Explicación", 30, 524, COLOR_TEXTO)
    y_linea: int = 556
    for linea in textwrap.wrap(explicacion, 64):
        escribir(pantalla, fuente_control, linea, 30, y_linea, COLOR_TEXTO)
        y_linea = y_linea + 26

    # Panel de controles
    pygame.draw.rect(pantalla, COLOR_PANEL, (670, 20, 310, 250))
    pygame.draw.rect(pantalla, COLOR_LINEA, (670, 20, 310, 250), 2)
    escribir(pantalla, fuente_negrita, "Controles", PANEL_X_PX, 30, COLOR_TEXTO)
    pygame.draw.rect(pantalla, COLOR_SELECCION, (678, y_de_fila(seleccionado) - 6, 294, 36))
    escribir(pantalla, fuente_control, f"Masa: {masa_kg} kg", PANEL_X_PX, y_de_fila(0), COLOR_TEXTO)
    escribir(pantalla, fuente_control, f"Posición CG: {x_g_m:.1f} m", PANEL_X_PX, y_de_fila(1), COLOR_TEXTO)
    escribir(pantalla, fuente_control, f"Altura gancho: {altura_gancho_m:.1f} m", PANEL_X_PX, y_de_fila(2), COLOR_TEXTO)
    escribir(pantalla, fuente_control, f"Capacidad: {capacidad_kn:.1f} kN", PANEL_X_PX, y_de_fila(3), COLOR_TEXTO)
    for fila in range(4):
        dibujar_boton(pantalla, rectangulo_boton(fila, False), False)
        dibujar_boton(pantalla, rectangulo_boton(fila, True), True)
    escribir(pantalla, fuente_pequena, "Flechas arriba/abajo: elegir control", PANEL_X_PX, 232, COLOR_GRIS)
    escribir(pantalla, fuente_pequena, "Flechas izquierda/derecha: cambiar", PANEL_X_PX, 250, COLOR_GRIS)

    # Panel de resultados
    pygame.draw.rect(pantalla, COLOR_PANEL, (670, 282, 310, 250))
    pygame.draw.rect(pantalla, COLOR_LINEA, (670, 282, 310, 250), 2)
    escribir(pantalla, fuente_negrita, "Resultados", PANEL_X_PX, 292, COLOR_TEXTO)

    pygame.draw.rect(pantalla, color_a, (PANEL_X_PX, 336, 18, 18))
    escribir(pantalla, fuente_negrita, "Eslinga A", PANEL_X_PX + 30, 332, COLOR_TEXTO)
    escribir(pantalla, fuente, texto_tension_a, PANEL_X_PX, 362, COLOR_TEXTO)
    escribir(pantalla, fuente, texto_angulo_a, PANEL_X_PX, 388, COLOR_TEXTO)

    pygame.draw.rect(pantalla, color_b, (PANEL_X_PX, 440, 18, 18))
    escribir(pantalla, fuente_negrita, "Eslinga B", PANEL_X_PX + 30, 436, COLOR_TEXTO)
    escribir(pantalla, fuente, texto_tension_b, PANEL_X_PX, 466, COLOR_TEXTO)
    escribir(pantalla, fuente, texto_angulo_b, PANEL_X_PX, 492, COLOR_TEXTO)

    # Panel de avisos
    pygame.draw.rect(pantalla, COLOR_PANEL, (670, 542, 310, 82))
    pygame.draw.rect(pantalla, COLOR_LINEA, (670, 542, 310, 82), 2)
    escribir(pantalla, fuente_negrita, "Avisos", PANEL_X_PX, 548, COLOR_TEXTO)
    if izado_ok:
        aviso_a: str = calculos.redactar_aviso("A", porcentaje_a)
        aviso_b: str = calculos.redactar_aviso("B", porcentaje_b)
        y_aviso: int = 576
        if aviso_a != "":
            escribir(pantalla, fuente_aviso, aviso_a, PANEL_X_PX, y_aviso, color_a)
            y_aviso = y_aviso + 22
        if aviso_b != "":
            escribir(pantalla, fuente_aviso, aviso_b, PANEL_X_PX, y_aviso, color_b)
        if aviso_a == "" and aviso_b == "":
            escribir(pantalla, fuente_aviso, "Sin avisos: hay margen", PANEL_X_PX, y_aviso, COLOR_VERDE)
    else:
        escribir(pantalla, fuente_aviso, "CG fuera de A y B", PANEL_X_PX, 576, COLOR_ROJO)
        escribir(pantalla, fuente_aviso, "Izado no válido: sin cálculo", PANEL_X_PX, 598, COLOR_ROJO)

    # 7. Mostrar el fotograma y esperar para mantener 60 fotogramas por segundo
    pygame.display.flip()
    reloj.tick(FOTOGRAMAS_POR_SEGUNDO)

pygame.quit()
