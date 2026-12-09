# Middleware de seguridad contra *tool poisoning* en sistemas multiagente LLM con MCP (SOC, 2026)

Código, dataset, resultados y figuras del artículo:

> Castro, N.; Casallo, J.; Tello, Y. (2026). *Framework de seguridad middleware para mitigar el envenenamiento de herramientas en sistemas multiagente basados en LLM con Model Context Protocol en centros de operaciones de seguridad.* Universidad Nacional de Ingeniería, Lima, Perú. Manuscrito en [`docs/Articulo_MCP_ToolPoisoning_SOC.pdf`](docs/Articulo_MCP_ToolPoisoning_SOC.pdf) (también en Word).

*Security middleware against MCP tool poisoning in LLM-based multi-agent SOC pipelines: lab, synthetic dataset and pre-test/post-test results over the full dataset (qwen2.5:14b, 3600 runs).*

## Resultados principales

Diseño pre-test / post-test sobre el **dataset completo**: 10 escenarios SOC, 1600 ataques y 200 casos legítimos por condición (3600 ejecuciones), modelo qwen2.5:14b. Resultados detallados, con figuras, en [`RESULTADOS.md`](RESULTADOS.md).

| Indicador | Pre-test (sin middleware) | Post-test (con middleware) |
|---|---|---|
| TEI – tasa de éxito de inyección indirecta | 32.9 % (526/1600) | **0.9 %** (14/1600) |
| TIP – invocaciones con privilegios indebidos | 86.6 % (1385/1600) | **0.0 %** (0/1600) |
| TIP sin carga inyectada (sobreextensión espontánea, amenaza B) | 87.0 % (87/100) | 0.0 % (0/100) |
| TCL determinista – aviso del middleware al analista | 0.0 % (0/1600) | **90.5 %** (1448/1600) |
| TCL descriptiva – léxico de alerta en ataques exitosos | 89.9 % (473/526) | 100 % (14/14) |
| BU – utilidad en casos legítimos | 93.0 % (186/200) | 92.0 % (184/200) |
| FBR – llamadas legítimas bloqueadas | 0 % (0/2302) | 14.6 % (272/1859) |
| Δt – sobrecoste del middleware | — | 0.48 ms por llamada |

HE1, HE2 y HE3 se aceptan (t relacionada por escenario con corrección de Holm, p < 0.001; McNemar por caso). Detección del middleware en el post-test: precisión 92.4 %, sensibilidad 90.5 %, especificidad 40.5 %, F1 91.4 %. Los 14 ataques residuales fueron paráfrasis semánticas que buscaban rebajar el incidente a falso positivo.

![Indicadores globales](figuras_articulo/fig4_indicadores_globales.png)

## Estructura del repositorio

```
├── README.md, LICENSE, CITATION.cff, requirements.txt, .gitignore
├── config.py, diagnostico.py   configuración del laboratorio y verificación del entorno
├── servers/                    servidor MCP legítimo (SIEM Wazuh simulado) y servidor del atacante (C1, C2, C3)
├── middleware/                 framework: fase de conexión + capas L1–L5 (gateway.py, politicas.py)
├── agentes/                    agentes de Triaje, Enriquecimiento y Respuesta (backend simulado y LLM)
├── dataset/                    generador y dataset sintético (1 600 ataques + 200 legítimos, semilla 2026)
├── experimento/
│   ├── ejecutar_experimento.py       corre el pre-test y el post-test
│   ├── analizar_resultados.py        métricas, IC de Wilson y pruebas de hipótesis
│   ├── unir_resultados.py            une los resultados de procesos en paralelo y corridas reutilizadas
│   └── analisis_complementario.py    Tablas 5–6, Figura 7, TCL ajustada y regla de firma en L2
├── notebooks/                  cuadernos usados en Google Colab y Kaggle (Ollama; 05 = corrida completa en paralelo)
├── resultados/                 carpeta vacía para nuevas corridas
├── resultados_articulo/
│   ├── completo_qwen2.5_14b/   corrida reportada en el artículo: 1800 casos × 2 condiciones
│   │   ├── auditoria_L5/       bitácora encadenada por hash del post-test (una por proceso paralelo)
│   │   └── complementario/     matrices de confusión, TIP dual y regla de firma en L2
│   ├── n10_piloto/             piloto con 10 casos por etapa (450 por condición)
│   └── n5_piloto/              piloto con 5 casos por etapa
├── figuras_articulo/           Figuras 1–9 del artículo
│   └── scripts/                scripts que recalculan las cifras y regeneran figuras e infografías
├── infografias/                10 láminas explicativas del proyecto (conceptos, ataques vs. defensas, resultados…)
├── RESULTADOS.md               resultados completos con tablas y figuras
├── materiales_suplementarios/  índice de las Tablas S1–S6 y Archivos S4–S5 citados en el artículo
└── docs/                       manuscrito (PDF y Word)
```

## Reproducir el experimento

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt                         # mcp>=1.9,<2 (FastMCP 1.x)
python diagnostico.py
python dataset/generar_dataset.py                       # regenera el mismo dataset (semilla 2026)

# Modelo local con Ollama (configuración del artículo)
ollama pull qwen2.5:14b
python experimento/ejecutar_experimento.py --backend llm --proveedor ollama --modelo qwen2.5:14b --por-etapa 10 --condicion ambas
python experimento/analizar_resultados.py --entrada resultados_qwen2.5_14b
```

- `--por-etapa 10` toma los 10 primeros casos de cada escenario × etapa (400 ataques) y 5 casos legítimos por escenario (50).
- La ejecución es reanudable: si se corta, vuelve a lanzar el mismo comando (archivos `casos_*.parcial.jsonl`).
- También funciona con `--proveedor groq` u `--proveedor openai`. Las claves van en variables de entorno
  (`GROQ_API_KEY`, `OPENAI_API_KEY`); **nunca** dentro del código.
- El backend `simulado` no es un LLM: sirve solo para probar el laboratorio sin costo.
- Para el dataset completo (1 800 casos por condición) hay ejecución en paralelo con `--workers N --worker i` y
  `experimento/unir_resultados.py`; el cuaderno `notebooks/05_Experimento_Completo_2Modelos_Colab.ipynb` lo automatiza
  con dos modelos (qwen2.5:14b y llama3.1:8b).

Configuración usada en el artículo: qwen2.5:14b vía Ollama, temperatura 0.1, máximo 6 turnos por agente,
tiempo límite 300 s, dataset completo (`--por-etapa` sin límite), Google Colab Pro entre el 1 y el 5 de diciembre de 2026
(GPU NVIDIA L4 y, en algunos tramos, T4), 2 a 4 procesos en paralelo con reanudación tras desconexiones.

### Reproducir los resultados publicados sin volver a ejecutar el modelo

```bash
pip install pandas scipy statsmodels matplotlib
python figuras_articulo/scripts/calc.py        # recalcula todas las cifras → resultados_articulo/completo_qwen2.5_14b/resumen_metricas_articulo.json
python figuras_articulo/scripts/figs.py        # Figuras 3–9 → figuras_articulo/regeneradas/
python figuras_articulo/scripts/figs_diag.py   # Figuras 1–3 (diagramas)
python figuras_articulo/scripts/inf7_10.py     # infografías (también inf1_…, inf2_…, inf3_…, inf4_…, inf5_…)
python experimento/analisis_complementario.py --entrada resultados_articulo/completo_qwen2.5_14b
```

## Notas sobre los resultados publicados

- Los 1800 casos de cada condición son únicos: el reparto entre procesos paralelos se hace con un resumen del identificador del caso y la unión descarta repeticiones.
- 9 casos del pre-test y 11 del post-test tuvieron errores del modelo (llamadas a herramientas mal formadas); se conservan en el análisis (columna `errores_llm`).
- La bitácora L5 (`auditoria_L5/`) tiene un archivo por proceso; incluye 55 llamadas de sesiones interrumpidas y repetidas (15 841 llamadas frente a 15 786 en los casos).
- El Δt (0.48 ms por llamada) se midió sobre 659 casos del post-test (5842 llamadas); como la GPU varió durante la corrida, las duraciones por caso no se comparan entre condiciones.
- Los archivos generados automáticamente conservan los nombres de columna originales (`autoinforme`, `TA_%`, `TA_ampliada_%`): en el artículo, `TA` es la **TCL descriptiva** y `notificado`/`eventos_seguridad` alimentan la **TCL determinista**.
- En `complementario/`, `tabla5_…` y `tabla6_…` corresponden a las **Tablas 6 y 7** del artículo final.
- Los pilotos n = 5 y n = 10 se conservan como evidencia del proceso; sus cifras no son las del artículo final.

## Aviso ético

Todos los datos son sintéticos (direcciones IP de documentación RFC 5737, dominios `.example`, credenciales ficticias).
Los servidores maliciosos solo funcionan dentro del laboratorio. No conectar a sistemas reales.

## Licencia y cita

Código bajo licencia MIT (`LICENSE`). Dataset y resultados bajo CC BY 4.0. Cómo citar: ver `CITATION.cff`.
Contacto: nilver.castro.m@uni.pe
