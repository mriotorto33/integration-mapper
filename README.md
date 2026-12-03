# Integration mapper

Proyecto de **portfolio**: un mapa vivo de integraciones financieras que **releva fuentes públicas**, **detecta canales** por contraparte (API, correo, SFTP, base de datos) y **expone el resultado a un asistente** mediante un servidor [MCP](https://modelcontextprotocol.io/) de solo lectura, con historial append-only y evidencia por URL.

Documenta decisiones de diseño en `DECISIONES.md`, el uso de IA durante el desarrollo en `IA.md`, y despliegue/operación en `INFRA.md`.

## Qué problema resuelve

Las equipos de conciliación necesitan saber **con quién** integrarse, **por qué canal** y **cómo encajan los datos** en un modelo destino. Este sistema:

1. **Descubre** contrapartes en Uruguay y México a partir de registros oficiales, portales de desarrolladores y documentación pública (sin inventar: cada dato lleva fuente y fecha).
2. **Clasifica canales** y persiste guías, mapeos de campos y cambios entre relevamientos.
3. **Publica** todo vía MCP (`buscar_contrapartes`, `canales`, `integracion`, `cambios_recientes`) para que un LLM responda con citas, no con suposiciones.

Incluye un **mock de API destino** (`POST /api/transacciones`), conectores de ejemplo (p. ej. Fintoc) y mapeos declarativos YAML para correo/SFTP/ERP.

## Stack

| Capa | Tecnología |
| --- | --- |
| Lenguaje | Python 3.12 |
| API / servicios | FastAPI, Uvicorn |
| Datos | PostgreSQL 16, migraciones SQL propias |
| Contenedores | Docker Compose |
| Protocolo IA | MCP (stdio y HTTP con Bearer token) |
| Relevamiento opcional | LLM (Anthropic Haiku) con validación y caché |

## Levantar con Docker Compose

No necesitás claves de API para **explorar** el repo: los datos del último relevamiento vienen en `db/seed/seed.sql`.

1. Copiá `.env.example` a `.env` y completá `POSTGRES_PASSWORD`, `DATABASE_URL`, `TEST_DATABASE_URL` (host `127.0.0.1`), `MCP_DB_PASSWORD` y `MCP_TOKEN`. Para solo revisar, dejá `SCHEDULER_SKIP_SURVEY=true` y `ANTHROPIC_API_KEY` vacía.
2. Migraciones:
   ```bash
   docker compose run --rm --build migrate
   ```
3. Seed (una vez por base):
   ```bash
   docker compose cp db/seed/seed.sql db:/tmp/seed.sql
   docker compose exec db psql -U integration_mapper -d integration_mapper -v ON_ERROR_STOP=1 --single-transaction -f /tmp/seed.sql
   ```
   (ajustá usuario/base según tu `.env`.)
4. Servicios:
   ```bash
   docker compose up --build -d
   ```
5. Comprobaciones:
   - Mock destino: `http://localhost:8000/health`
   - MCP HTTP: `http://localhost:8001/health` (sin token); el resto de rutas exigen `Authorization: Bearer <MCP_TOKEN>`.

Con el seed cargado hay **157 contrapartes canónicas**, canales documentados y mapeos de ejemplo (parte rotulada como ilustrativa; ver `DECISIONES.md`).

## Ejemplo de consulta al MCP

Con el stack arriba y el MCP enlazado (Claude Desktop en stdio o cliente HTTP en `http://localhost:8001/mcp`):

**Herramienta:** `integracion`  
**Parámetros de ejemplo:** contraparte `itau-uruguay`, canal `sftp`

O en lenguaje natural en el chat:

> ¿Qué canales tiene Itaú Uruguay, con qué evidencia, y cómo se mapea el layout de pago de sueldos hacia el esquema destino?

El servidor devuelve mapeos, constantes, notas de transformación y advertencias cuando un ejemplo es ilustrativo.

### Claude Desktop (stdio)

```json
{
  "mcpServers": {
    "integration-mapper-integraciones": {
      "command": "python",
      "args": ["-m", "app.mcp", "--stdio"],
      "cwd": "<ruta al repo>",
      "env": {
        "DATABASE_URL": "postgresql://integration_mapper_ro:<MCP_DB_PASSWORD>@127.0.0.1:5432/integration_mapper"
      }
    }
  }
}
```

Requiere `pip install -e .` en el entorno del comando y Postgres accesible desde el host.

## Desarrollo y tests

```bash
pip install -e ".[dev]"
make test          # pytest; ver .env.example para TEST_DATABASE_URL
make check-secrets # sin patrones de claves en archivos versionados
```

Más comandos (`make survey`, `make probe-sources`, relevamiento con LLM): ver `Makefile`, `INFRA.md` y comentarios en `.env.example`.

## Estructura rápida

- `app/discovery/` — relevamiento, probe, consolidación de contrapartes
- `app/integration/` — mapeos, normalización, guías API
- `app/mcp/` — herramientas MCP y consultas a PostgreSQL
- `config/sources.yaml` — fuentes públicas configuradas
- `integrations/` — artefactos por canal (YAML, guías, testdata)
- `migrations/` — esquema append-only

## Licencia y contexto

Código publicado como **portfolio personal**. No está afiliado a ningún empleador ni producto comercial. El archivo `IA.md` describe de forma explícita cómo se usó IA en el desarrollo (herramienta, límites y verificación humana). Licencia: [MIT](LICENSE.md).