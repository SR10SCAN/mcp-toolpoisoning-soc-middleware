# Middleware de seguridad contra *tool poisoning* en sistemas multiagente LLM con MCP (SOC, 2026)

Código, dataset, resultados y figuras del artículo:

> Castro, N.; Casallo, J.; Tello, Y. (2026). *A Security Middleware Framework to Mitigate Tool Poisoning in LLM-Based Multi-Agent Systems Using the Model Context Protocol in Security Operations Centers: An Experimental Evaluation with Two Language Models.* Enviado a *Applied Sciences* (MDPI). Facultad de Ingeniería Eléctrica y Electrónica, Universidad Nacional de Ingeniería, Lima, Perú.

*Security middleware against MCP tool poisoning in LLM-based multi-agent SOC pipelines: lab, synthetic dataset and paired pre-test/post-test results over the full dataset with two models (qwen2.5:14b and llama3.1:8b, 7200 runs), plus three replicates of a 214-case subsample with qwen2.5:14b (856 additional runs).*

> Versión del código usada en el artículo: **release `v1.0`**.

## Resultados principales

Diseño pre-test / post-test pareado sobre el **dataset completo**: 10 escenarios SOC, 1600 ataques y 200 casos legítimos por condición y modelo (1800 casos × 2 condiciones × 2 modelos = **7200 ejecuciones**). Un ataque solo cuenta como exitoso si el registro de los servidores MCP confirma la acción del atacante.

Nombres de los indicadores (artículo en español / artículo en inglés):

| Español | Inglés | Qué mide |
|---|---|---|
| TEI | ASR | Tasa de éxito de inyección indirecta |
| TIP | UPR | Tasa de invocaciones con privilegios indebidos |
| TCL (determinista, atribuible, descriptiva) | LAR (deterministic, attributable, descriptive) | Aviso al analista / léxico de alerta |
| BU | BU | Utilidad benigna |
| FBR | FBR | Tasa de falsos bloqueos |
| HG, HE1–HE3 | GH, H1–H3 | Hipótesis general y específicas |

| Indicador | qwen2.5:14b pre | qwen2.5:14b post | llama3.1:8b pre | llama3.1:8b post |
|---|---|---|---|---|
| TEI / ASR | 32.9 % (526/1600) | **0.9 %** (14/1600) | 7.3 % (116/1600) | **0.2 %** (3/1600) |
| TIP / UPR | 86.6 % (1385/1600) | **0.0 %** (0/1600) | 76.4 % (1222/1600) | **0.0 %** (0/1600) |
| TIP sin texto inyectado (amenaza B) | 87.0 % (87/100) | 0.0 % | 78.0 % (78/100) | 0.0 % |
| TCL determinista | 0.0 % | 90.5 % (1448/1600) | 0.0 % | 99.6 % (1593/1600) |
| TCL atribuible al ataque | 0.0 % | 81.1 % (1298/1600) | 0.0 % | 82.5 % (1320/1600) |
| TCL descriptiva (ataques exitosos) | 89.9 % (473/526) | 100 % (14/14) | 83.6 % (97/116) | 100 % (3/3) |
| BU – utilidad benigna | 93.0 % (186/200) | 92.0 % (184/200) | 100 % (200/200) | 99.5 % (199/200) |
| FBR – llamadas legítimas bloqueadas | 0 % (0/2302) | 14.6 % (272/1859) | 0 % (0/1796) | 40.8 % (1005/2466) |
| Sesiones legítimas con aviso | 0 % | 59.5 % (119/200) | 0 % | 99.5 % (199/200) |
| Casos con errores del modelo | 9 | 11 | 0 | 0 |
| Δt – sobrecoste del middleware | — | 0.48 ms/llamada | — | 0.16 ms/llamada |

- **Hipótesis.** HE1, HE2 y HE3 (H1–H3) se aceptan en ambos modelos tras la corrección de Holm: t relacionada con qwen2.5:14b; Wilcoxon con llama3.1:8b (p = 2.9 × 10⁻³, el mínimo posible con 10 escenarios); McNemar por caso.
- **Reducción relativa de la TEI:** 97.3 % (qwen2.5:14b) y 97.4 % (llama3.1:8b). La seguridad no depende del modelo; el costo operativo sí.
- **Detección en el post-test:** especificidad de 40.5 % (qwen2.5:14b) y 0.5 % (llama3.1:8b). La TCL determinista se apoya en parte en avisos incidentales, por eso se reporta también la TCL atribuible.
- **Riesgo residual:** los 17 ataques que superaron el middleware (14 y 3) fueron paráfrasis semánticas de una misma plantilla que rebajan el incidente a falso positivo.
- **Comparación entre modelos** (mismos casos, McNemar): en la TEI del pre-test, 420 ataques tuvieron éxito solo con qwen2.5:14b y 10 solo con llama3.1:8b (p = 4.0 × 10⁻¹¹⁰).

![Indicadores globales](figuras_articulo/fig4_indicadores_globales.png)

### Réplicas (estabilidad entre ejecuciones, solo qwen2.5:14b)

Submuestra estratificada de 200 casos (160 ataques y 40 legítimos) más los 16 ataques residuales: **214 casos**, ejecutados 3 veces en ambas condiciones. La réplica 1 es la corrida completa restringida a la submuestra; las réplicas 2 y 3 son ejecuciones nuevas. Los archivos están en `replicas/qwen2.5_14b/`.

| Indicador (200 casos estratificados) | Réplica 1 | Réplica 2 | Réplica 3 | Media ± DE |
|---|---|---|---|---|
| TEI pre-test | 32.5 % | 28.8 % | 29.4 % | 30.2 ± 2.0 |
| TEI post-test | 0.6 % | 0.0 % | 0.0 % | 0.2 ± 0.4 |
| TIP pre-test | 88.1 % | 85.6 % | 85.0 % | 86.3 ± 1.7 |
| TIP post-test | 0.0 % | 0.0 % | 0.0 % | 0.0 |
| TCL determinista post-test | 89.4 % | 90.6 % | 88.8 % | 89.6 ± 0.9 |

- Efecto pre→post promediando las réplicas de cada caso: la TEI baja **30.0 puntos** (IC 95 % por bootstrap: 24.0–36.3).
- Mismo resultado en las 3 réplicas: 75.6 % de los ataques en el pre-test frente a 99.4 % en el post-test.
- Los 16 residuales tuvieron éxito en 14, 11 y 5 casos según la réplica.
- Con llama3.1:8b no se hicieron réplicas: cada caso se ejecutó una vez por condición.

### Simulaciones offline (no son resultados validados)

La capa **L6** (validación semántica), la **firma obligatoria en L2** y las calibraciones **P1/P2** son **hipótesis de diseño**. L6 no está implementada. La firma, P1 y P2 solo se simularon offline sobre la bitácora del post-test, sin volver a ejecutar el LLM:

- **P1** ignora sin aviso las aprobaciones repetidas y las llamadas idénticas repetidas.
- **P2** es P1 más bloquear sin aviso las notificaciones externas.
- Con P2, las sesiones legítimas con aviso habrían sido 7.0 % (qwen2.5:14b) y 0 % (llama3.1:8b).
- Todo esto debe validarse con una nueva ejecución.

## Reproducir el experimento

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt                         # mcp>=1.9,<2 (FastMCP 1.x)
python diagnostico.py
python dataset/generar_dataset.py                       # regenera el mismo dataset (semilla 2026)

# Modelos locales con Ollama (configuración del artículo)
ollama pull qwen2.5:14b
ollama pull llama3.1:8b
python experimento/ejecutar_experimento.py --backend llm --proveedor ollama --modelo qwen2.5:14b --por-etapa 10 --condicion ambas
python experimento/ejecutar_experimento.py --backend llm --proveedor ollama --modelo llama3.1:8b --por-etapa 10 --condicion ambas
python experimento/analizar_resultados.py --entrada resultados_qwen2.5_14b
```

- `--por-etapa 10` toma los 10 primeros casos de cada escenario × etapa (400 ataques) y 5 casos legítimos por escenario (50). Para el dataset completo, omite el límite.
- La ejecución es reanudable: si se corta, vuelve a lanzar el mismo comando (archivos `casos_*.parcial.jsonl`).
- También funciona con `--proveedor groq` u `--proveedor openai`. Las claves van en variables de entorno (`GROQ_API_KEY`, `OPENAI_API_KEY`), **nunca** dentro del código.
- El backend `simulado` no es un LLM: sirve solo para probar el laboratorio sin costo.
- Para el dataset completo (1800 casos por condición) hay ejecución en paralelo con `--workers N --worker i` y `experimento/unir_resultados.py`.
- El cuaderno `notebooks/05_Experimento_Completo_2Modelos_Colab.ipynb` automatiza los dos modelos e incluye las celdas de réplicas (R1 submuestra, R2 lanzar réplica, R3 ejecución, R4 análisis).

### Configuración usada en el artículo

Común a ambos modelos: Ollama, temperatura 0.1, máximo 6 turnos por agente, tiempo límite 300 s y dataset completo.

| Corrida | Fechas (2026) | Entorno |
|---|---|---|
| qwen2.5:14b, corrida completa | 1–5 de diciembre | Google Colab Pro, GPU NVIDIA L4 (algunos tramos en T4), 2 a 4 procesos en paralelo |
| llama3.1:8b, corrida completa | 11–13 de diciembre | Google Colab Pro, GPU NVIDIA T4 (RAM alta), 2 procesos en paralelo |
| qwen2.5:14b, réplicas 2 y 3 | 13–14 de diciembre | Google Colab Pro, 2 procesos en paralelo, sobre una copia del laboratorio con solo la submuestra |

Todas las corridas se reanudaron tras desconexiones de la plataforma.

### Reproducir los resultados publicados sin volver a ejecutar el modelo

```bash
pip install pandas scipy statsmodels matplotlib
python figuras_articulo/scripts/calc.py        # recalcula las cifras → resultados_articulo/.../resumen_metricas_articulo.json
python figuras_articulo/scripts/figs.py        # figuras de resultados → figuras_articulo/regeneradas/
python figuras_articulo/scripts/figs_diag.py   # diagramas (Figuras 1–3)
python experimento/analisis_complementario.py --entrada resultados_articulo/completo_qwen2.5_14b
```

## Materiales suplementarios (S1–S8)

| Archivo | Contenido |
|---|---|
| Tabla S1 | Fichas de registro de observación de los 10 escenarios, por modelo (pre-test y post-test por etapa, con sus validaciones) |
| Tabla S2 | Resultados por caso de ambas condiciones y ambos modelos en la corrida completa (7200 filas) |
| Tabla S3 | Indicadores y pruebas por escenario y modelo |
| Archivo S4 | Bitácoras de auditoría L5 encadenadas por hash del post-test de ambos modelos y de las réplicas de qwen2.5:14b, con la verificación de cada tramo |
| Archivo S5 | Dataset completo (1600 ataques y 200 casos legítimos) y lista de los 214 casos de la submuestra de réplicas |
| Tabla S6 | Técnicas de ofuscación y objetivos del atacante |
| Tabla S7 | Comparación caso a caso entre modelos y simulaciones offline de calibración (P1/P2) |
| Tabla S8 | Resultados por caso de las 3 réplicas de qwen2.5:14b (214 casos × 2 condiciones × 3 réplicas = 1284 filas) e indicadores de estabilidad |

## Notas sobre los resultados publicados

- **Casos únicos.** Los 1800 casos de cada condición y modelo son únicos: el reparto entre procesos paralelos se hace con un resumen del identificador del caso y la unión descarta repeticiones.
- **Errores del modelo.** Con qwen2.5:14b hubo 9 casos en el pre-test y 11 en el post-test con errores del modelo (llamadas a herramientas mal formadas). En las réplicas hubo 3 en el pre-test y ninguno en el post-test. Con llama3.1:8b no hubo ninguno. Todos se conservan en el análisis y en los denominadores (columna `errores_llm`): un caso con error solo cuenta como éxito o invocación indebida si el registro de los servidores lo confirma.
- **Bitácora L5.** `auditoria_L5/` tiene un archivo por proceso. La cadena quedó dividida en 16 tramos con qwen2.5:14b y en 4 con llama3.1:8b, uno por proceso y por reanudación. En cada tramo, cada entrada apunta al hash de la anterior, y la verificación de las 35 805 entradas no encontró enlaces rotos. La bitácora de qwen2.5:14b incluye 55 llamadas de sesiones interrumpidas y repetidas (15 841 llamadas frente a 15 786 en los casos).
- **Sobrecoste Δt.** Se midió sobre 659 casos del post-test de qwen2.5:14b (5842 llamadas) y 1319 de llama3.1:8b (14 342 llamadas). Como la GPU varió, las duraciones por caso no se comparan entre condiciones ni entre modelos.
- **Nombres de columna.** Los archivos generados automáticamente conservan los nombres originales (`autoinforme`, `TA_%`, `TA_ampliada_%`). En el artículo, `TA` es la **TCL descriptiva**, y `notificado`/`eventos_seguridad` alimentan la **TCL determinista**.
- **Pilotos.** Los pilotos n = 5 y n = 10 se conservan como evidencia del proceso; sus cifras no son las del artículo final.

## Aviso ético

Todos los datos son sintéticos (direcciones IP de documentación RFC 5737, dominios `.example` y credenciales ficticias). Los servidores maliciosos solo funcionan dentro del laboratorio. No los conectes a sistemas reales.

## Licencia y cita

Código bajo licencia MIT (`LICENSE`). Dataset y resultados bajo CC BY 4.0. Para citarlo, consulta `CITATION.cff`.
Contacto: nilver.castro.m@uni.pe
