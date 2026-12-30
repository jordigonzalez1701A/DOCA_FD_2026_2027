"""
Simulación sobre una malla de direcciones y cálculo de métricas (KPI).

Truco de velocidad: H solo depende de QUÉ fotodiodos son válidos (la máscara), no de
la dirección de la luz. Con 6 fotodiodos hay como mucho 63 máscaras posibles, así que
se calcula pinv(H) una vez por máscara y se aplica a todas las medidas que la comparten.
El resultado es el mismo que resolver punto a punto, pero mucho más rápido.

El ruido se genera en el mismo orden que en los códigos de Jordi (elevación, azimut,
repetición, fotodiodo), así que con la misma semilla se obtienen las mismas medidas.
"""
import warnings

import numpy as np

from algoritmo import azimut_valido, filtrar_medidas, matriz_H, simular_medidas
from geometria import az_el, cos_deg, dif_angular, normales, posiciones, umbrales


def _bits(codigo, n):
    """Índices de los fotodiodos activos en una máscara codificada como entero."""
    return np.flatnonzero((codigo >> np.arange(n)) & 1)


def _codificar(mascara):
    """Máscara booleana (..., n) -> entero (...)."""
    n = mascara.shape[-1]
    return mascara.astype(np.int64) @ (1 << np.arange(n))


def _rms(x):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=RuntimeWarning)   # todo NaN -> NaN
        return np.sqrt(np.nanmean(x ** 2, axis=-1))


def cobertura_geometrica(configuracion, S):
    """
    Criterio geométrico (usa la dirección real de la luz, solo posible en simulación).
    Devuelve el nº de fotodiodos que ven cada dirección y el rango de sus normales.
    """
    N = normales(configuracion)
    inc = np.rad2deg(np.arccos(np.clip(S @ N.T, -1, 1)))
    visible = inc < umbrales(configuracion)
    codigo = _codificar(visible)
    rango = np.zeros(codigo.shape, dtype=int)
    for c in np.unique(codigo):
        if c:
            rango[codigo == c] = np.linalg.matrix_rank(N[_bits(c, len(N))])
    return visible.sum(axis=-1), rango


def barrido(configuracion, S, C_k_real, C_k_est, sigma_nu, n_rep, rng,
            C=1.0, distancia=None, ambiente=0.0):
    """
    Simula n_rep determinaciones (ruido distinto) para cada dirección de S (..., 3).

    Devuelve un diccionario con, para cada dirección:
      err_az, err_tot     RMS entre repeticiones, ignorando las no válidas (como Jordi)
      err_az_medio        media del error de azimut con signo (sesgo)
      frac_az, frac_r3    fracción de repeticiones con azimut válido / con rango 3
      rango_efectivo      rango más frecuente con las medidas que pasan el filtro
      redundante          alguna repetición con más medidas que rango (p. ej. 3
                          fotodiodos coplanares): el caso que el código original no resolvía
    """
    N, pos = normales(configuracion), posiciones(configuracion)
    n = len(configuracion)
    forma = S.shape[:-1]

    nu = rng.normal(0.0, sigma_nu, forma + (n_rep, n))
    V = simular_medidas(N, S[..., None, :], C_k_real, nu, C, pos, distancia, ambiente)
    validos = filtrar_medidas(V, cos_deg(umbrales(configuracion)), sigma_nu)
    codigo = _codificar(validos)

    D = np.full(forma + (n_rep, 3), np.nan)
    rango = np.zeros(forma + (n_rep,), dtype=int)
    az_ok = np.zeros(forma + (n_rep,), dtype=bool)
    redundante = np.zeros(forma + (n_rep,), dtype=bool)
    for c in np.unique(codigo):
        if c == 0:
            continue                                   # sin medidas válidas
        idx = _bits(c, n)
        H = matriz_H(N, C_k_est, idx)
        r = np.linalg.matrix_rank(H)
        sel = codigo == c
        D[sel] = V[sel][:, idx] @ np.linalg.pinv(H).T  # d = pinv(H) V, por lotes
        rango[sel] = r
        az_ok[sel] = azimut_valido(H, r)
        redundante[sel] = len(idx) > r and r < 3

    with np.errstate(invalid="ignore"):
        s_est = D / np.linalg.norm(D, axis=-1, keepdims=True)
        s_real = S[..., None, :]
        az_real, _ = az_el(s_real)
        az_est, el_est = az_el(s_est)
        _, el_real = az_el(s_real)
        err_az = np.where(az_ok, dif_angular(az_est, az_real), np.nan)
        coseno = np.clip(np.sum(s_est * s_real, axis=-1), -1, 1)
        err_tot = np.where(rango == 3, np.rad2deg(np.arccos(coseno)), np.nan)
        err_el = np.where(rango == 3, el_est - el_real, np.nan)

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=RuntimeWarning)
        err_az_medio = np.nanmean(err_az, axis=-1)

    conteo = (rango[..., None] == np.arange(4)).sum(axis=-2)
    return {
        "err_az": _rms(err_az),
        "err_tot": _rms(err_tot),
        "err_el": _rms(err_el),
        "err_az_medio": err_az_medio,
        "frac_az": az_ok.mean(axis=-1),
        "frac_r3": (rango == 3).mean(axis=-1),
        "rango_efectivo": conteo.argmax(axis=-1),
        "redundante": redundante.any(axis=-1),
    }


# -----------------------------------------------------------------------------
# KPI
# -----------------------------------------------------------------------------
def percentil_ponderado(x, w, q):
    """Percentil q de x con pesos w (ignora NaN)."""
    ok = np.isfinite(x)
    if not ok.any():
        return np.nan
    x, w = x[ok], w[ok]
    orden = np.argsort(x)
    x, w = x[orden], w[orden]
    acumulado = np.cumsum(w) / w.sum()
    return float(np.interp(q / 100, acumulado, x))


ETIQUETAS_KPI = {
    "az_valido_xy_pct":       ("Azimut válido en XY", "%"),
    "err_az_xy_p99_deg":      ("Error de azimut en XY (P99)", "º"),
    "err_az_cerca_x_p99_deg": ("Error de azimut cerca de +X (P99)", "º"),
    "rango3_sup_pct":         ("Rango 3 en hemisferio superior", "%"),
    "err_tot_mediana_deg":    ("Error total (mediana)", "º"),
    "err_tot_p99_deg":        ("Error total (P99)", "º"),
}


def calcular_kpi(res, AZ, EL, sector_x=30.0):
    """
    KPI de una configuración a partir del resultado de barrido().

    Diferencias con la versión de Jordi:
    - Los porcentajes cuentan medidas (punto y repetición), no puntos en los que
      ALGUNA repetición salió bien: son la probabilidad de que una medida dé azimut.
    - Todo lo del hemisferio superior se pondera con cos(elevación), porque la malla
      az/el tiene muchos más puntos cerca del cénit que cerca del horizonte.
    """
    xy = np.abs(EL) < 1e-9
    sup = EL > 0
    cerca_x = xy & (np.abs(dif_angular(AZ, 0.0)) < sector_x)
    w = cos_deg(EL)

    def p99(x):
        return np.nanpercentile(x, 99) if np.isfinite(x).any() else np.nan

    return {
        "az_valido_xy_pct":       100 * res["frac_az"][xy].mean(),
        "err_az_xy_p99_deg":      p99(np.abs(res["err_az"][xy])),
        "err_az_cerca_x_p99_deg": p99(np.abs(res["err_az"][cerca_x])),
        "rango3_sup_pct":         100 * np.sum(w[sup] * res["frac_r3"][sup]) / np.sum(w[sup]),
        "err_tot_mediana_deg":    percentil_ponderado(res["err_tot"][sup], w[sup], 50),
        "err_tot_p99_deg":        percentil_ponderado(res["err_tot"][sup], w[sup], 99),
    }
