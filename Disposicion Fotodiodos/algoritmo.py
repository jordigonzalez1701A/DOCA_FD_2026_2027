"""
Modelo de medida y algoritmo de determinación del vector sol (LSMN del paper,
resuelto con la pseudoinversa).

Idea:
    Cada fotodiodo iluminado cumple  V_i = Ck_i * n_i · d,  con  d = C·s.
    Juntando los fotodiodos válidos:  V = H d.
    d = pinv(H) V  es "la d más corta de entre las que mejor encajan con las medidas":
      - rango 3            -> mínimos cuadrados (ec. 13 del paper)
      - 1 o 2 fotodiodos   -> mínima norma      (ec. 14 del paper)
      - 3+ coplanares      -> mínimos cuadrados dentro del plano (caso que el código
                              original dejaba sin resolver)

Todas las funciones admiten arrays con dimensiones delante (malla, repeticiones...).
"""
import numpy as np


# -----------------------------------------------------------------------------
# Modelo de medida
# -----------------------------------------------------------------------------
def simular_medidas(N, s, C_k_real, nu, C=1.0, pos=None, distancia=None, ambiente=0.0):
    """
    Lecturas de los fotodiodos.

    N:         (n, 3) normales.
    s:         (..., 3) dirección de la luz vista desde el centro del cubo.
    C_k_real:  (n,) factor de calibración individual real.
    nu:        (..., n) ruido de medida (fracción del fondo de escala).
    C:         factor común (normalización: 1 = lectura con luz de frente).
    pos:       (n, 3) posiciones [mm]; solo se usan con fuente cercana.
    distancia: None -> fuente lejana (rayos paralelos, como el Sol).
               valor [mm] -> fuente puntual a esa distancia del centro del cubo:
               cada fotodiodo ve la fuente desde su posición (paralaje) y recibe
               más o menos luz según 1/r² (normalizado a 1 en el centro del cubo).
    ambiente:  luz ambiente uniforme sumada a todos los fotodiodos (fracción del fondo
               de escala). 0 por defecto.

    Modelo:  V = C·Ck·( max(0, n·u)·atenuación + ambiente + ν ),  recortado a V >= 0.
    """
    s = np.asarray(s)[..., None, :]                     # (..., 1, 3)
    if distancia is None:
        u, atenuacion = s, 1.0
    else:
        r = distancia * s - pos                         # (..., n, 3) fotodiodo -> fuente
        dist = np.linalg.norm(r, axis=-1)
        u = r / dist[..., None]
        atenuacion = (distancia / dist) ** 2
    coseno = np.maximum(0.0, np.sum(u * N, axis=-1))    # ley del coseno, 0 si de espaldas
    V = C * C_k_real * (coseno * atenuacion + ambiente + nu)
    return np.clip(V, 0, None)                          # un ADC nunca da negativos


# -----------------------------------------------------------------------------
# Selección de medidas
# -----------------------------------------------------------------------------
def filtrar_medidas(V, cos_umbral, sigma_nu):
    """
    Máscara (..., n) de lecturas válidas (las que se meten en el sistema V = H d).

    - Si ni la lectura mayor supera 3σ, todo es ruido: no hay luz.
    - Se descartan lecturas por debajo de 3σ (indistinguibles del ruido).
    - Se descartan lecturas menores que cos(umbral) veces la mayor. Como C no se
      conoce, el fotodiodo más iluminado hace de referencia. Es algo permisivo:
      ese fotodiodo casi nunca apunta justo a la luz.
    Ojo: 3σ es un umbral absoluto, válido porque las lecturas están normalizadas (C = 1).
    """
    V_max = V.max(axis=-1, keepdims=True)
    hay_luz = V_max > 3 * sigma_nu
    with np.errstate(divide="ignore", invalid="ignore"):
        relativo = np.where(V_max > 0, V / V_max, 0.0)
    return hay_luz & (V > 3 * sigma_nu) & (relativo >= cos_umbral)


# -----------------------------------------------------------------------------
# Resolución
# -----------------------------------------------------------------------------
def matriz_H(N, C_k_est, idx):
    """Filas C_k_est[i]·n_i de los fotodiodos válidos idx."""
    return C_k_est[idx, None] * N[idx]


def estimar_d(H, V):
    """d = pinv(H) V. Devuelve None si no hay medidas."""
    if H.shape[0] == 0:
        return None
    return np.linalg.pinv(H) @ V


def azimut_valido(H, rango):
    """El azimut es fiable con rango 3, o con rango 2 si todas las normales son
    horizontales (entonces d es la proyección de la luz en XY)."""
    return rango == 3 or (rango == 2 and np.allclose(H[:, 2], 0))
