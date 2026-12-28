# Fase 8 — Automatización

> Estado: **cerrada** (2026-09-23).

## Pruebas en cada cambio — [`ci.yml`](../.github/workflows/ci.yml)

En cada push y pull request:

1. `python -m src.dataset`: las 8 reglas de calidad sobre los datos versionados.
2. `pytest`: pruebas del pipeline, de los resultados y de la app.

| Prueba | Qué protege |
|---|---|
| `test_quality_rules_pass_on_raw_data` | Los datos crudos cumplen las 8 reglas |
| `test_month_*_is_trimmed`, `test_gap_*`, `test_series_delayed_*` | Se espera a las series atrasadas, sin ocultar vacíos ni series descontinuadas |
| `test_known_plus_future_rebuilds_12m_inflation` | La identidad del efecto base, en 4 horizontes |
| `test_no_look_ahead` | Que ningún modelo use datos posteriores al origen (ingenuo, estacional, Ridge, SARIMA) |
| `test_forecasts_are_reasonable` | Pronósticos finitos y en un rango plausible |
| `test_diebold_mariano_*` | La prueba estadística: antisimétrica y significativa ante un modelo claramente mejor |
| `test_intervals_are_nested_and_probabilities_valid` | 2,5 % ≤ 10 % ≤ 90 % ≤ 97,5 % y probabilidades entre 0 y 1 |
| `test_conformal_intervals_only_use_past_errors` | Ningún intervalo histórico usa errores que aún no se conocían |
| `test_every_page_renders_without_errors` | Las 5 páginas de la app cargan sin excepciones |

## Actualización mensual — [`actualizar.yml`](../.github/workflows/actualizar.yml)

Los días 10, 13, 16, 20 y 25 de cada mes, o a pedido desde la pestaña *Actions*:

```mermaid
flowchart LR
    A["Descargar<br/>13 series"] --> B["Validar<br/>8 reglas"]
    B --> C{"¿Mes nuevo?"}
    C -- no --> F["Termina<br/>sin cambios"]
    C -- sí --> D["Backtest +<br/>evaluación"]
    D --> E["pytest"]
    E --> G["Commit a main"]
    G --> H["Streamlit Cloud<br/>redespliega"]
```

- **Sin mes nuevo no se reentrena.** El flujo compara el último mes descargado con el último mes
  publicado (`data/processed/resumen.json`). Si son iguales, termina sin commit.
- **Un mes cuenta cuando está en las 13 series.** El 11 de diciembre de 2026 el flujo falló porque
  el IPC de noviembre ya estaba publicado y la encuesta de expectativas no. Ahora los meses finales
  incompletos se dejan fuera del panel y el flujo reintenta en la siguiente fecha. Un vacío
  intermedio, o más de un mes de atraso frente al IPC, sigue deteniendo el flujo.
- **Mismo archivo en Windows y en Linux.** El pipeline escribe todo con finales de línea LF y
  `.gitattributes` normaliza el repositorio. En la primera ejecución de prueba, la detección
  comparaba archivos y un cambio de CRLF a LF se tomó como dato nuevo: por eso ahora se comparan
  meses.
- **Resultados reproducibles, con matices.** Recalcular en Linux cambió decimales del SARIMA desde
  la cuarta cifra (error medio 0,8964 → 0,8970 pp), por diferencias del optimizador entre
  plataformas. Las cifras redondeadas de la documentación no cambian.
- **Cualquier falla detiene la publicación.** Una regla de calidad incumplida o una prueba que
  falla cortan el flujo antes del commit, y la app sigue mostrando el último pronóstico válido.
- **La app se actualiza sola.** Streamlit Community Cloud redespliega al detectar el commit en
  `main`. La caché de la app depende de la fecha de cada archivo, así que lee los datos nuevos
  aunque el proceso no se reinicie.
- **El README no se reescribe.** Sus cifras están fechadas al corte de agosto de 2026; la app
  muestra siempre el último dato.
