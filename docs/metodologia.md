# Metodología

## Fuentes y períodos

La historia mensual se reconstruye con una única edición del BCRA: noviembre de 2026, publicada el 26 de noviembre, con corte homogéneo a julio de 2026. No se empalman las versiones de la tesis y de la actualización.

El perfil etario y de clientes fintech corresponde al informe ITBA / Cámara Argentina Fintech de mayo de 2026, con información a febrero. La consulta del catálogo oficial ITBA el 6 de diciembre de 2026 encontró esa edición como la última enlazada. El comunicado de la Cámara de agosto y su presentación al Congreso de septiembre constituyen material complementario con otras coberturas.

- [Catálogo de informes ITBA](https://www.itba.edu.ar/informe-fintech/)
- [Comunicado Cámara Fintech, agosto de 2026](https://camarafintech.org/argentina-necesita-mas-y-mejor-credito/)
- [Presentación Cámara Fintech, septiembre de 2026](https://camarafintech.org/credito-fintech-presentacion-congreso/)

## Indicadores BCRA

`data/series.json` registra la ubicación de los indicadores en las hojas originales, URLs de descarga y hashes SHA-256.

- **Deudores:** cantidad de personas y empresas con deuda en el grupo de proveedores. Una persona puede pertenecer a más de un grupo; los grupos no se suman para obtener deudores únicos.
- **Saldo real:** saldo medio real por grupo, en millones de pesos, multiplicado por sus deudores y dividido por un millón para expresarlo en billones. La base de precios es julio de 2026. Se contrasta con los puntos publicados en el gráfico 4.
- **Irregularidad:** saldo en situaciones 3 a 5 sobre saldo total; no mide proporción de personas.
- **TNA:** tasa nominal anual informada. La metodología describe la ponderación por préstamos otorgados en el mes; la nota del gráfico la describe por saldos. Se conserva esa diferencia de formulación. No equivale a CFT, tasa real ni costo de fondeo.
- **Exclusividad PNFC:** deudores sin crédito de entidades financieras sobre total de deudores PNFC. No es una medida específica del grupo fintech ni identifica primeras incorporaciones al crédito formal.

En julio de 2024 el mínimo de deuda reportada pasó de $1.000 a $25.000. Se interrumpen las líneas y se suprimen comparaciones de indicadores que atraviesen ese límite. La historia también refleja cambios de reportantes y clasificación.

En el gráfico 4 del XLSX una cabecera figura como enero de 2025, aunque el PDF (página impresa 11) y el anexo mensual la identifican como enero de 2026. Se corrige únicamente en el control cruzado; la serie mensual se construye con las otras hojas.

## Perfil ITBA / Cámara Fintech

El informe incluye 38 empresas, entre ellas fintech con licencia bancaria. Su cobertura difiere del grupo fintech PNFC del BCRA y de ediciones anteriores del estudio. Los perfiles no se empalman.

El gráfico por edad utiliza la lámina 19 del informe. Los valores publicados son:

| Edad | Fintech | Entidades financieras |
|---|---:|---:|
| 18–29 | 22,6% | 11,2% |
| 30–39 | 28,1% | 20,4% |
| 40–59 | 39,0% | 39,8% |
| 60+ | 10,4% | 28,5% |

Las sumas pueden diferir de 100% por redondeo. Las entidades financieras de esa comparación excluyen fintech con licencia bancaria clasificadas en el grupo fintech.

Las láminas 14 y 18 informan 2,3 millones de clientes exclusivos fintech y 53,2% de participación de mujeres, respectivamente. El perfil conserva su fecha propia aunque se cambie el intervalo de las series BCRA.

## Fondeo

El crédito bancario es un stock mensual, en pesos de julio de 2026. Las emisiones de fideicomisos son flujos trimestrales, en pesos de agosto de 2026. No se suman ni constituyen una composición exhaustiva del fondeo.

Se muestran sólo trimestres completos dentro del intervalo seleccionado. El último período del archivo, rotulado `III-26`, contiene julio–agosto y se excluye por parcial.

## Controles y alcance

`validar.py` comprueba continuidad mensual, cifras de cierre, reconciliación de deudores PNFC, filtros, exportaciones y rutas Dash. `preparar_datos.py` contrasta la reconstrucción del saldo fintech con los puntos publicados y verifica la suma de deudores exclusivos y compartidos.

El trabajo es descriptivo. No identifica efectos causales de la tecnología o de las condiciones macroeconómicas sobre acceso al crédito o irregularidad.


Participación: saldo fintech dividido por la suma de saldos nominales de los siete grupos PNFC del mismo mes. No se suman deudores. La comparación con el sistema financiero procede del informe Cámara/ITBA de mayo de 2026, corte febrero de 2026 (25% de créditos vigentes; 3,3% del saldo). Género y exclusividad corresponden al mismo corte: 53,2% mujeres, 46,8% varones; 2,3 millones exclusivos y 5,8 millones compartidos.

Geografía: BCRA, informe PNFC de diciembre de 2023, cuadro 5, datos de junio de 2023. Deudores personas humanas sobre población de 15 años o más. Se conservan los porcentajes enteros publicados y las cantidades redondeadas en miles, sin reconstruir decimales. El corte tiene fecha propia y no responde al filtro mensual. Los datos transcritos y sus fuentes se conservan en `data/perfiles.json`.


Evolución de exclusivos y compartidos: 24 observaciones mensuales, marzo de 2024 a febrero de 2026, página 14 del informe Cámara/ITBA de mayo de 2026. Se transcriben las etiquetas publicadas en millones con un decimal, alineadas por mes. No se interpolan meses ni se empalma con la serie del total PNFC. El filtro mensual limita la serie al intervalo disponible; fuera de él se indica que no hay datos publicados. El CSV y la tabla incluyen las observaciones filtradas y su universo propio.
