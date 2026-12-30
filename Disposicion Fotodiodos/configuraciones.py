"""
Configuraciones de fotodiodos a comparar.

Cada función recibe el ángulo umbral y devuelve una lista de Fotodiodo.
Para añadir una configuración nueva: escribir su función y registrarla en CONFIGURACIONES.

Azimut de las normales horizontales de cada configuración:
- Pentagonal (Jordi):              0, ±72, ±144        (+ cénit)
- Par en +X (Jordi):              ±35, ±90, 180        (+ cénit)
- Pentagonal girada:              ±36, ±108, 180       (+ cénit)  = pentágono girado 180º
- Pentagonal girada (±Y a +X):    ±36, ±72, 180        (+ cénit)
- Par en +X (figura):             ±35, ±90, 180        (+ cénit)  mismas normales que el
                                  "Par en +X" de Jordi; solo cambian las posiciones, que
                                  solo importan con fuente cercana.
- Esquinas opuestas (UPMSat-2):   0, 90, 180, 270      (+ dos en el cénit)

Nombres en el informe: Pentágono con vértice en +X (Pentagonal), Pentágono con lado en +X
(Pentagonal girada), Par frontal a ±35º (Par en +X), Par frontal adelantado (Par en +X de la
figura), Abanico frontal (Pentagonal girada ±Y a +X) y Esquinas opuestas.
"""
import numpy as np

from geometria import Fotodiodo

HALF_ANGLE_DEG = 60.0   # datasheet BPW34 ("Half angle", typ.)


def pentagonal(umbral, half_angle=HALF_ANGLE_DEG):
    """5 laterales cada 72º empezando en +X (uno plano en +X, dos en -X) + cénit."""
    ha, u = half_angle, umbral
    return [
        Fotodiodo("+X", [50, 0, 0],     0.0,  0.0, ha, u),   # az 0º
        Fotodiodo("+Y", [0, 50, 0],   270.0, 18.0, ha, u),   # az 72º
        Fotodiodo("-X", [-50, 25, 0], 270.0, 36.0, ha, u),   # az 144º
        Fotodiodo("-X", [-50, -25, 0], 90.0, 36.0, ha, u),   # az 216º
        Fotodiodo("-Y", [0, -50, 0],   90.0, 18.0, ha, u),   # az 288º
        Fotodiodo("+Z", [0, 0, 50],     0.0,  0.0, ha, u),   # cénit
    ]


def par_x(umbral, half_angle=HALF_ANGLE_DEG, alpha=35.0):
    """Par inclinado ±alpha en +X y el resto de caras con el fotodiodo plano."""
    ha, u = half_angle, umbral
    return [
        Fotodiodo("+X", [50, 20, 0],   90.0, alpha, ha, u),  # az +alpha
        Fotodiodo("+X", [50, -20, 0], 270.0, alpha, ha, u),  # az -alpha
        Fotodiodo("+Y", [0, 50, 0],     0.0, 0.0, ha, u),    # az 90º
        Fotodiodo("-Y", [0, -50, 0],    0.0, 0.0, ha, u),    # az -90º
        Fotodiodo("-X", [-50, 0, 0],    0.0, 0.0, ha, u),    # az 180º
        Fotodiodo("+Z", [0, 0, 50],     0.0, 0.0, ha, u),    # cénit
    ]


def pentagonal_girada(umbral, half_angle=HALF_ANGLE_DEG):
    """Pentágono girado 180º: par a ±36º en +X, ±Y inclinados hacia -X, -X plano."""
    ha, u = half_angle, umbral
    return [
        Fotodiodo("+X", [50, 25, 0],    90.0, 36.0, ha, u),  # az +36º
        Fotodiodo("+X", [50, -25, 0],  270.0, 36.0, ha, u),  # az -36º
        Fotodiodo("+Y", [0, 50, 0],     90.0, 18.0, ha, u),  # az +108º
        Fotodiodo("-Y", [0, -50, 0],   270.0, 18.0, ha, u),  # az -108º
        Fotodiodo("-X", [-50, 0, 0],     0.0,  0.0, ha, u),  # az 180º
        Fotodiodo("+Z", [0, 0, 50],      0.0,  0.0, ha, u),  # cénit
    ]


def pentagonal_girada_frente(umbral, half_angle=HALF_ANGLE_DEG):
    """Como la girada, pero con ±Y inclinados hacia +X (az ±72º). Ya no es un pentágono
    regular: huecos de 36º, 36º, 108º, 108º y 72º."""
    ha, u = half_angle, umbral
    return [
        Fotodiodo("+X", [50, 25, 0],    90.0, 36.0, ha, u),  # az +36º
        Fotodiodo("+X", [50, -25, 0],  270.0, 36.0, ha, u),  # az -36º
        Fotodiodo("+Y", [0, 50, 0],    270.0, 18.0, ha, u),  # az +72º
        Fotodiodo("-Y", [0, -50, 0],    90.0, 18.0, ha, u),  # az -72º
        Fotodiodo("-X", [-50, 0, 0],     0.0,  0.0, ha, u),  # az 180º
        Fotodiodo("+Z", [0, 0, 50],      0.0,  0.0, ha, u),  # cénit
    ]


def par_x_figura(umbral, half_angle=HALF_ANGLE_DEG, alpha=35.0):
    """Configuración del esquema (par ±alpha en +X). Posiciones leídas a ojo del dibujo."""
    ha, u = half_angle, umbral
    return [
        Fotodiodo("+X", [50, 13, 0],    90.0, alpha, ha, u),  # az +alpha
        Fotodiodo("+X", [50, -13, 0],  270.0, alpha, ha, u),  # az -alpha
        Fotodiodo("+Y", [30, 50, 0],     0.0, 0.0, ha, u),    # az 90º
        Fotodiodo("-Y", [30, -50, 0],    0.0, 0.0, ha, u),    # az -90º
        Fotodiodo("-X", [-50, 0, 0],     0.0, 0.0, ha, u),    # az 180º
        Fotodiodo("+Z", [30, 0, 50],     0.0, 0.0, ha, u),    # cénit
    ]


def esquinas_opuestas(umbral, half_angle=HALF_ANGLE_DEG):
    """Inspirada en el UPMSat-2: dos grupos de tres fotodiodos en esquinas opuestas, cada
    uno con las normales según los ejes del satélite. Como no se puede poner nada en -Z,
    los dos grupos van en las esquinas superiores (+X,+Y,+Z) y (-X,-Y,+Z): normales
    ±X, ±Y y dos en +Z."""
    ha, u = half_angle, umbral
    return [
        Fotodiodo("+X", [50, 40, 40],    0.0, 0.0, ha, u),    # az 0º
        Fotodiodo("+Y", [40, 50, 40],    0.0, 0.0, ha, u),    # az 90º
        Fotodiodo("+Z", [40, 40, 50],    0.0, 0.0, ha, u),    # cénit
        Fotodiodo("-X", [-50, -40, 40],  0.0, 0.0, ha, u),    # az 180º
        Fotodiodo("-Y", [-40, -50, 40],  0.0, 0.0, ha, u),    # az 270º
        Fotodiodo("+Z", [-40, -40, 50],  0.0, 0.0, ha, u),    # cénit
    ]


# nombre -> (función constructora, color, marcador)
CONFIGURACIONES = {
    "Pentágono con vértice en +X":   (pentagonal,               "#2E6F8E", "o"),
    "Pentágono con lado en +X":      (pentagonal_girada,        "#5FA8A0", "^"),
    "Par frontal a ±35º":            (par_x,                    "#E8A07E", "s"),
    "Par frontal adelantado":        (par_x_figura,             "#C9733F", "v"),
    "Abanico frontal":               (pentagonal_girada_frente, "#6B4E71", "D"),
    "Esquinas opuestas":             (esquinas_opuestas,        "#8C8C8C", "P"),
}
# Nombres antiguos (por si se usan en main.py o en resultados anteriores)
ALIAS = {
    "Pentagonal": "Pentágono con vértice en +X",
    "Pentagonal girada": "Pentágono con lado en +X",
    "Par en +X (35º)": "Par frontal a ±35º",
    "Par en +X (figura)": "Par frontal adelantado",
    "Pentagonal girada (±Y a +X)": "Abanico frontal",
}


def construir(nombre, umbral):
    return CONFIGURACIONES[ALIAS.get(nombre, nombre)][0](umbral)


# Tipo de línea en las gráficas comparativas. La de la figura tiene las mismas normales que
# "Par en +X (35º)": con fuente lejana sus curvas coinciden, así que va discontinua.
LINEAS = {"Par frontal adelantado": "--"}


def estilos():
    """{nombre: (color, marcador, tipo de línea)} para las gráficas comparativas."""
    return {k: (v[1], v[2], LINEAS.get(k, "-")) for k, v in CONFIGURACIONES.items()}


def nombre_carpeta(nombre):
    """Nombre sin caracteres problemáticos: "Par en +X (35º)" -> "par_en_pX_35"."""
    s = nombre.replace("±", "pm").replace("+", "p").replace("º", "")
    for a, b in zip("áéíóúñÁÉÍÓÚÑ", "aeiounAEIOUN"):
        s = s.replace(a, b)
    s = "".join(c if c.isalnum() else "_" for c in s)
    return "_".join(p for p in s.split("_") if p)
