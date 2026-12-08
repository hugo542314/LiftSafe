# LiftSafe

**Simulador didáctico de izado de cargas con dos eslingas**

Proyecto extra voluntario · Fundamentos de Informática · Grado en Ingeniería Mecánica · Universidad de Oviedo · Curso 2026–2027

- **Autor:** Hugo Novo
- **Repositorio:** <https://github.com/hugo542314/LiftSafe>
- **Versión:** 1.0 (funcional)

---

## 1. Problema

Al izar una carga con un gancho y dos eslingas, la tensión que soporta cada eslinga no es evidente. Depende del peso, de la posición del centro de gravedad (CG), de la posición de los puntos de izado y de la altura del gancho. Si el gancho queda bajo, las eslingas se acercan a la horizontal y su tensión crece mucho. Si el CG está cerca de uno de los puntos de izado, esa eslinga carga más que la otra. Una mala estimación puede sobrecargar una eslinga.

LiftSafe permite variar esos datos y ver al instante la tensión de cada eslinga frente a su capacidad.

## 2. Objetivos

**Objetivo general.** Desarrollar en Python 3, con gráficos 2D en Pygame, una herramienta didáctica que calcule y represente la tensión de cada eslinga en un izado estático con dos eslingas.

**Objetivos específicos.**

1. Calcular reacciones, tensiones y ángulos con fórmulas de estática que se puedan comprobar a mano.
2. Representar la maniobra en 2D y permitir modificar la masa, la posición del CG, la altura del gancho y la capacidad de las eslingas.
3. Avisar cuando el izado no es válido o cuando una eslinga supera su capacidad.
4. Entregar una versión funcional que pueda ejecutarse desde cero siguiendo estas instrucciones.

## 3. Funcionalidades

**Versión 1.0 (implementada)**

- Escena 2D con la carga, el CG, los puntos de izado A y B, el gancho y las dos eslingas.
- Cuatro controles: masa, posición del CG, altura del gancho y capacidad de las eslingas (la misma para las dos). Se manejan con los botones − y + (ratón) o con el teclado: las flechas arriba y abajo eligen el control, las flechas izquierda y derecha cambian su valor, y al mantener una tecla pulsada el valor sigue cambiando.
- Rangos de los controles:

  | Control | Mínimo | Máximo | Paso |
  |---|---|---|---|
  | Masa | 500 kg | 5000 kg | 250 kg |
  | Posición del CG | −0,2 m | 2,2 m | 0,1 m |
  | Altura del gancho | 0,2 m | 1,6 m | 0,1 m |
  | Capacidad de cada eslinga | 5 kN | 60 kN | 5 kN |

- Resultados en tiempo real para cada eslinga: tensión en kN, porcentaje de uso de su capacidad y ángulo con la horizontal.
- Eslingas coloreadas según el porcentaje de uso: verde hasta el 80 %, ámbar entre el 80 % y el 100 %, y rojo por encima del 100 %.
- Comprobación de los datos antes de calcular: si el CG queda fuera de los puntos de izado A y B, no se calcula, las eslingas se muestran en gris y se avisa.
- Avisos por eslinga («sobrecarga» o «poco margen») y una frase explicativa que cambia con los datos.

**Posible ampliación (no incluida en la versión 1.0):** curva tensión–ángulo con el punto de trabajo actual marcado.

## 4. Diseño

### 4.1 Bocetos iniciales

#### Boceto 1: planteamiento del problema

![Boceto 1: planteamiento del problema](docs/img/boceto_1_problemas.png)

Se formula un modelo bidimensional (vista lateral) para analizar el izado estático de una carga de masa `m` y peso `W`, suspendida de un gancho mediante dos eslingas ancladas en los puntos A y B. Por equilibrio, el sistema se alinea de modo que la vertical del gancho pasa por el centro de gravedad (CG) de la carga. A partir de esta configuración, el boceto identifica dos situaciones críticas en maniobras reales:

- **Altura de gancho reducida (`h` baja):** al bajar demasiado el gancho, las eslingas quedan casi horizontales (ángulos α y β muy pequeños) y las tensiones `T_A` y `T_B` se disparan.
- **Excentricidad del CG:** cuando el CG se desplaza hacia un extremo (por ejemplo, cerca de A), se rompe la simetría del reparto y la eslinga más cercana al CG soporta una parte mucho mayor del peso (`T_A` > `T_B`).

Para resolverlo, el programa debe responder a cuatro cuestiones:

1. **Cálculo de tensiones:** determinar el esfuerzo que soporta cada eslinga (`T_A` y `T_B`).
2. **Sensibilidad a la altura:** evaluar cómo aumentan las tensiones al disminuir la altura `h` del gancho.
3. **Asimetría:** calcular el desequilibrio de cargas entre las dos eslingas cuando el CG no coincide con el punto medio entre A y B.
4. **Verificación de seguridad:** determinar cuándo una eslinga supera su capacidad máxima admisible.

#### Boceto 2: elección de LiftSafe frente a las alternativas

![Boceto 2: ideas iniciales](docs/img/boceto_2_ideas.png)

LiftSafe se eligió frente a las otras cuatro ideas evaluadas (BrakeTemp: temperatura de los frenos en una bajada larga; DriveSizer: motor y reductor para una cinta o un elevador; TolStack: holgura de un montaje al sumar tolerancias; MECHSIM 2D: engranajes y relación de velocidades) con cuatro criterios:

- **Problema real de seguridad:** aborda una necesidad real del izado de cargas y de la prevención de accidentes, lo que da al proyecto una aplicación práctica.
- **Física comprobable a mano:** el modelo estático de equilibrio de fuerzas permite verificar con cálculos propios los resultados del programa. El cálculo de tensiones no depende de tablas empíricas: la capacidad de cada eslinga es un dato que introduce el usuario.
- **Demostración inmediata en directo:** al ser visual, permite mostrar en tiempo real cómo cambian las tensiones y el estado de las eslingas al variar los parámetros.
- **Viable en tres semanas:** el alcance es realista para implementar el cálculo, la interfaz y las pruebas en el plazo disponible.

#### Boceto 3: elección de la distribución de la ventana

![Boceto 3: posibles soluciones](docs/img/boceto_3_soluciones.png)

Se eligió la opción A frente a la B por ergonomía visual, aprovechamiento de la pantalla y coherencia con la geometría del sistema:

- **Prioridad a la altura de la escena:** representar un izado exige altura para ver a buena escala el gancho, la inclinación de las eslingas, la carga y los vectores de fuerza. La opción A dedica toda la altura de la ventana a la escena; la B la comprime en una franja superior y el dibujo queda pequeño.
- **Adecuación a pantallas anchas:** las pantallas de portátil son anchas, así que la escena a la izquierda deja espacio a la derecha para apilar los controles (masa, posición del CG, altura del gancho y capacidad), los resultados (ángulos α y β, tensiones `T_A` y `T_B` en kN y porcentaje de capacidad) y los avisos de sobrecarga.
- **Claridad frente a saturación:** la opción B reúne tres bloques apretados en una sola fila. La A mantiene los datos y las alertas siempre visibles a la derecha, junto al código de colores de las eslingas (verde, ámbar y rojo según su nivel de carga). El único compromiso asumido es un panel lateral más estrecho, con letra algo más pequeña.

### 4.2 Diagramas UML y estructura

Los diagramas se hicieron antes de programar y se revisaron al terminar la versión 1.0 para que coincidan con el código. Sus archivos editables, en formato `.drawio`, están en `docs/diagramas/`.

**Diagrama de actividades (funcionamiento).** Describe lo que hace el programa en cada vuelta del bucle principal: leer los eventos, actualizar los parámetros, comprobar que los datos son válidos, calcular las tensiones y compararlas con la capacidad (o preparar el aviso si el izado no es válido), dibujar y refrescar la pantalla. El bucle se repite mientras la variable `ejecutando` sea verdadera.

![Diagrama de actividades](docs/img/uml_actividades.png)

**Diagrama de componentes (estructura).** Muestra cómo se organiza el código. `main.py` (interfaz) usa `calculos.py` (modelo de estática) y las bibliotecas `pygame` y `textwrap`; `calculos.py` usa `math`; `pruebas.py` comprueba `calculos.py`. Así el cálculo físico queda separado del dibujo.

![Diagrama de componentes](docs/img/uml_componentes.png)

**Estructura de archivos.**

```
LiftSafe/
├── README.md
├── requirements.txt
├── src/
│   ├── main.py        interfaz y bucle principal
│   ├── calculos.py    modelo de estática
│   └── pruebas.py     pruebas automáticas
├── docs/
│   ├── documentacion.pdf  esta documentación en PDF
│   ├── diagramas/         diagramas UML editables (.drawio)
│   └── img/               bocetos, diagramas y capturas (imágenes)
└── presentacion/
    └── pechakucha.pdf     presentación PechaKucha (20 × 20 s)
```

### 4.3 Modelo de cálculo

Hipótesis del modelo: sistema 2D y estático; el gancho queda en la vertical del CG (condición de equilibrio); la carga se mantiene horizontal; las eslingas son rectas, sin peso propio y con la longitud necesaria en cada caso.

```
Datos de entrada:  m (kg) · x_A, x_B, x_G (m) · h (m) · capacidad (kN)
Peso:              W = m · g                  con g = 9,81 m/s²
Distancias:        d_A = x_G − x_A     d_B = x_B − x_G     L = x_B − x_A
Verticales:        V_A = W · d_B / L   V_B = W · d_A / L
Horizontal:        H = W · d_A · d_B / (h · L)
Tensiones:         T_A = √(H² + V_A²)  T_B = √(H² + V_B²)
Ángulos:           α = atan(h / d_A)   β = atan(h / d_B)     (con la horizontal)
Uso de capacidad:  porcentaje = T / capacidad · 100
Izado válido si:   x_A ≤ x_G ≤ x_B, x_A < x_B, h > 0 y capacidad > 0
```

Las ecuaciones aplican las condiciones de equilibrio de los apuntes de Mecánica y Termodinámica (ver la sección 8):

- La carga es un sistema indeformable en equilibrio, así que la resultante y el momento de las fuerzas exteriores son nulos (tema 5, ecuación 20). Tomando momentos respecto de B se obtiene `V_A` (regla de la palanca), y respecto de A, `V_B`.
- Cada eslinga tira en su propia dirección, así que su componente horizontal es `H = V_A · d_A / h`. Por el equilibrio horizontal, `ΣFx = 0` (tema 3, ecuación 7), es la misma en las dos eslingas.
- Por la condición de momento nulo, el gancho queda en la vertical del CG: sobre el conjunto de carga y eslingas solo actúan el peso y la fuerza del gancho, y dos fuerzas solo se equilibran si están en la misma recta.

En el caso simétrico (`d_A = d_B = L/2`) resulta `T = (W/2) / sen α`, que se comprueba a mano.

En la ventana, A está en x = 0 m y B en x = 2 m. La eslinga más cercana al CG es siempre la de mayor tensión, porque tiene mayor componente vertical.

### 4.4 Decisiones tomadas

- **Lenguaje y gráficos:** Python 3 con Pygame para los gráficos 2D, como permite el pliego.
- **Diseño por funciones, sin clases:** las clases todavía no se han estudiado en la asignatura.
- **Tipado explícito:** todas las funciones llevan anotaciones de tipo en sus parámetros y en lo que devuelven (por ejemplo, `def calcular_peso_n(masa_kg: float) -> float`). Las constantes y las variables relevantes siguen el formato `variable: tipo = valor`, como `masa_kg: int = 2000`. Los colores usan el tipo `ColorRGB`, una terna de enteros. No se repite la anotación al reasignar una variable ni se anotan las variables de los bucles (apartado 2.7 del pliego).
- **Cálculo separado del dibujo:** `calculos.py` no usa Pygame; `main.py` se ocupa de la ventana. Así el cálculo se puede probar por separado.
- **Unidades:** el cálculo trabaja en unidades del SI (kg, m, N); los resultados se muestran en kN y en porcentaje. Los metros y los píxeles se mantienen separados: los datos físicos están en metros y solo se convierten a píxeles (200 px por metro) para dibujar.
- **Interfaz:** botones + y − dibujados con Pygame y atajos de teclado.
- **Datos siempre acotados:** cada control tiene un rango, de modo que la altura y la capacidad nunca son cero. El CG puede salirse de A y B, pero no de la carga, para poder mostrar el aviso de izado no válido.
- **Umbrales de aviso:** ámbar por encima del 80 % de la capacidad y rojo por encima del 100 %. El 100 % es la capacidad indicada por el usuario; el 80 % es un criterio de diseño.
- **Consejos de la explicación:** solo se aconsejan acciones que siempre reducen la tensión (subir el gancho, reducir la masa o usar eslingas más fuertes), porque mover el CG puede subir o bajar la tensión según la altura del gancho.
- **Elección del proyecto y de la distribución de la ventana:** ver los bocetos 2 y 3.

## 5. Instrucciones de ejecución

Requisitos: Python 3.12 o 3.13 (64 bits) y Git. La biblioteca Pygame 2.6.1 (fijada en `requirements.txt`) tiene versiones precompiladas para esas versiones de Python.

**Windows (PowerShell)**

```
git clone https://github.com/hugo542314/LiftSafe.git
cd LiftSafe
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python src\main.py
```

**Linux o macOS** (no probado por el autor)

```
git clone https://github.com/hugo542314/LiftSafe.git
cd LiftSafe
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python src/main.py
```

**Manejo.** Con el ratón, se hace clic en los botones − y + de cada control. Con el teclado, las flechas arriba y abajo eligen el control (fila resaltada) y las flechas izquierda y derecha cambian su valor. Hay que hacer clic antes en la ventana para que reciba las teclas. Se cierra con la X de la ventana.

**Prueba rápida (1 minuto).**

1. Al abrir el programa, las dos eslingas están en verde con 13.87 kN y el 69 % de uso.
2. Al pulsar + en «Masa» hasta 3000 kg, las dos pasan a rojo (104 %) y aparecen los avisos de sobrecarga.
3. Al bajar «Altura gancho», la tensión sube aunque la masa no cambie.
4. Al bajar «Posición CG» por debajo de 0.0 m, el programa deja de calcular y avisa de que el izado no es válido.

**Pruebas automáticas** (desde la carpeta del proyecto, en Windows):

```
.\.venv\Scripts\python src\pruebas.py
```

## 6. Pruebas realizadas

Las pruebas se ejecutaron en Windows con Python 3.12.10 y Pygame 2.6.1.

### 6.1 Pruebas automáticas (`src/pruebas.py`)

El programa de pruebas compara los resultados de `calculos.py` con valores de referencia calculados con un script independiente. Las tensiones se comparan con una tolerancia de 0,001 kN y los ángulos con una de 0,01°. Hay 37 comprobaciones y todas son correctas.

| Grupo | Qué comprueba | Comprobaciones | Resultado |
|---|---|---|---|
| Casos de referencia | Tensiones y ángulos de los cuatro casos de la tabla siguiente | 16 | Correcto |
| Colores | Límites del 50 %, 80 %, 80,1 %, 100 % y 100,1 % | 5 | Correcto |
| Validez de los datos | CG justo en A y en B, justo fuera de ellos, A y B en el mismo punto, altura 0 y capacidad 0 | 8 | Correcto |
| Reparto | Qué eslinga carga más según la posición del CG | 4 | Correcto |
| Avisos | Textos de aviso de cada eslinga | 4 | Correcto |

Casos de referencia:

| Caso | Datos | `T_A` (kN) | `T_B` (kN) | α / β |
|---|---|---|---|---|
| 1. CG centrado | m = 2000 kg; x_A = 0; x_B = 2 m; x_G = 1 m; h = 1 m | 13,873 | 13,873 | 45° / 45° |
| 2. CG cerca de A | m = 2000 kg; x_A = 0; x_B = 2 m; x_G = 0,5 m; h = 1 m | 16,452 | 8,843 | 63,43° / 33,69° |
| 3. Simétrico a 30° | m = 1000 kg; x_A = 0; x_B = 2 m; x_G = 1 m; h = 0,577 m | 9,810 | 9,810 | 30° / 30° |
| 4. Simétrico a 60° | m = 1000 kg; x_A = 0; x_B = 2 m; x_G = 1 m; h = 1,732 m | 5,664 | 5,664 | 60° / 60° |

En el caso 3 cada eslinga soporta el peso entero (W = 9,810 kN). El caso 4 se comprueba además a mano: `T = (W/2) / sen 60°` = 4,905 kN / 0,866 = 5,664 kN.

### 6.2 Pruebas manuales de la ventana

Cada caso parte de los valores iniciales (2000 kg, CG en 1,0 m, altura 1,0 m y capacidad 20 kN) y cambia solo lo indicado. Los resultados esperados se calcularon con las funciones de `calculos.py`. Los observados son los que muestra la ventana real en las capturas que siguen a la tabla.

| Caso | Se prepara así | Resultado esperado | Observado |
|---|---|---|---|
| 1 | Valores iniciales | A y B: 13,87 kN (69 %), 45,0°, verdes. Aviso: «Sin avisos: hay margen» | Correcto (captura 1) |
| 2 | Masa 3000 kg | A y B: 20,81 kN (104 %), rojas. Avisos de sobrecarga en las dos | Correcto (captura 2) |
| 3 | CG 0,5 m, altura 0,6 m y capacidad 15 kN | A: 19,15 kN (128 %), 50,2°, roja. B: 13,21 kN (88 %), 21,8°, ámbar | Correcto (captura 3) |
| 4 | CG 0,0 m | A: 19,62 kN (98 %), 90,0°, ámbar. B: 0,00 kN (0 %), 26,6°, verde | Correcto (captura 4) |
| 5 | Altura 0,2 m | A y B: 50,02 kN (250 %), 11,3°, rojas | Correcto (captura 5) |
| 6 | CG −0,1 m | Izado no válido: eslingas grises, «Sin calcular» y aviso «CG fuera de A y B» | Correcto (captura 6) |
| 7 | Mantener una flecha pulsada en el límite de un control (por ejemplo, masa 5000 kg) | El valor no se sale de su rango | Correcto (sin captura) |

| Captura 1: valores iniciales | Captura 2: masa 3000 kg |
|---|---|
| ![Captura 1: valores iniciales](docs/img/captura_1_inicial.png) | ![Captura 2: masa 3000 kg](docs/img/captura_2_sobrecarga.png) |

| Captura 3: CG 0,5 m, altura 0,6 m y capacidad 15 kN | Captura 4: CG 0,0 m |
|---|---|
| ![Captura 3: avisos de sobrecarga y poco margen](docs/img/captura_3_avisos.png) | ![Captura 4: CG justo sobre A](docs/img/captura_4_cg_en_a.png) |

| Captura 5: altura 0,2 m | Captura 6: CG −0,1 m |
|---|---|
| ![Captura 5: gancho bajo](docs/img/captura_5_gancho_bajo.png) | ![Captura 6: CG fuera de A y B](docs/img/captura_6_cg_fuera.png) |

## 7. Limitaciones conocidas

- Es una herramienta didáctica: no sustituye el plan de izado de una persona competente.
- El modelo es 2D y estático, con solo dos eslingas. La carga se mantiene horizontal, las eslingas se consideran ajustables (su longitud no es un dato) y el gancho se coloca siempre en la vertical del CG.
- No incluye factores de modo de uso ni coeficientes de seguridad normativos. La capacidad la introduce el usuario y es la misma para las dos eslingas.
- Los umbrales de aviso (80 % y 100 %) son criterios de diseño, no valores normativos. El programa no avisa por ángulo pequeño: muestra el ángulo y la tensión, pero no fija un ángulo mínimo.
- Los puntos de izado (A en 0 m y B en 2 m) y las dimensiones de la carga son fijos. El CG solo puede moverse dentro de la carga (de −0,2 m a 2,2 m).
- Los controles tienen rangos limitados (ver el apartado 3). La escala del dibujo es fija (200 px por metro), por lo que la altura máxima del gancho es 1,6 m.
- Los números se muestran con punto decimal, no con coma.
- La ventana tiene un tamaño fijo de 1000 × 640 píxeles y usa la tipografía Arial si está instalada (si no, Pygame elige otra).
- Se ha probado únicamente en Windows con Python 3.12.10 y Pygame 2.6.1. Las instrucciones para Linux y macOS no se han probado.

## 8. Fuentes y materiales externos

- Python 3 y su biblioteca estándar (`math`, `textwrap`): <https://www.python.org>
- Pygame 2.6.1, instalada con `pip`: <https://www.pygame.org>
- Material de la asignatura Fundamentos de Informática (Universidad de Oviedo): guía «Sacaveras en Travesera», cuadernos de Python 01–05 y apuntes de 2019-20.
- Fundamento físico de las fórmulas: J. I. Prieto, *Mecánica y Termodinámica*, apuntes de la asignatura del mismo nombre (© J. I. Prieto, 2010):
  - Tema 3, «Dinámica de la partícula: fuerzas»: apartado 2, «Fuerzas y equilibrio», ecuaciones (6) y (7), p. 38; momento de una fuerza respecto de un punto (`M_O = r ∧ F`), apartado 6, p. 46.
  - Tema 5, «Introducción a la dinámica de sistemas»: apartado 8, «Condiciones de equilibrio de un sistema», ecuación (20), p. 69.
- Herramientas de diagramación: diagrams.net (formato `.drawio`).
- Capturas de pantalla (sección 6.2): hechas por el autor con la aplicación en funcionamiento.

### 8.1 Herramientas de inteligencia artificial y su aportación

Se ha usado el asistente de IA **Claude** (Anthropic), con autorización del profesor y como permite el apartado 2.8 del pliego. Esta tabla indica qué aportó la herramienta y qué hizo el autor en cada parte:

| Parte | Aportación de Claude | Aportación del autor |
|---|---|---|
| Elección del proyecto | Propuso y comparó varias ideas y recomendó LiftSafe | Eligió LiftSafe y fijó los requisitos y el plazo |
| Bocetos | Generó las imágenes de los tres bocetos con un script de Python (matplotlib) | Aportó los textos de partida que explican cada boceto |
| Diagramas UML | Generó los diagramas de actividades y de componentes (archivos `.drawio` e imágenes) y los actualizó al terminar la versión 1.0 | Los incorporó al repositorio |
| Código (`src/`) | Propuso el código de cada paso del historial de Git, con su explicación, y después las anotaciones de tipo | Incorporó el código a su proyecto, lo ejecutó en su equipo, hizo los experimentos propuestos y subió cada paso a GitHub |
| Física | Planteó el modelo de equilibrio y lo contrastó con los apuntes de Mecánica y Termodinámica | Aportó esos apuntes |
| Pruebas | Escribió `pruebas.py`, calculó los valores de referencia y comprobó los tipos con mypy en modo estricto (sin errores) | Ejecutó las pruebas y comprobó en la ventana real los casos de la sección 6.2, con sus capturas |
| Documentación y presentación | Redactó este README, generó su PDF y preparó la presentación PechaKucha y su guion | Aportó los datos del proyecto y expone la presentación y la demostración |
| Repositorio | Indicó los comandos de Git | Creó el repositorio en su cuenta de GitHub e hizo todos los commits |

El autor ha ejecutado y probado todo el código entregado y es responsable del resultado.

## 9. Autoría

Hugo Novo, estudiante de primer curso del Grado en Ingeniería Mecánica (Universidad de Oviedo).

## 10. Enlace al repositorio

<https://github.com/hugo542314/LiftSafe>
