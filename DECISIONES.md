# DECISIONES.md

## 1. Resumen

El sistema descubre contrapartes de Uruguay y México desde fuentes públicas, con evidencia (URL, cita textual, fecha), detecta sus canales de integración y guarda todo en PostgreSQL con historial que solo se agrega. Un MCP de solo lectura sirve esos datos a un LLM.

Estado: **157 contrapartes canónicas** (24 UY, 133 MX; 173 filas en la tabla cruda, la diferencia son fusiones por alias), **7 canales** con evidencia, 4 mapeos a las 16 columnas, 1 API con guía y cliente generados (Fintoc), `change_log` con 266 filas y 287 tests.

## 2. Fuentes elegidas

El descubrimiento va en dos etapas: registros oficiales (BCU, CNBV, Banxico SPEI y CoDi) y fuentes de evidencia curadas a mano (documentación de proveedores, manuales de formato). Son 42 fuentes en `config/sources.yaml`.

- Cada fuente nueva pasa primero por `config/sources.yaml`, un fetch y un relevamiento, porque tengo que poder decir de dónde la descubrí. Los mapeos citan su `fuente_id`, URL, cita literal y fecha de consulta.
- Respeto `robots.txt` (RFC 9309: 4xx salvo 429 = sin reglas; 429, 5xx, timeout o red = host bloqueado) y verifico TLS siempre. Bloqueo LinkedIn antes de cualquier pedido. Odoo quedó descartado porque su `robots.txt` expiró dos veces. Una página del BCU bloqueada por `robots.txt` queda como límite: no se esquiva.
- Caso API: Fintoc v1 en lugar de Prometeo (la página de PyPI tenía poco texto útil y la URL de las convenciones devuelve 404).
- Las fuentes las propuso Claude (chat). Abrí algunas a mano, no todas: el comando `probe` descarga cada fuente y registra el resultado, y el validador exige que cada cita aparezca en la página descargada. Las citas de los 7 canales las auditó Claude contra las páginas.

## 3. Cómo se detectó cada canal

| Canal | Tipo | Cómo apareció | Respaldo |
|---|---|---|---|
| BBVA México | sftp | Página de Host-to-Host | La página lista SFTP, WWSS, HTTPS y FTPS; registré un canal de archivos y **no** registré uno de API por falta de detalle técnico |
| Citibank Uruguay | sftp | PDF de cash management (AFRD) | **Aproximación:** el documento nombra «host to host» sin protocolo; está anotado en el canal |
| Aspel SAE | db | Ficha técnica | Firebird y SQL Server; la cita habla de la integración entre módulos, no de un acceso externo |
| Alegra | api | Documentación para desarrolladores | Autenticación Basic; sin guía por falta de tiempo |
| BCU | email | Trámite en gub.uy | Es el BCU el que **envía** saldos y movimientos por correo; no es un extracto |
| Fintoc | api | Especificación OpenAPI | Guía, cliente y tests |
| Itaú Uruguay | sftp | Manual de formato de carga | **Aproximación:** describe un formato de archivo para el portal Itaú Link, sin nombrar protocolo |

El tipo `sftp` significa "transferencia automática de archivos" dentro de la taxonomía de la consigna (API, email, SFTP, DB), que no tiene otro tipo más cercano.

Cada afirmación del modelo debe traer una cita literal que aparezca en la página descargada; si no aparece, se descarta. Un canal con un valor inválido se descarta solo, sin perder a la contraparte.

## 4. Modelo de datos

- **PostgreSQL 16**, no MySQL: vistas de "última versión" con `DISTINCT ON`, `JSONB` para detalles y configuración, migraciones transaccionales. Lo que habría que cambiar para MySQL está en `INFRA.md` (anexo).
- Registros que solo se agregan: una versión nueva solo si cambia el contenido (huella del dato o del canal); `change_log` registra altas y modificaciones. Vistas `latest_counterparty_versions` y `latest_channel_versions`.
- La versión vigente se elige por prioridad de fuente (registro 3 > evidencia 2 > otro 1), luego `valid_at`, luego id.
- Identidad de una contraparte: país + slug (el slug solo mezclaba países y contaminó una versión de Uruguay con una de México). Un canal se identifica por contraparte y tipo.
- Fusiones de duplicados por alias (`config/aliases.yaml`) y tabla `counterparty_merges`. El nombre y el id que se muestran son los canónicos. Monex banco y casa de bolsa no se unen; el nombre corto y la razón social son alias de la misma entidad.
- **debe/haber:** cargo = debe, abono = haber; las palabras de la fuente se mapean literalmente y `convencion_signo` solo invierte el signo. Los importes son siempre `Decimal`, y debe y haber son excluyentes.
- **Supuesto:** el enunciado habla de importes con signo en lugar de debe y haber pero no define el criterio; tomé cargo = debe, abono = haber.
- `id_externo` estable por hash; entre cargas se deduplica por `id_externo`.
- No reescribí el historial de Git.

## 5. MCP

- Solo lectura **por diseño y por la base**: no tiene herramientas que escriban, no lleva LLM ni clave y no sale a internet. Además se conecta con un rol `integration_mapper_ro` que solo tiene `SELECT`, y comprobé que `DELETE` falla con `permission denied`.
- Dos transportes: stdio (Claude Desktop, en local) y HTTP con token Bearer (`hmac.compare_digest`); el servidor HTTP no arranca sin `MCP_TOKEN`.
- `buscar_contrapartes` devuelve una fila por contraparte **canónica**; `canales`, `integracion` y `cambios_recientes` resuelven el grupo de fusión (un nombre fusionado llega al mismo canal).
- `cambios_recientes` avisa cuando trunca (total, tope de 50, sugerencia) y pone primero los cambios de canal.
- Guía y código de las APIs: se generan en el relevamiento y se guardan en la base (con versión). El MCP solo las lee. Costo: la frescura llega hasta la siguiente corrida.
- Los mapeos de BBVA, BCU y Aspel están rotulados `ilustrativo` y el MCP lo advierte en la respuesta.

## 6. Decisiones de operación

- **Seed versionado:** `db/seed/seed.sql` (volcado de solo datos, sin secretos) para que un clon nuevo arranque con los datos y no con la base vacía. Se carga en una sola transacción.
- **Rol de solo lectura:** el script `db/init/01_readonly_role.sh` lo crea en el primer arranque del volumen, con `SELECT` sobre las tablas actuales y futuras.
- **Guarda en los tests:** los tests que escriben exigen `TEST_DATABASE_URL` distinta de la base real y con nombre `*_test`. Antes, unos tests escribieron datos falsos en la base real.
- **Relevamiento controlado:** el scheduler no corre un relevamiento si falta la clave o con `SCHEDULER_SKIP_SURVEY=true`; hay topes de páginas y de tokens por corrida, y un `--dry-run` con estimación de costo.
- **Respaldo antes de operar:** `pg_dump` antes de migrar, consolidar, regenerar, limpiar o rotar contraseñas. Nunca "reset de fábrica" ni purga de volúmenes.

## 7. Supuestos declarados

- Fintoc: la clave va en `Authorization` sin prefijo `Bearer`; reintentos ante 429 como supuesto defensivo; montos con 2 decimales para MXN, USD y UYU (la fuente solo ejemplifica CLP). Límites de uso e idempotencia: **desconocidos**.
- Itaú: el año de dos dígitos se asume 20AA; el monto va al debe; el concepto "Pago de sueldos" es un supuesto. La regla general del normalizador es distinta: año de dos dígitos < 70 → 20AA, si no 19AA. Es un supuesto mío.
- Aspel: con convención normal, el importe positivo de una factura va a haber, aunque en cuentas por cobrar iría al debe.
- Los mapeos de BBVA, BCU y Aspel son **ilustrativos** (`ilustrativo: true`). Lo que publican los bancos no trae posiciones ni campos; solo Itaú tiene un layout real verificado contra el PDF.
- La guía de un canal API solo se guarda si el canal `api` de esa contraparte ya está registrado por el descubrimiento.
- El destino de la carga es `POST /api/transacciones` del mock de IntegrationMapper, como pide el enunciado.

## 8. Qué quedó afuera y límites conocidos

**Cobertura**
- Solo 7 canales y 2 documentados a fondo (Fintoc e Itaú). Las fuentes que elegí identifican entidades más que documentación técnica y el extractor busca afirmaciones sobre contrapartes, no tablas de formato: las dos cosas pesan. Donde la fuente era técnica, el sistema sí encontró canales.
- Tope de 20 páginas por corrida (`completed_partial`).
- De las 42 fuentes configuradas, 24 dejaron filas en la base; las otras no dejaron fila. Una URL del BROU está duplicada en el YAML.
- Cruce con el marketplace de IntegrationMapper: 4 de 22 (MercadoLibre, Oca Blue parcial, PayPal Payments México, SAP).
- UY no tiene fintechs ni billeteras; no hay procesadores de tarjeta en MX; casas de bolsa, Indeval, Afore, Redpagos, CobrosWAP y Créditos Directos quedan en "other" a propósito.
- Alegra sin guía ni código. Contactos clave fuera. Vista web fuera.
- Redacto "no encontré documentación pública", no "no se publica".

**Calidad de datos**
- El validador comprueba que la cita exista en la página, **no que respalde la afirmación** (Alegra con la cita "Ingresar a aplicación Alegra", citas genéricas de errores).
- Los nombres cortos del SPEI vienen truncados y en mayúsculas.
- Duplicados sin resolver: HSBC / HSBC Bank, Bapro / Provincia CF BAPRO, TRANSFER y MERCADO PAGO W.
- El país de una contraparte puede inferirse del contexto.

**Historial**
- Un relevamiento posterior puede **pisar la curación manual**, porque la vista prioriza evidencia y `valid_at` recientes (ocurrió con el relevamiento accidental de la corrida 25). Mejora: prioridad más alta para versiones manuales.
- Una repetición idéntica de un canal no agrega versión ni actualiza la fecha de verificación.
- Faltan filas retroactivas de `change_log` para el alta de Fintoc y la versión 8 de Itaú. Regenerar una guía agrega una versión de guía pero no deja fila en `change_log`.
- El estado `completed_partial` del relevamiento se guarda como nota en la columna `error`; debería tener una columna propia.

**Código**
- El cliente de Fintoc se probó contra un servidor simulado, no contra la API real.
- La plantilla de la guía dice que los códigos 402, 403 y 404 son un supuesto defensivo cuando la especificación sí los documenta; la tabla de errores cita una frase genérica.
- La guía deja `contraparte` vacía aunque la fuente trae `sender_account` y `recipient_account`.
- Un script manual que inserte en `channel_versions` no deja `change_log` (solo lo hace `persist_channel_version_change`).

## 9. Qué haría con más tiempo

1. Un segundo extractor para **tablas de formato** (PDF técnico a `mapping.yaml`, con cita por campo y revisión humana antes de cargar), más fuentes técnicas por contraparte.
2. Un extractor de especificaciones para más APIs (Alegra primero).
3. Prioridad más alta para versiones manuales; columna propia para notas del ciclo.
4. Filas retroactivas de `change_log` rotuladas como tales.
5. Validar que la cita respalde la afirmación, no solo que exista.
6. Probar el cliente contra Fintoc real con una cuenta de prueba.

## 10. Cómo defiendo la amplitud

"El sistema descubre contrapartes y canales con fuente, cita y fecha. Un humano elige la fuente técnica y el mapeo cita esa fuente. El fetch y la verificación de citas funcionan; la limitación está en inferir el tipo de canal cuando la fuente no nombra el protocolo, y en que el extractor no lee tablas de formato. Prioricé que cada dato se pueda comprobar antes que sumar filas."