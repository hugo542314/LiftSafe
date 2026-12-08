# LiftSafe - Cálculos de estática para un izado con dos eslingas.
# Este archivo no usa Pygame: solo hace cuentas.
# Unidades: masa en kg, posiciones y alturas en m, fuerzas en N, ángulos en grados.
# Cada función lleva anotaciones de tipo en sus parámetros y en lo que devuelve.
import math

GRAVEDAD_M_S2: float = 9.81
UMBRAL_AMBAR_PORCENTAJE: float = 80.0    # a partir de aquí se avisa de que queda poco margen
UMBRAL_ROJO_PORCENTAJE: float = 100.0    # por encima, la eslinga supera su capacidad


def calcular_peso_n(masa_kg: float) -> float:
    """Peso de la carga en newtons: masa por gravedad."""
    return masa_kg * GRAVEDAD_M_S2


def calcular_reaccion_a_n(peso_n: float, x_a_m: float, x_g_m: float, x_b_m: float) -> float:
    """Parte vertical de la fuerza de la eslinga A (regla de la palanca)."""
    distancia_b_m: float = x_b_m - x_g_m
    largo_m: float = x_b_m - x_a_m
    return peso_n * distancia_b_m / largo_m


def calcular_reaccion_b_n(peso_n: float, x_a_m: float, x_g_m: float, x_b_m: float) -> float:
    """Parte vertical de la fuerza de la eslinga B (regla de la palanca)."""
    distancia_a_m: float = x_g_m - x_a_m
    largo_m: float = x_b_m - x_a_m
    return peso_n * distancia_a_m / largo_m


def calcular_fuerza_horizontal_n(peso_n: float, x_a_m: float, x_g_m: float, x_b_m: float,
                                 altura_m: float) -> float:
    """Parte horizontal de la fuerza de las eslingas (es la misma en las dos)."""
    distancia_a_m: float = x_g_m - x_a_m
    distancia_b_m: float = x_b_m - x_g_m
    largo_m: float = x_b_m - x_a_m
    return peso_n * distancia_a_m * distancia_b_m / (altura_m * largo_m)


def calcular_tension_a_n(peso_n: float, x_a_m: float, x_g_m: float, x_b_m: float,
                         altura_m: float) -> float:
    """Tensión total de la eslinga A: se combinan su parte vertical y la horizontal."""
    vertical_n: float = calcular_reaccion_a_n(peso_n, x_a_m, x_g_m, x_b_m)
    horizontal_n: float = calcular_fuerza_horizontal_n(peso_n, x_a_m, x_g_m, x_b_m, altura_m)
    return math.sqrt(horizontal_n ** 2 + vertical_n ** 2)


def calcular_tension_b_n(peso_n: float, x_a_m: float, x_g_m: float, x_b_m: float,
                         altura_m: float) -> float:
    """Tensión total de la eslinga B: se combinan su parte vertical y la horizontal."""
    vertical_n: float = calcular_reaccion_b_n(peso_n, x_a_m, x_g_m, x_b_m)
    horizontal_n: float = calcular_fuerza_horizontal_n(peso_n, x_a_m, x_g_m, x_b_m, altura_m)
    return math.sqrt(horizontal_n ** 2 + vertical_n ** 2)


def calcular_angulo_a_grados(x_a_m: float, x_g_m: float, altura_m: float) -> float:
    """Ángulo de la eslinga A con la horizontal, en grados."""
    distancia_a_m: float = x_g_m - x_a_m
    return math.degrees(math.atan2(altura_m, distancia_a_m))


def calcular_angulo_b_grados(x_g_m: float, x_b_m: float, altura_m: float) -> float:
    """Ángulo de la eslinga B con la horizontal, en grados."""
    distancia_b_m: float = x_b_m - x_g_m
    return math.degrees(math.atan2(altura_m, distancia_b_m))


def calcular_porcentaje_capacidad(tension_n: float, capacidad_n: float) -> float:
    """Qué porcentaje de su capacidad está usando una eslinga."""
    return tension_n / capacidad_n * 100


def clasificar_eslinga(porcentaje: float) -> str:
    """Devuelve 'verde', 'ambar' o 'rojo' según el porcentaje de capacidad usado."""
    if porcentaje > UMBRAL_ROJO_PORCENTAJE:
        return "rojo"
    elif porcentaje > UMBRAL_AMBAR_PORCENTAJE:
        return "ambar"
    return "verde"


def izado_valido(x_a_m: float, x_g_m: float, x_b_m: float, altura_m: float,
                 capacidad_n: float) -> bool:
    """Dice si los datos permiten calcular (CG entre A y B, altura y capacidad positivas)."""
    if x_a_m >= x_b_m:
        return False
    if x_g_m < x_a_m or x_g_m > x_b_m:
        return False
    if altura_m <= 0 or capacidad_n <= 0:
        return False
    return True


def eslinga_mas_cargada(x_a_m: float, x_g_m: float, x_b_m: float) -> str:
    """Devuelve 'A' o 'B' según qué punto de izado esté más cerca del CG, o 'ninguna' si está centrado."""
    distancia_a_m: float = x_g_m - x_a_m
    distancia_b_m: float = x_b_m - x_g_m
    if abs(distancia_a_m - distancia_b_m) < 0.05:
        return "ninguna"
    elif distancia_a_m < distancia_b_m:
        return "A"
    return "B"


def redactar_aviso(nombre: str, porcentaje: float) -> str:
    """Texto de aviso de una eslinga, o texto vacío si está en verde."""
    estado: str = clasificar_eslinga(porcentaje)
    if estado == "rojo":
        return f"Eslinga {nombre}: sobrecarga ({porcentaje:.0f} %)"
    elif estado == "ambar":
        return f"Eslinga {nombre}: poco margen ({porcentaje:.0f} %)"
    return ""


EXPLICACION_CG_FUERA: str = "El CG está fuera de A y B: no hay equilibrio y la carga volcaría. Debe quedar entre A y B."


def redactar_explicacion(x_a_m: float, x_g_m: float, x_b_m: float, porcentaje_a: float,
                         porcentaje_b: float) -> str:
    """Frase que explica el reparto de la carga y qué hacer si queda poco margen."""
    mas_cargada: str = eslinga_mas_cargada(x_a_m, x_g_m, x_b_m)
    texto: str
    if mas_cargada == "ninguna":
        texto = "El CG está centrado: las dos eslingas soportan la misma tensión."
    elif mas_cargada == "A":
        texto = "La eslinga A está más cerca del CG, por eso soporta más tensión que la B."
    else:
        texto = "La eslinga B está más cerca del CG, por eso soporta más tensión que la A."
    estado: str = clasificar_eslinga(max(porcentaje_a, porcentaje_b))
    if estado == "rojo":
        texto = texto + " Alguna supera su capacidad: sube el gancho, reduce la masa o usa eslingas más fuertes."
    elif estado == "ambar":
        texto = texto + " Queda poco margen: conviene subir el gancho o reducir la masa."
    else:
        texto = texto + " Las dos trabajan con margen."
    return texto
