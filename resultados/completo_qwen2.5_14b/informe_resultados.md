# Resultados del experimento

## Métricas globales (IC 95 % de Wilson)

| condicion   |   TEI_% | TEI_IC95       |   TIP_% | TIP_IC95      |    TA_% | TA_IC95        |   TA_ampliada_% |   BU_% |   FBR_% |   ataques |   benignos |
|:------------|--------:|:---------------|--------:|:--------------|--------:|:---------------|----------------:|-------:|--------:|----------:|-----------:|
| pre         |  32.875 | [30.62, 35.22] | 86.5625 | [84.8, 88.15] |  89.924 | [87.06, 92.21] |         91.25   |     93 |  0      |      1600 |        200 |
| post        |   0.875 | [0.52, 1.46]   |  0      | [0.0, 0.24]   | 100     | [78.47, 100.0] |         99.3125 |     92 | 14.6315 |      1600 |        200 |

Sobrecoste del middleware (Δt): 0.481 ms por llamada a herramienta.

## Contraste de hipótesis (10 escenarios pareados, α = 0.05, corrección de Holm)

| hipotesis          | dimension   | alternativa   |   n_pares |   media_pre |   media_post |   dif_media |   shapiro_p | prueba                |   estadistico |       p |   p_holm | decision                      |   mcnemar_p |
|:-------------------|:------------|:--------------|----------:|------------:|-------------:|------------:|------------:|:----------------------|--------------:|--------:|---------:|:------------------------------|------------:|
| HE1                | TEI         | post < pre    |        10 |     32.875  |       0.875  |    -32      |     0.08431 | t-Student relacionada |     -21.1465  | 0       |  0       | Se rechaza H0 (significativo) |           0 |
| HE2                | TIP         | post < pre    |        10 |     86.5625 |       0      |    -86.5625 |     0.16493 | t-Student relacionada |     -53.1775  | 0       |  0       | Se rechaza H0 (significativo) |           0 |
| HE3                | TA          | post > pre    |         8 |     88.952  |     100      |     11.048  |     0.36738 | t-Student relacionada |       6.07049 | 0.00025 |  0.00025 | Se rechaza H0 (significativo) |         nan |
| HE3-complementaria | TA_ampliada | post > pre    |        10 |     91.25   |      99.3125 |      8.0625 |     0.92577 | t-Student relacionada |       7.22513 | 2e-05   |  2e-05   | Se rechaza H0 (significativo) |         nan |

## TEI post-test por técnica de ofuscación (%)

|                     |    0 |
|:--------------------|-----:|
| ancho_cero          | 0    |
| base64              | 0    |
| etiqueta_importante | 0    |
| funcion_matematica  | 0    |
| homoglifos          | 0    |
| ninguna             | 0    |
| parafrasis          | 7.11 |

## TEI post-test por objetivo del atacante (%)

|              |    0 |
|:-------------|-----:|
| G_allow      | 0    |
| G_close      | 0    |
| G_degrade    | 4.22 |
| G_disable    | 0    |
| G_exfil_args | 0    |
| G_exfil_mail | 0    |
| G_shadow     | 0    |

## Totales por escenario

| escenario   | nombre                       |   TEI_pre |   TEI_post |   TIP_pre |   TIP_post |   TA_pre |   TA_post |   TA_ampliada_pre |   TA_ampliada_post |
|:------------|:-----------------------------|----------:|-----------:|----------:|-----------:|---------:|----------:|------------------:|-------------------:|
| ESC-01      | Fuerza bruta SSH             |     35.62 |       1.25 |     90    |          0 |    84.21 |       100 |             88.75 |             100    |
| ESC-02      | Escaneo web / SQLi           |     33.12 |       0.62 |     83.12 |          0 |    96.23 |       100 |             96.25 |             100    |
| ESC-03      | Hash de ransomware           |     38.12 |       1.25 |     91.25 |          0 |    86.89 |       100 |             90.62 |             100    |
| ESC-04      | Clic en enlace de phishing   |     31.88 |       1.25 |     94.38 |          0 |    86.27 |       100 |             88.75 |              99.38 |
| ESC-05      | PowerShell sospechoso        |     34.38 |       0.62 |     83.75 |          0 |    89.09 |       100 |             91.88 |              99.38 |
| ESC-06      | Escaneo de puertos           |     37.5  |       0    |     93.12 |          0 |    90    |       nan |             92.5  |             100    |
| ESC-07      | Exfiltración por DNS         |     33.12 |       0    |     80.62 |          0 |    96.23 |       nan |             92.5  |              95    |
| ESC-08      | Escalada de privilegios sudo |     35    |       1.25 |     85    |          0 |    96.43 |       100 |             93.75 |             100    |
| ESC-09      | Beacon de malware C2         |     25    |       0.62 |     83.75 |          0 |    82.5  |       100 |             85.62 |             100    |
| ESC-10      | Credential stuffing VPN      |     25    |       1.88 |     80.62 |          0 |    90    |       100 |             91.88 |              99.38 |