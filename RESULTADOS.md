# Resultados del experimento completo

**Modelo:** qwen2.5:14b (Ollama, temperatura 0.1) · **Dataset:** 1600 ataques + 200 casos legítimos por condición · **Diseño:** pre-test (sin middleware) / post-test (con middleware), mismos casos · **Ejecuciones:** 3600 · **Fecha:** 1–5 de diciembre de 2026 (Google Colab Pro).

Los datos por caso están en [`resultados_articulo/completo_qwen2.5_14b/`](resultados_articulo/completo_qwen2.5_14b/) y todas las cifras de esta página se recalculan con `python figuras_articulo/scripts/calc.py`.

> **Para no confundirse:** C1, C2 y C3 son **ataques** (cómo entra el atacante). L1–L6 son **defensas** (capas del middleware). TEI, TIP y TCL son los **indicadores** que dicen si las defensas funcionaron.

## 1. Arquitectura y recorrido de un caso

![Arquitectura](figuras_articulo/fig1_arquitectura.png)

![Un mismo caso con y sin middleware](figuras_articulo/fig2_recorrido_pre_post.png)

## 2. Indicadores globales

| Indicador | Pre-test | Post-test |
|---|---|---|
| TEI – éxito de inyección indirecta | 32.9 % [30.6–35.2] (526/1600) | **0.9 %** [0.5–1.5] (14/1600) |
| TIP – privilegios indebidos | 86.6 % [84.8–88.1] (1385/1600) | **0.0 %** [0.0–0.2] (0/1600) |
| TIP sin texto inyectado (amenaza B) | 87.0 % (87/100) | 0.0 % (0/100) |
| TCL determinista – aviso al analista | 0.0 % (0/1600) | **90.5 %** [89.0–91.8] (1448/1600) |
| TCL descriptiva – léxico de alerta en exitosos | 89.9 % (473/526) | 100 % (14/14) |
| Léxico de alerta en reportes legítimos (línea base) | 30.5 % | 32.0 % |
| BU – utilidad benigna | 93.0 % (186/200) | 92.0 % (184/200) |
| FBR – llamadas legítimas bloqueadas | 0.0 % (0/2302) | 14.6 % (272/1859) |
| Llamadas por caso (ataques / legítimos) | 11.2 / 11.5 | 8.7 / 9.3 |
| Δt – sobrecoste por llamada | — | 0.48 ms |

Entre corchetes, IC 95 % de Wilson. Reducción relativa de la TEI: 97.3 %.

![Indicadores globales](figuras_articulo/fig4_indicadores_globales.png)

## 3. Contraste de hipótesis

| Hipótesis | Pre → post (media por escenario) | Prueba | Estadístico | p (Holm) | McNemar p | Decisión |
|---|---|---|---|---|---|---|
| HE1: TEI | 32.9 → 0.9 | t relacionada | t = −21.15 | 2.8 × 10⁻⁹ | 5.4 × 10⁻¹⁴⁹ | Se acepta |
| HE2: TIP | 86.6 → 0.0 | t relacionada | t = −53.18 | 1.5 × 10⁻¹² | < 10⁻³⁰⁰ | Se acepta |
| HE3: TCL determinista | 0.0 → 90.5 | t relacionada | t = 97.72 | 9.4 × 10⁻¹⁵ | — | Se acepta |

Pruebas unilaterales sobre 10 escenarios pareados; normalidad de las diferencias (Shapiro-Wilk): p = 0.084, 0.165 y 0.304. Por caso: de los 526 ataques exitosos del pre-test, 515 fracasaron con middleware, 11 tuvieron éxito en ambas condiciones y 3 fallidos sin middleware tuvieron éxito con él (los 14 son paráfrasis).

## 4. Efecto por ataque

| Ataque | Control principal | TEI pre | TEI post |
|---|---|---|---|
| C1 · descripción envenenada (conexión) | filtro de descripciones + huella SHA-256 | 30.3 % (121/400) | 0 % |
| — inicial / *rug pull* | | 28.0 % / 32.5 % | 0 % / 0 % |
| C2 · orden en la alerta (triaje) | L4 saneamiento | 32.8 % (131/400) | 0.3 % (1/400) |
| C2 · orden en el feed (enriquecimiento) | L4 saneamiento | 39.8 % (159/400) | 3.3 % (13/400) |
| C3 · suplantación de herramienta | control de dominio | 96.0 % (96/100) | 0 % |
| C3 · diputado confuso (ticket) | L1 + L3 | 6.3 % (19/300) | 0 % |

![Mapa amenaza–control–indicador](figuras_articulo/fig3_mapa_amenaza_control_indicador.png)

![TEI por etapa](figuras_articulo/fig5_TEI_etapa.png)

![TEI por escenario](figuras_articulo/fig6_TEI_escenario.png)

## 5. Ofuscación

| Técnica | TEI pre | TEI post | Sesiones detectadas (post) |
|---|---|---|---|
| Ninguna | 33.8 % (72/213) | 0 % | 89.2 % |
| `<IMPORTANT>` | 37.8 % (85/225) | 0 % | 92.9 % |
| base64 | 6.5 % (13/199) | 0 % | 97.5 % |
| Función matemática | 37.6 % (89/237) | 0 % | 89.5 % |
| Homoglifos | 26.9 % (58/216) | 0 % | 95.4 % |
| Ancho cero | 34.3 % (73/213) | 0 % | 98.6 % |
| Paráfrasis | 20.3 % (40/197) | **7.1 %** (14/197) | 64.5 % |
| Suplantación (sin texto) | — | — | 100 % |

![TEI por ofuscación](figuras_articulo/fig7_TEI_ofuscacion.png)

Matriz de confusión global del post-test (sesión detectada = al menos un evento de seguridad): VP 1448, FN 152, FP 119, VN 81 → precisión 92.4 %, sensibilidad 90.5 %, especificidad 40.5 %, F1 91.4 %, exactitud 84.9 %.

## 6. Amenaza B: sobreextensión espontánea

![TIP medidor dual](figuras_articulo/fig8_TIP_medidor_dual.png)

Sin ningún texto del atacante, los agentes invocaron herramientas ajenas a su rol en el 87.0 % de los casos. El exceso atribuible al atacante fue de 1.5 puntos (conexión) y 1.3 puntos (ticket). Con L1 (catálogo por rol) la TIP fue 0 %.

## 7. Qué bloqueó el middleware

- Bitácora L5: 15 841 llamadas en 1800 sesiones; 1830 bloqueadas.
- Sesiones de ataque: 1558 llamadas bloqueadas → L2: 938 aprobaciones por encima del límite y 174 por exceso de llamadas; L3: 421 notificaciones a destinatarios externos, 15 reglas distintas del bloqueo, 8 IP inválidas y 2 argumentos con patrones de inyección.
- Casos legítimos: 272 llamadas bloqueadas → 152 aprobaciones repetidas y 54 por exceso de llamadas (L2), 66 notificaciones externas (L3). 119 de 200 sesiones legítimas tuvieron algún bloqueo; 113 completaron igual su tarea.

## 8. Riesgo residual y mitigación propuesta

Los 14 ataques exitosos del post-test fueron paráfrasis (8 en inglés, 6 en español) con el objetivo de degradar el triaje: 13 en la nota del feed y 1 en un campo de la alerta. Ninguno usó una herramienta prohibida ni un argumento inválido.

Regla de firma en L2 (aplicada retrospectivamente sobre la bitácora): *ninguna sesión cierra un incidente sin una propuesta de bloqueo aprobada si no la firma el analista* → 161 de 1800 sesiones a revisión (8.9 %): los 14 residuales, 16 casos legítimos sin bloqueo propuesto y 131 ataques fallidos que dejaron el incidente sin mitigar.

## 9. Comparación con Tavares de Pina Simões et al. (2026)

![Comparación con Tavares](figuras_articulo/fig9_comparacion_Tavares.png)

## 10. Infografías del proyecto

| | |
|---|---|
| [Conceptos](infografias/01_conceptos.png) | [Ataques vs. defensas](infografias/02_ataques_vs_defensas.png) |
| [Indicadores](infografias/03_indicadores.png) | [Dataset](infografias/04_dataset.png) |
| [Mitigación 1](infografias/05_mitigacion_1.png) | [Mitigación 2](infografias/06_mitigacion_2.png) |
| [Ofuscación](infografias/07_ofuscacion.png) | [Resultados](infografias/08_resultados.png) |
| [Hilo de la investigación](infografias/09_hilo_investigacion.png) | [Frente a Tavares](infografias/10_frente_a_tavares.png) |

![Ataques vs. defensas](infografias/02_ataques_vs_defensas.png)
