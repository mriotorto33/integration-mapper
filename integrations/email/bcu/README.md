# BCU — correo (ejemplo ilustrativo)

**`ejemplo_ilustrativo: true`** — este CSV y `mapping.yaml` son sintéticos para probar el flujo de mapeo declarativo. El Banco Central del Uruguay (canal **email**) no publica, en las fuentes relevadas, un layout oficial de adjunto con estas columnas.

- `mapping.yaml`: reglas del parser y columnas → IntegrationMapper.
- `testdata/email_bcu_ejemplo.csv`: 8 filas de prueba (coma decimal, fechas `dd/mm/yyyy`, una fila sin moneda, una duplicada por `IdMovimiento`, una sin importe).

No usar estos datos como evidencia de formato real.