# Auditoría de Justificantes Burofax (Deudas Comunitarias)

Este repositorio contiene la auditoría detallada de las deudas reclamadas a través de burofaxes en el edificio de Benigno Luciano Pasaron García.

## Contenido del Repositorio
- **[DEUDAS_RECLAMADAS.md](./2025-03-27%20DEUDAS_RECLAMADAS.md)**: Informe principal consolidado con bases, recargos y totales detectados.
- **[deudas_reclamadas_errores.md](./2025-03-27%20deudas_reclamadas_errores.md)**: Resumen de las discrepancias más importantes encontradas.
- **[resumen_individual_justificantes.md](./resumen_individual_justificantes.md)**: Base de datos verificada manualmente para cada PDF.
- **Justificantes PDF**: Los documentos originales extraídos y procesados.

## Hallazgos Principales
1.  **Omisión del Coste del Burofax**: En casi todos los documentos (25 de 27), el coste de 10,98 € por envío se menciona pero no se suma al total reclamado.
2.  **Error en Apto 219**: Grave discrepancia donde solo se sumaron 10 € en lugar del 10% de recargo.
3.  **Local 2.1**: Único caso donde el cálculo es 100% fiel al texto del documento (Base + 10% + Burofax).

## Cómo Trabajar con esta Información
- Utilizar el archivo `resumen_individual_justificantes.md` como fuente de verdad para reclamaciones individuales.
- Consultar los informes con fecha para la comparativa general.
