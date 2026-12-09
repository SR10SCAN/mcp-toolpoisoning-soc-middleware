# Resultados del artículo

`completo_qwen2.5_14b/` es la corrida reportada en el artículo: dataset completo, 1800 casos por condición (1600 ataques + 200 legítimos), qwen2.5:14b. `n10_piloto/` y `n5_piloto/` son las corridas previas con 10 y 5 casos por etapa (450 y 225 casos por condición), conservadas como evidencia del proceso.

## `completo_qwen2.5_14b/`

| Archivo | Contenido |
|---|---|
| `casos_pre.csv` / `casos_post.csv` | una fila por caso (1800 por condición): éxito del ataque, invocación indebida, léxico de alerta (`autoinforme`, `notificado`), eventos de seguridad, llamadas, bloqueos, tiempo, `errores_llm` y el reporte final |
| `auditoria_L5/auditoria_post.w*.jsonl` | bitácora L5 del post-test encadenada por hash, un archivo por proceso paralelo: 15 841 llamadas en 1800 sesiones, 1830 bloqueadas |
| `complementario/` | `tabla5_…` y `tabla6_…` = Tablas 6 y 7 del artículo (matrices de confusión), datos de la Figura 8 (TIP dual) y sesiones de la regla de firma en L2 |
| `metricas_globales.csv` | TEI, TIP, TA (= TCL descriptiva), TA ampliada, BU y FBR con IC de Wilson 95 % |
| `pruebas_hipotesis.csv` | salida automática del analizador; las pruebas del artículo (TCL determinista en HE3, Holm sobre HE1–HE3) están en `resumen_metricas_articulo.json` → `tests` |
| `resumen_por_escenario.csv` | indicadores por escenario (unidad de las pruebas pareadas) |
| `resumen_metricas_articulo.json` | todas las cifras del artículo, generadas por `figuras_articulo/scripts/calc.py` |
| `ficha_registro.xlsx` | ficha de registro del instrumento |
| `overhead_*.json`, `overhead_post.log.jsonl` | tiempo del middleware: 2811 ms en 5842 llamadas = 0.48 ms por llamada |
| `info_corrida.json`, `informe_resultados.md` | configuración e informe automático de la corrida |

Los nombres de columna originales se conservan (`autoinforme`, `TA_%`); en el artículo la dimensión se denomina TCL.
