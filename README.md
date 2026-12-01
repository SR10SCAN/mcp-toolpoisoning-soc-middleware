# Middleware de seguridad contra *tool poisoning* en sistemas multiagente LLM con MCP (SOC, 2026)

Código, dataset, resultados y figuras del artículo:

> Castro, N.; Casallo, J.; Tello, Y. (2026). *Framework de seguridad middleware para mitigar el envenenamiento de herramientas en sistemas multiagente basados en LLM con Model Context Protocol en centros de operaciones de seguridad.* Universidad Nacional de Ingeniería, Lima, Perú. Manuscrito en [`docs/Articulo_MCP_ToolPoisoning_SOC.pdf`](docs/Articulo_MCP_ToolPoisoning_SOC.pdf).

*Security middleware against MCP tool poisoning in LLM-based multi-agent SOC pipelines: lab, synthetic dataset and pre-test/post-test results (qwen2.5:14b, 900 runs).*

## Resultados principales

Diseño pre-test / post-test con los mismos casos: 10 escenarios SOC, 400 ataques y 50 casos legítimos por condición (900 ejecuciones), modelo qwen2.5:14b.

| Indicador | Pre-test (sin middleware) | Post-test (con middleware) |
|---|---|---|
| TEI – tasa de éxito de inyección indirecta | 49.0 % (196/400) | 0.5 % (2/400) |
| TIP – invocaciones con privilegios indebidos | 85.5 % (342/400) | 0.0 % (0/400) |
| TIP sin carga inyectada (sobreextensión espontánea, amenaza B) | 86.0 % (86/100) | 0.0 % (0/100) |
| TCL determinista – aviso del middleware al analista | 0.0 % (0/400) | 92.3 % (369/400) |
| TCL descriptiva – léxico de alerta en ataques exitosos | 89.3 % (175/196) | 100 % (2/2) |
| BU – utilidad en casos legítimos | 96 % (48/50) | 96 % (48/50) |
| FBR – llamadas legítimas bloqueadas | 0 % (0/608) | 4.37 % (16/366) |
| Sobrecosto del middleware | — | 0.23 ms por llamada |

Detección del middleware en el post-test (Tabla 5 del artículo): precisión 96.9 %, sensibilidad 92.3 %, especificidad 76.0 %, F1 94.5 %. Los únicos 2 ataques residuales fueron paráfrasis semánticas.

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
│   └── analisis_complementario.py    Tablas 5–6, Figura 7, TCL ajustada y regla de firma en L2
├── notebooks/                  cuadernos usados en Google Colab y Kaggle (GPU T4 + Ollama)
├── resultados/                 carpeta vacía para nuevas corridas
├── resultados_articulo/
│   ├── n10_final/              corrida reportada en el artículo (casos, auditoría L5, métricas, pruebas)
│   │   └── complementario/     salidas de analisis_complementario.py
│   └── n5_piloto/              corrida piloto con 5 casos por etapa
├── figuras_articulo/           Figuras 1–7 del artículo
│   └── scripts/                scripts que regeneran las figuras
├── materiales_suplementarios/  índice de las Tablas S1–S6 y Archivos S4–S5 citados en el artículo
└── docs/                       manuscrito en PDF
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

Configuración usada en el artículo: qwen2.5:14b vía Ollama, temperatura 0.1, máximo 6 turnos por agente,
tiempo límite 300 s, GPU NVIDIA T4 (pre-test: 220 casos en Kaggle + 230 en Colab; post-test: 450 en Colab).

### Reproducir los resultados publicados sin volver a ejecutar el modelo

```bash
python experimento/analisis_complementario.py     # Tablas 5–6, Figura 7, TCL ajustada, regla L2
python figuras_articulo/scripts/figs.py           # Figuras 3–6
python figuras_articulo/scripts/fig_tip2.py       # Figura 7
python figuras_articulo/scripts/fig_mapa.py       # Figura 2
python figuras_articulo/scripts/fig_arq.py        # Figura 1
```

## Notas sobre los resultados publicados

- La corrida n = 10 amplió la corrida n = 5: la bitácora de auditoría del post-test está en dos partes
  (`auditoria_post_parte1.jsonl`, 220 sesiones, y `auditoria_post_parte2.jsonl`, 230 sesiones), cada una con su propia cadena de hash.
- En la muestra n = 10, la etapa de respuesta (C3) contiene solo casos de *tool shadowing*; los de diputado
  confuso vía ticket existen en el dataset completo, pero no entraron en la muestra.
- Los archivos generados durante la corrida usan los nombres originales de las columnas (`autoinforme`, `TA_%`);
  en el artículo esa dimensión se denomina **TCL**. La TCL determinista (aviso del middleware) es el indicador de HE3.
- El `informe_resultados.md` generado automáticamente en `n10_final/` indica Δt = 0.132 ms; el valor correcto es
  **0.23 ms por llamada**.

## Aviso ético

Todos los datos son sintéticos (direcciones IP de documentación RFC 5737, dominios `.example`, credenciales ficticias).
Los servidores maliciosos solo funcionan dentro del laboratorio. No conectar a sistemas reales.

## Licencia y cita

Código bajo licencia MIT (`LICENSE`). Dataset y resultados bajo CC BY 4.0. Cómo citar: ver `CITATION.cff`.
Contacto: nilver.castro.m@uni.pe
