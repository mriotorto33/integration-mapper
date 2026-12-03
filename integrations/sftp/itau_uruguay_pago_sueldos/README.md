# Itaú Uruguay — Pago de Sueldos (Formato Upload, Diseño Clásico)

**No es un extracto bancario ni un archivo de movimientos SFTP.** Es el **archivo de pagos** que el cliente sube por **Itaú Link Empresa** (portal). El importe del pago se registra en **debe** (haber vacío).

| | |
|---|---|
| **Fuente** | `uy-itau-formato-upload` |
| **URL** | https://www.itaulinkempresa.com.uy/ilestatic/manual/Formato_Upload_IEmpresa.pdf |
| **Consulta (relevamiento)** | 2026-11-19 |

### Citas del manual (páginas 2 y 3)

*Agregadas manualmente tras verificar el PDF, páginas 2 y 3, consultado 2026-11-20.*

| Tema | Cita literal |
|------|----------------|
| Aplicativo / tipo de pago | «Aplicativo 8888 Pago Sueldos» / «Tipo de Pago 2 Acreditación en Cuenta» |
| Moneda | «Código Moneda URGP Pesos Uruguayos US.D Dólares» |
| Monto | «Compuesto por 15 dígitos, de los cuales los últimos dos corresponden a los decimales» |
| Fecha | «El formato es DDMMMAA siendo el valor de mes, en caracteres en mayúsculas y en inglés.» |

### Supuestos del mapeo (no están en el PDF)

- **Año** en `DDMMMAA`: dos dígitos `AA` interpretados como **20AA**.
- **Importe al debe**: el monto del registro se carga en **debe** (haber vacío); convención IntegrationMapper para este archivo de pagos cargado por portal.
- **`concepto`:** «Pago de sueldos» (`nota: supuesto` en `mapping.yaml`).

**Referencia:** no se tiene en cuenta para acreditación en cuenta (según el PDF).

Registro único de **94 posiciones** sin prefijo de tipo (posiciones **1-based** en el manual; el YAML usa índices 0-based).

`testdata/itau_pago_sueldos_ejemplo.txt`: **datos sintéticos** solo para pruebas.