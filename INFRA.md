# Infraestructura

## Servicios (Docker Compose)

| Servicio | Qué hace | Puerto en el host |
| --- | --- | --- |
| `db` | PostgreSQL 16 (`postgres:16-alpine`), volumen `pgdata` | 5432 (solo `127.0.0.1`) |
| `migrate` | Aplica `migrations/*.sql` (001–008) y termina | — |
| `mock-source` | Mock de la API de IntegrationMapper (`POST /api/transacciones`) | 8000 |
| `mcp` | MCP HTTP de solo lectura, con token Bearer | 8001 |
| `scheduler` | Ciclos de relevamiento, exportación y carga | — |

Cada servicio Python define su `DATABASE_URL` hacia `db:5432` en `environment`; el `.env` del host usa `127.0.0.1`.

## PostgreSQL

La imagen persiste los datos en el volumen `pgdata`. En el **primer arranque** de un volumen nuevo, Postgres ejecuta los scripts de `./db/init` (montado en `/docker-entrypoint-initdb.d`, solo lectura). Si el volumen ya existía, esos scripts **no** se vuelven a ejecutar.

Las contraseñas de `POSTGRES_PASSWORD` y `MCP_DB_PASSWORD` del `.env` solo se aplican al crear el volumen. Cambiarlas en el `.env` después **no** cambia la contraseña dentro de la base (ver «Rotación»).

### Rol de solo lectura para el MCP (`integration_mapper_ro`)

`db/init/01_readonly_role.sh` (bash, finales de línea LF, modo ejecutable; `.gitattributes` fuerza LF en `*.sh`) crea el rol `MCP_DB_USER` con contraseña `MCP_DB_PASSWORD`. Ambas deben estar en `.env`; si falta alguna o la contraseña está vacía, el script falla y el init de la base falla con él. El script no imprime la contraseña y usa `psql` con `ON_ERROR_STOP=1`.

El rol recibe:

- `CONNECT` sobre `POSTGRES_DB` y `USAGE` en el esquema `public`
- `SELECT` sobre las tablas existentes
- `ALTER DEFAULT PRIVILEGES` para que las tablas que cree el usuario de migraciones (`POSTGRES_USER`) también le den `SELECT`

El servicio `mcp` se conecta con `postgresql://${MCP_DB_USER}:${MCP_DB_PASSWORD}@db:5432/${POSTGRES_DB}`.

Verificado: en `pg_stat_activity` el MCP aparece como `integration_mapper_ro`; un `DELETE` con ese rol da `permission denied`; y en un volumen nuevo el script crea el rol (clon limpio).

### Volúmenes existentes

Si el volumen `pgdata` ya existía antes del init, hay que crear el rol a mano o recrear el volumen. **No uses `docker compose down -v` con datos que quieras conservar**: borra los datos. Hacé un respaldo antes (ver abajo).

## Seguridad del MCP

- Solo lectura por diseño (no tiene herramientas que escriban) y por permisos de la base (`integration_mapper_ro`).
- HTTP: todas las rutas exigen `Authorization: Bearer <MCP_TOKEN>` (comparación con `hmac.compare_digest`), **excepto `GET /health`, que es público a propósito** para el healthcheck. El servidor no arranca sin `MCP_TOKEN`.
- Stdio: para Claude Desktop en la misma máquina; no usa token, usa la conexión directa de `integration_mapper_ro`.
- El MCP no lleva clave de LLM ni sale a internet.

## Rotación de la contraseña del administrador

La contraseña de `POSTGRES_USER` se cambia **dentro** de la base y después en `.env`:

```sql
ALTER ROLE <POSTGRES_USER> WITH PASSWORD '<nueva>';
```

Después actualizá `POSTGRES_PASSWORD`, `DATABASE_URL` y `TEST_DATABASE_URL` en `.env`, recreá los servicios (`docker compose up -d`) y verificá la contraseña por la red de Docker, no por localhost:

```bash
docker compose exec -e PGPASSWORD=<nueva> db psql -h db -U <POSTGRES_USER> -d <POSTGRES_DB> -c "select 1"
```

Dentro del contenedor, las conexiones por socket y por `127.0.0.1` son `trust` (no piden contraseña); solo `-h db` pasa por la red de Docker y la valida. Probá también una contraseña equivocada: debe fallar.

## Logs

Salida de los servicios en JSON, con enmascarado de `sk-ant-...` y `Bearer ...`. Las líneas de acceso del servidor HTTP (uvicorn) salen en el formato de texto estándar de uvicorn, no en JSON. Se vieron con `docker compose logs mcp`.

## Respaldos

Antes de migrar, consolidar, regenerar datos, limpiar o rotar contraseñas:

```bash
docker compose exec db pg_dump -U <POSTGRES_USER> -Fc -f /tmp/pre_operacion.dump <POSTGRES_DB>
docker compose cp db:/tmp/pre_operacion.dump ./pre_operacion.dump
```

Usá `docker compose cp` para copiar el archivo: redirigir con `>` en PowerShell lo corrompe (lo reescribe en UTF-16). Los `*.dump` están en `.gitignore`.

Un respaldo no vale hasta restaurarlo: el de antes de la rotación se restauró en una base aparte y se compararon los recuentos. No doy por válidos respaldos anteriores que no se probaron así.

## Seed (datos relevados)

`db/seed/seed.sql` es un volcado de **solo datos** (sin secretos) generado con `pg_dump` 16 (cada volcado trae un token `\restrict` aleatorio, por lo que dos volcados idénticos difieren en esas líneas). Se carga después de `migrate` con `--single-transaction` (ver `README.md`). Cargarlo dos veces falla por claves duplicadas; en una carga previa por error quedaron desactivados los disparadores de `survey_runs` y hubo que reactivarlos con `ALTER TABLE ... ENABLE TRIGGER ALL`.

## Operación local

- Con la carpeta de otro clon (otro proyecto de Compose) los volúmenes son distintos pero los puertos 5432/8000/8001 se pisan: bajá un stack antes de levantar el otro.
- Nunca restablecer Docker de fábrica ni purgar volúmenes.

## Llevarlo a producción

Lo que **existe hoy** y lo que **habría que agregar**. Lo segundo no está implementado.

### Monitoreo y alertas
- **Hoy:** `GET /health` en el mock y en el MCP; logs en JSON con enmascarado de claves; cada relevamiento deja un registro en `survey_runs` (estado `success`, `completed_partial` o `failed_sources`, con las fuentes omitidas) y cada cambio queda en `change_log`.
- **Falta:** nadie mira esos datos. Habría que juntar los logs en un sistema central, medir (relevamientos fallidos o parciales, antigüedad de la última corrida exitosa, errores 5xx del MCP, conexiones y espacio de la base, gasto del LLM) y alertar a una persona cuando la última corrida exitosa supere un umbral (por ejemplo, el doble del intervalo programado) o cuando el MCP o la base no respondan.

### Backups
- **Hoy:** `pg_dump` manual antes de operaciones riesgosas, probado restaurándolo en una base aparte (ver «Respaldos»). El seed versionado reconstruye los datos relevados, pero no el historial posterior.
- **Falta:** respaldo programado (diario) con retención, copia fuera del servidor, y una prueba de restauración periódica. Con PostgreSQL gestionado, usar su recuperación a un punto en el tiempo. Definir cuánto dato se tolera perder y cuánto tiempo se tolera sin servicio.

### Seguridad
- **Hoy:** claves solo en `.env` (ignorado por Git, con escaneo previo al commit); MCP de solo lectura por diseño y con rol `integration_mapper_ro` (solo `SELECT`); token Bearer comparado en tiempo constante; Postgres publicado solo en `127.0.0.1`; verificación TLS siempre activa; respeto de `robots.txt`; sin LinkedIn; logs sin claves.
- **Falta:** un gestor de secretos en lugar del `.env`, rotación periódica de claves y contraseñas, un token por cliente en vez de uno compartido, TLS delante del MCP HTTP (un proxy inverso), `/health` sin detalles internos, límites de tasa en el MCP, y actualización de imágenes y dependencias con escaneo de vulnerabilidades.

### Escalabilidad
- **Hoy:** una sola base, un scheduler y un MCP; volumen chico (cientos de contrapartes).
- **Hacia dónde:** el MCP no guarda estado y solo lee, así que se replica detrás de un balanceador y puede apuntar a una réplica de lectura. El scheduler debe ser **una única instancia** (o usar un bloqueo) para no duplicar relevamientos. Como los registros solo se agregan, la base crece: habría que indexar por las claves de las vistas `latest_*`, y particionar o archivar versiones viejas. Sumar países o contrapartes significa agregar filas y fuentes, no cambiar el esquema.

### Costos
- **Hoy:** el único gasto variable es el LLM (Claude Haiku 5.5): un relevamiento chico costó fracciones de centavo y la corrida más grande unos pocos centavos. Hay tope de páginas y de tokens por corrida, `--dry-run` con estimación de costo, caché de respuestas del modelo y relevamiento desactivable (`SCHEDULER_SKIP_SURVEY`).
- **Falta:** presupuesto mensual con alerta de gasto en la consola del proveedor, y medir el costo real por corrida en producción. El costo de infraestructura (cómputo, base gestionada, almacenamiento de respaldos, tráfico) no lo estimé: depende de la nube y del volumen.

### Qué pasa si algo falla
- **Una fuente falla** (timeout, 429, 5xx, certificado, robots.txt ilegible): esa fuente queda marcada con el motivo y la corrida sigue con las demás; no se registran datos de una fuente que no se pudo leer.
- **El modelo devuelve algo inválido:** cada afirmación se valida por separado; lo inválido se descarta con registro del motivo y lo válido se guarda. La caché evita volver a pagar por el mismo fragmento.
- **Se corta o se agota el tope:** la corrida queda `completed_partial` y lista lo omitido; la siguiente puede retomarlo.
- **El LLM o su clave no están:** el scheduler omite el relevamiento y sigue con el resto del ciclo.
- **La base cae:** el MCP deja de responder consultas hasta que vuelva; nada se pierde, porque el relevamiento no corre sin base. Recuperación: reiniciar el servicio y, si el volumen se perdió, restaurar el último respaldo y recargar el seed.
- **Un dato cambia o desaparece en la fuente:** el historial conserva las versiones anteriores y `change_log` registra el cambio.
- **Qué no está resuelto:** no hay reintento automático de un relevamiento fallido más allá de la siguiente corrida programada, ni alerta si nadie mira el estado (ver «Monitoreo»).

## Anexo: qué habría que cambiar para MySQL

Análisis, no probado. Se eligió PostgreSQL 16 por lo siguiente, y esto es lo que se pierde o cambia con MySQL:

- **Vistas de «última versión»:** usan `DISTINCT ON`. En MySQL 8 se reescriben con `ROW_NUMBER() OVER (PARTITION BY ... ORDER BY ...)`.
- **`JSONB`:** pasa a `JSON`; se pierden los operadores y los índices GIN, y las consultas sobre campos internos se reescriben con funciones `JSON_*`.
- **Migraciones:** en Postgres el DDL es transaccional (una migración falla entera o se aplica entera). En MySQL el DDL hace commit implícito, así que una migración fallida puede dejar el esquema a medias.
- **Inserciones idempotentes:** `ON CONFLICT` pasa a `ON DUPLICATE KEY UPDATE` o `INSERT IGNORE`.
- **Rol de solo lectura:** la sintaxis de `GRANT` es parecida, pero no existe `ALTER DEFAULT PRIVILEGES`; habría que otorgar `SELECT` tras cada migración.
- **Driver, seed y backups:** otro driver en `app/db`, `mysqldump` en lugar de `pg_dump`, y el seed hay que regenerarlo.
- **Collations:** la comparación de textos por defecto en MySQL no distingue mayúsculas; afecta a slugs y a la unicidad por país + slug.

## Apéndice: reflexión sobre llevar el sistema a multi-nube y multitenant (no implementada)

**Nada de esta sección está implementado en este repositorio.** Lo que sí hay hoy es Docker Compose, migraciones SQL propias (`python -m app.migrate`) y PostgreSQL.

### Propuesta de evolución (visión de arquitectura)

Si tuviera que operar un producto de conciliación con muchos clientes y despliegues en varias nubes, combinaría imagen base uniforme, esquema versionado y aprovisionamiento declarativo:

1. **Imágenes base con Packer (u herramienta similar).** Un artefacto de SO + runtime + hardening común, parametrizable para modos **multitenant** (varios clientes en la misma base) y **single-tenant** (clientes grandes aislados), de modo que un host nuevo en cualquier nube arranque con la misma receta.
2. **Migraciones de esquema y lógica en SQL bajo control de versiones.** Scripts ordenados (p. ej. Flyway o el flujo actual de migraciones ampliado) aplicados desde CI, con registro de la versión de cada base. En escenarios con procedimientos almacenados o reglas de negocio en la base, esos objetos vivirían en el mismo repositorio y el mismo pipeline.
3. **Infraestructura como código agnóstica de nube.** Con imagen y esquema como código, el único cambio entre regiones o proveedores sería la capa de aprovisionamiento (redes, balanceadores, secretos).

### Límites de la propuesta

- Versionar scripts no resuelve por sí solo concurrencia ni aislamiento lógico entre clientes en multitenant.
- Este repo usa PostgreSQL y un migrador propio; portar a otro motor implica los cambios del anexo «MySQL».
- Quedan abiertos: gestor de secretos por entorno, política de retención y archivado de historial, cadencia de parches de imagen y quién opera esos ciclos.