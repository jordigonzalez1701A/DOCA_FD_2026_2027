# Códigos: determinación del vector sol con fotodiodos

Versión modular de los códigos de "Codigos Jordi", con los problemas detectados corregidos.

## Cómo usarlo

1. Abrir `main.py` y cambiar los datos del diccionario `PARAMETROS` (configuraciones,
   ángulo umbral, ruido, distancia de la linterna, qué análisis ejecutar, figuras...).
2. Ejecutar `python main.py` desde esta carpeta.
3. Los resultados quedan en `resultados/<nombre_ejecucion>/`:

```
resultados/<nombre_ejecucion>/
    parametros.json          datos con los que se generó la carpeta
    resumen_kpi.csv          KPI de todas las configuraciones
    resumen_kpi.tex          la misma tabla en LaTeX: \input{resumen_kpi.tex} (booktabs)
    <configuración>/         cobertura, rango_geometrico, rango_efectivo, error_total,
                             error_azimut, geometria (.png) y kpi.csv
    comparacion/             todas las configuraciones superpuestas:
                             error_azimut_xy, sensibilidad_umbral, efecto_linterna (+ .csv)
```

Para probar otros datos sin perder los resultados anteriores, cambiar `nombre_ejecucion`
(p. ej. `"psi70_lejana"`, `"psi75_linterna50cm"`).

## Figuras

- Tipografía LaTeX (`"usar_latex": True`). Necesita LaTeX instalado (MiKTeX o TeX Live);
  para el PNG hace falta además `dvipng` (viene con MiKTeX). Si no hay LaTeX, se usa una
  tipografía parecida de matplotlib y se avisa por pantalla.
- Se guardan en PNG a 300 ppp (`"dpi"`). Si se quiere también PDF vectorial:
  `"formatos": ("pdf", "png")` (pesa bastante más).
- `"titulos": False` las deja sin título, para poner el pie de figura en el informe.
- Los mapas de error usan la misma escala de color en todas las configuraciones
  (`escala_error_total_deg`, `escala_error_azimut_deg`) para que se puedan comparar.
- "Par en +X (figura)" tiene las mismas normales que "Par en +X (35º)": con fuente lejana
  sus curvas coinciden (va en discontinua). Solo se separan con la linterna cerca.

## Archivos

| Archivo | Contenido |
|---|---|
| `main.py` | **Parámetros y ejecución** |
| `geometria.py` | Conversión az/el ↔ vector, cambio de ejes de cada cara, clase `Fotodiodo` |
| `configuraciones.py` | Configuraciones. Para añadir una: escribir su función y registrarla en `CONFIGURACIONES` |
| `algoritmo.py` | Modelo de medida (fuente lejana o cercana), filtro de medidas y `d = pinv(H) V` |
| `simulacion.py` | Barrido sobre una malla de direcciones y KPI |
| `mapas.py` | Mapas de una configuración |
| `barrido_umbral.py` | Sensibilidad de los KPI al ángulo umbral ψ |
| `efecto_linterna.py` | Efecto de tener la linterna cerca (paralaje y 1/r²) |
| `graficas.py` | Funciones de dibujo |
| `estilo.py` | Tipografía LaTeX y guardado de figuras |
| `resultados.py` | Guardado de parámetros y tablas (CSV y LaTeX) |
| `verificacion.py` | Comprueba que se obtiene lo mismo que con los códigos de Jordi |

`mapas.py`, `barrido_umbral.py` y `efecto_linterna.py` también se pueden ejecutar solos:
usan los parámetros de `main.py` y ejecutan solo su análisis.

## Cambios respecto a los códigos de Jordi

- `d = pinv(H) V` en lugar de las dos fórmulas del paper: resuelve también el caso de
  3 o más fotodiodos coplanares sin tratarlo aparte (da lo mismo que su versión del barrido).
- `incidencia()` recorta el producto escalar a [-1, 1] (evita NaN por redondeo).
- KPI: los porcentajes cuentan medidas, no puntos con alguna repetición buena; las métricas
  del hemisferio se ponderan con cos(elevación). 20 repeticiones por punto en el barrido.
- Mapa de "rango efectivo" (lo que obtiene el algoritmo tras el filtro) además del geométrico.
- El cono del dibujo 3D usa el ángulo umbral.
- Opción de fuente cercana (`distancia_mm`) y de luz ambiente (`ambiente`).
- Configuraciones nuevas: pentagonal girada, pentagonal girada con ±Y hacia +X y la del esquema.
- Cálculo por lotes: pinv(H) se calcula una vez por combinación de fotodiodos válidos.

## Valores provisionales (pendientes de caracterizar)

σν = 0,05 y σCκ = 2 % vienen del paper (O'Keefe y Schaub, 2014); ψ = 75º es provisional.
