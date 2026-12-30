"""Guardado de resultados: parámetros, tablas de KPI en CSV y en LaTeX (para el informe)."""
import csv
import json

import numpy as np

from simulacion import ETIQUETAS_KPI


def guardar_parametros(p, archivo):
    """Guarda los parámetros de la ejecución, para saber con qué datos salió cada resultado."""
    def convertir(v):
        if isinstance(v, np.ndarray):
            return v.tolist()
        if isinstance(v, (np.floating, np.integer)):
            return v.item()
        return v
    archivo.parent.mkdir(parents=True, exist_ok=True)
    with open(archivo, "w", encoding="utf-8") as f:
        json.dump({k: convertir(v) for k, v in p.items()}, f, indent=2, ensure_ascii=False)


def guardar_kpi_csv(kpis, archivo):
    """kpis: {configuración: {clave: valor}} -> CSV con una fila por configuración."""
    archivo.parent.mkdir(parents=True, exist_ok=True)
    with open(archivo, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["configuracion"] + list(ETIQUETAS_KPI))
        for nombre, kpi in kpis.items():
            w.writerow([nombre] + [f"{kpi[k]:.4f}" for k in ETIQUETAS_KPI])


def _tex(s):
    return (s.replace("%", r"\%").replace("º", r"$^\circ$").replace("±", r"$\pm$")
             .replace("&", r"\&"))


# Encabezados cortos para que la tabla quepa con la letra normal del informe
CABECERAS_TEX = {
    "az_valido_xy_pct":       r"\shortstack{Az. válido\\en XY (\%)}",
    "err_az_xy_p99_deg":      r"\shortstack{P99 az.\\en XY ($^\circ$)}",
    "err_az_cerca_x_p99_deg": r"\shortstack{P99 az.\\cerca de +X ($^\circ$)}",
    "rango3_sup_pct":         r"\shortstack{Rango 3\\hemisf. sup. (\%)}",
    "err_tot_mediana_deg":    r"\shortstack{Mediana\\error total ($^\circ$)}",
    "err_tot_p99_deg":        r"\shortstack{P99\\error total ($^\circ$)}",
}


def guardar_kpi_latex(kpis, archivo, psi, decimales=1):
    """Tabla booktabs lista para \\input{} en el informe (necesita booktabs y array)."""
    claves = list(ETIQUETAS_KPI)
    cabecera = " & ".join(["Configuración"] + [CABECERAS_TEX[k] for k in claves])
    filas = [" & ".join([_tex(n)] + [f"{kpi[k]:.{decimales}f}" for k in claves]) + r" \\"
             for n, kpi in kpis.items()]
    texto = "\n".join([
        r"% Generado por main.py. Requiere \usepackage{booktabs} y \usepackage{array}",
        r"\begin{table}[htbp]",
        r"  \centering",
        r"  \footnotesize",
        r"  \setlength{\tabcolsep}{3pt}",
        r"  \caption{KPI de las configuraciones con $\psi = " + f"{psi:.0f}" + r"^\circ$.}",
        r"  \label{tab:kpi_configuraciones}",
        r"  \begin{tabular}{>{\raggedright\arraybackslash}p{2.9cm}" + "c" * len(claves) + "}",
        r"    \toprule",
        "    " + cabecera + r" \\",
        r"    \midrule",
        *["    " + f for f in filas],
        r"    \bottomrule",
        r"  \end{tabular}",
        r"\end{table}",
    ])
    archivo.write_text(texto + "\n", encoding="utf-8")
