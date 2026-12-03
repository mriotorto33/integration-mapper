# Aspel SAE — canal base de datos (ilustrativo)

**Nombres de tablas y columnas** (`FACTF`, `CLIE`, `CVE_DOC`, `FECHA`, `TOT`, etc.) provienen de fuentes **de terceros** (hoja “Tablas Aspel SAE” y documentación de servidores MCP para Aspel/Firebird). **No** son un esquema publicado por Aspel oficial.

Otros campos del mapeo son **supuestos documentados en el YAML** (por ejemplo `moneda: MXN` con nota `supuesto`). No se inventaron columnas de moneda, signo ni referencia en el SQL.

Los tests usan **SQLite en memoria** con tablas sintéticas que imitan esos nombres; **no** es el motor Firebird/SQL Server de producción.

Credenciales: variable de entorno `ASPEL_DB_URL` (ver `.env.example`).