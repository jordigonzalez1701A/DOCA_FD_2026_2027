"""
Geometría básica del problema.

- Conversión entre (azimut, elevación) y vectores unitarios.
- Orientación de cada fotodiodo según la cara del cubo en la que va pegado.

Convenios (los mismos que en los códigos de Jordi):
- Azimut: en el plano XY, desde +X hacia +Y [deg].
- Elevación: desde el plano XY hacia +Z [deg].
- Posiciones en mm, con el origen en el centro del cubo.
"""
import numpy as np


def sin_deg(x):
    return np.sin(np.deg2rad(x))


def cos_deg(x):
    return np.cos(np.deg2rad(x))


def vector(az, el):
    """(azimut, elevación) [deg] -> vector unitario. Admite arrays: devuelve (..., 3)."""
    return np.stack([cos_deg(el) * cos_deg(az),
                     cos_deg(el) * sin_deg(az),
                     sin_deg(el)], axis=-1)


def az_el(s):
    """Vector(es) unitario(s) (..., 3) -> (azimut, elevación) [deg]."""
    s = np.asarray(s)
    az = np.rad2deg(np.arctan2(s[..., 1], s[..., 0]))
    el = np.rad2deg(np.arcsin(np.clip(s[..., 2], -1, 1)))
    return az, el


def dif_angular(a, b):
    """Diferencia a - b llevada al intervalo [-180, 180) [deg]."""
    return (a - b + 180) % 360 - 180


# Matrices de cambio de base de los ejes locales de cada cara a los ejes del satélite.
# Ejes locales (u1, u2, u3): u3 = normal exterior de la cara, u1 x u2 = u3.
# Cada columna es un eje local escrito en ejes del satélite.
CB_CARA_GLOBAL = {
    "+X": np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]]),
    "+Y": np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]]),
    "+Z": np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]]),
    "-X": np.array([[0, 0, -1], [-1, 0, 0], [0, 1, 0]]),
    "-Y": np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]]),
    "-Z": np.array([[0, 1, 0], [1, 0, 0], [0, 0, -1]]),
}


class Fotodiodo:
    """
    cara:          cara del cubo ("+X", "-Y", ...).
    posicion:      posición [mm] en ejes del satélite (solo importa con fuente cercana
                   y para dibujar).
    giro:          hacia dónde se inclina, en el plano de la cara, desde u2 hacia u1 [deg].
                   Caras laterales: 0º = hacia +Z; 90º = sentido antihorario visto desde +Z.
    elevacion:     inclinación de la normal respecto a la normal de la cara (cuña) [deg].
    half_angle:    ángulo de media sensibilidad del datasheet [deg]. Solo informativo:
                   para un sensor en coseno ideal vale 60º (cos 60º = 0,5).
    angulo_umbral: ángulo de incidencia máximo con el que se usa la lectura [deg].
    """

    def __init__(self, cara, posicion, giro, elevacion, half_angle, angulo_umbral):
        self.cara = cara
        self.posicion = np.asarray(posicion, dtype=float)
        self.giro = giro
        self.elevacion = elevacion
        self.half_angle = half_angle
        self.angulo_umbral = angulo_umbral
        self.n_loc = np.array([sin_deg(giro) * sin_deg(elevacion),
                               cos_deg(giro) * sin_deg(elevacion),
                               cos_deg(elevacion)])
        self.n_glob = CB_CARA_GLOBAL[cara] @ self.n_loc

    def incidencia(self, s):
        """Ángulo entre la luz s (..., 3) y la normal [deg]."""
        return np.rad2deg(np.arccos(np.clip(np.asarray(s) @ self.n_glob, -1, 1)))

    def ve(self, s):
        """True si la luz llega con un ángulo menor que el umbral (criterio geométrico)."""
        return self.incidencia(s) < self.angulo_umbral

    @property
    def azimut(self):
        return az_el(self.n_glob)[0]


def normales(configuracion):
    """Matriz (n, 3) con las normales de todos los fotodiodos."""
    return np.array([f.n_glob for f in configuracion])


def posiciones(configuracion):
    """Matriz (n, 3) con las posiciones de los fotodiodos [mm]."""
    return np.array([f.posicion for f in configuracion])


def umbrales(configuracion):
    """Vector (n,) con los ángulos umbral [deg]."""
    return np.array([f.angulo_umbral for f in configuracion])


def malla(az, el):
    """Malla de direcciones a partir de los vectores az y el [deg]. Devuelve AZ, EL, S."""
    AZ, EL = np.meshgrid(az, el)
    return AZ, EL, vector(AZ, EL)
