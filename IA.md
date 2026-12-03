# IA.md — Uso de la IA en el Mapa de integraciones

> El registro por tarea está en `docs/ia-log.md`. Este documento es el resumen y lo que sale de ese registro.

## 1. Herramientas usadas y qué hice con cada una

| Herramienta | Rol | Qué hice yo con ella | Costo |
|---|---|---|---|
| **Claude Pro (chat)** | Mi asistente y arquitecto | Armé con él el diseño, las prioridades y los prompts que le pasé a Cursor. Le pegué logs, salidas de comandos y diffs, y me ayudó a interpretarlos, a encontrar causas y a decidir qué verificar. No tiene acceso a mi máquina: todo lo que ejecuté lo corrí yo. No anoté qué modelo usé en cada conversación. | US$ 20 (suscripción mensual) |
| **Cursor (Composer)** | El que programó | Escribió el código, las migraciones y los tests a partir de los prompts. Un chat de Cursor por prompt, por el cupo limitado. Yo apliqué cada cambio, ejecuté todo y revisé los diffs. | US$ 19 (primer mes; el regular es US$ 37). Usé el 47 % de los créditos semanales |
| **Claude Haiku 5.5 (API de Anthropic)** | Parte del producto, no del desarrollo | El extractor del relevamiento lo usa para sacar afirmaciones con cita de las páginas. Lo elegí por barato, y funcionó muy bien para leer y extraer. | US$ 5 de crédito cargado; usé US$ 0,25 |
| **Claude Desktop** | Cliente real del MCP | Lo usé para probar el MCP y lo voy a usar en la demo. | Incluido en Claude Pro |

El MCP **no** lleva LLM ni clave: solo sirve datos con fuente y fecha. La consigna dice que IntegrationMapper lo conectará a su propio LLM.

## 2. Quién hizo qué

- **Cursor:** escribió el código y los tests.
- **Claude (chat):** escribió los prompts, interpretó logs, propuso causas y arreglos, revisó diffs.
- **Yo:** abrí cada chat de Cursor y apliqué cada prompt, ejecuté todos los comandos en mi terminal, pegué las salidas, revisé los diffs, hice los respaldos de la base y tomé las decisiones de diseño (ver `DECISIONES.md`).

No me atribuyo lo que analizó Claude ni le atribuyo a Claude lo que verifiqué yo.

## 3. Lo que corregí o detecté yo

El patrón más repetido: **los tests de Cursor pasaban y el comportamiento real estaba mal.** Verificaban inserciones o piezas aisladas, muchas veces sin base de datos. Los fallos reales aparecieron cuando ejecuté el sistema de punta a punta con la base real y con un cliente real (Claude Desktop), y comparé con la base y con el export.

| Qué pasó | Quién lo detectó | Cómo |
|---|---|---|
| Mock de IntegrationMapper que recibía un objeto en lugar de una lista | Yo | Probando |
| Prueba de robots.txt con TypeError, 429 contado como éxito y robots ilegible que permitía descargar | Yo ejecuté y pegué el log; Claude lo interpretó | Log |
| BCU y CNBV con `CERTIFICATE_VERIFY_FAILED`; PDF truncado en 2 MB; redirect de Fintoc a un login contado como encontrado | Yo | Corrida real |
| Precios de ejemplo de Haiku en `.env.example` que hacían el estimador diez veces mayor | Yo | Comparé con la Console (US$ 0,13 reales contra US$ 0,05–0,07 estimados) |
| Seguimiento de enlaces que gastó 144.000 tokens en páginas institucionales | Yo | Log de tokens |
| Contaminación entre países por slug sin país; nombre canónico que pasaba tests y no cambiaba | Yo miré la evidencia y consulté la base; Claude halló la causa | Consultas SQL |
| Migración 007 de Cursor chocaba con una tabla ya creada (`DuplicateTable`) | Yo | `docker compose run --rm --build migrate` |
| Cursor escribió una guía y una especificación falsas del fixture en el repo y en la base real | Yo | Revisión; borré las filas de prueba |
| El cliente de Fintoc usaba `link_id` y `/movements` contra la especificación real, y los tests fijaban el fixture falso | Claude lo halló en el zip del repo | Lectura del código; lo corrigió Cursor y yo regeneré la guía |
| Test de persistencia fallaba (`%` en un `LIKE`), que Cursor no corrió por no tener base | Yo | Suite con `TEST_DATABASE_URL` |
| Tests que solo fallaban contra PostgreSQL real (tipo `erp` inválido, pool dejado por el test anterior, 38 fuentes en lugar de 42) | Yo | Suite con la base real |
| Mapeo real de Itaú: el canal decía `sftp` con una cita que era solo el título del PDF | Yo | Leyendo la evidencia; corregí con una versión nueva |
| Aporte de Cursor al ancho fijo de Itaú rompió BBVA en dos campos | Yo ejecuté el test de regresión (idea de Claude) | Test de regresión |
| `--apply` dejó una canónica distinta de la que mostró el dry-run (#135 en lugar de #120) | Yo | Consulté la base |
| El MCP por stdio imprimía una línea de log por stdout y rompía el protocolo | Yo | Llamada real `tools/call` |
| `--http`: el chequeo de arranque leía solo `os.environ` y `run_http()` no aceptaba `log_level` | Yo | Arranqué el servidor real |
| `integracion` devolvía 1 campo y 0 constantes de 12 filas | Yo, preguntando en Claude Desktop | Llamada cruda por stdio contra la base |
| Citibank "sin canal" en Claude Desktop aunque la base tenía uno | Yo, con Claude Desktop contra el export | Llamé `canales()` directo: el resolver devolvía el id fusionado |
| `cambios_recientes` decía "50 cambios" sin avisar el tope | Yo | Claude Desktop |
| `buscar_contrapartes` devolvía contrapartes ya fusionadas (18 bancos de UY en lugar de 16) | Yo | Claude Desktop contra una consulta a la base |
| Los tests nuevos de canales escribían datos falsos en la base real (9 versiones de canal y 9 filas de `change_log`, una marcaba a Alegra como discontinuado) | Yo, al ver que Aspel y BCU perdían sus mapeos | Consultas y recuento de filas; limpié con respaldo previo y pedí una guarda de tests |
| Un relevamiento accidental (`--once` con la variable vacía, pero la clave salía del `.env`) pisó reclasificaciones manuales | Yo | Corrida 25; restauré con respaldo y agregué `SCHEDULER_SKIP_SURVEY` |
| Cambios no pedidos de Cursor (exit code de cobertura, líneas escritas en `DECISIONES.md` e `ia-log.md` a mi nombre) | Yo | Revisión de diffs antes de aceptar |
| El resolver de contrapartes de los mapeos devolvía un miembro fusionado, no el canónico, según el orden físico de las filas: en un clon limpio, 2 tests de mapeos (Aspel y BBVA) se saltaban | Yo, con la prueba del clon limpio; Claude halló la causa | Suite en el clon; lo corrigió Cursor y lo verifiqué en mi base y en el clon |
| `Logging error` al arrancar el MCP por HTTP (el handler de acceso de uvicorn quedaba enganchado a otros loggers) | Yo vi el traceback en `docker compose logs`; Claude identificó la causa | Log del MCP en el clon; lo corrigió Cursor y verifiqué que el arranque quedó limpio |
| Cargué el seed en mi base real en vez del clon: falló por claves duplicadas y dejó desactivados los disparadores de `survey_runs` | Yo; Claude explicó el efecto | Los reactivé y verifiqué: 0 desactivados y recuentos intactos (173 / 7 / 266). La carga ahora va en una sola transacción |

## 4. Errores de Claude (chat) que me costaron tiempo

Los dejo porque son parte del proceso real:

- Dio por no publicados los layouts de archivos sin buscar. Cuando lo cuestioné, buscó y apareció material parcial; el mapeo de Itaú sí era real.
- Propuso reclasificar de memoria (Oca Blue como billetera); lo corregí yo (es tarjeta).
- Afirmó que el mapeo de Itaú ya existía cuando no.
- Un `git stash` que indicó para comparar BBVA no comparaba nada.
- Un prompt mal especificado hizo que el orden de alias pisara la precedencia por registro (regresión que se detectó en el diff).
- Dos hipótesis erróneas sobre el bug de Citibank antes de la causa real.
- Contó 137 contrapartes de la tabla cruda en lugar de la vista; estimó mal el costo de un relevamiento accidental; esperó 4 filas de `field_mappings` cuando son una por campo.
- Armó un `git add` por carpetas que dejó fuera `app/integration/api_channel_from_spec.py`: un commit pusheado quedó con un test que fallaba hasta que lo agregué en otro commit.
- Indicó volcar el seed con `--disable-triggers` y cargarlo sin una sola transacción: al fallar, quedaron triggers desactivados.
- Me pasó un comando que leía `DATABASE_URL` del `.env` sin cambiar el host `db` por `127.0.0.1`, y la suite falló en mi máquina.
- Dijo en un borrador que las migraciones eran 001 a 007 cuando eran 001 a 008, y escribió Haiku 4.5 donde era Haiku 5.5.
- Me pidió verificar la contraseña nueva del administrador con `psql -h 127.0.0.1` dentro del contenedor. Esa conexión entra sin contraseña (`trust`), así que no probaba nada. Lo advirtió al revisar el comando y repetimos la prueba por la red de Docker (`-h db`), donde la contraseña incorrecta falla.

## 5. Verificaciones propias

- Ejecutar cada comando nuevo de punta a punta, no confiar en que los tests de Cursor pasaran.
- Respaldo de la base (`pg_dump`) y prueba en seco antes de consolidar, migrar, borrar, regenerar o rotar la contraseña. El último respaldo (`pre_rotacion.dump`) lo **restauré en una base aparte** y los recuentos coincidieron con la real (173 contrapartes crudas, 7 canales, 266 filas de `change_log`).
- Revisar `git diff`, `git status` y `git show --stat` antes de cada commit.
- Comparar el gasto con la Console (API real: US$ 0,25 en total, saldo US$ 4,75 de 5).
- Revisión de claves (21/11): `make check-secrets` sobre el árbol y búsqueda de `sk-ant-` y `password=` en el historial completo de Git. Solo aparecen valores falsos de tests, placeholders de `.env.example` y el código que enmascara claves. La búsqueda cubre esos patrones, no cualquier forma de secreto.
- Citas de los 7 canales: las auditó Claude (chat) abriendo cada fuente y comparando con la evidencia de la base; **yo solo abrí algunas URLs a mano, no todas**. Resultado: las 7 citas son textuales; en dos casos (Citibank e Itaú) la fuente no nombra el protocolo `sftp` y quedó anotado en el canal.
- Fuentes públicas: las propuso Claude (chat). Abrí algunas a mano, no todas. La verificación fue sobre todo indirecta: el comando `probe` descarga cada fuente y registra el resultado, y el validador exige que cada cita aparezca en la página descargada.
- Mapeo de Itaú: leí el PDF completo y lo comparé yo contra lo que Claude (chat) había extraído de él, campo por campo (posiciones 1–94). Los tres montos de ejemplo del PDF quedaron como tests.
- Pruebas en un clon limpio (clon del repositorio, volumen nuevo, `.env` nuevo, seed): migraciones 001 a 008, rol de solo lectura creado por el script de inicio, autenticación del MCP y los 4 tests de mapeos.
- Rol de solo lectura del MCP (`integration_mapper_ro`): comprobé que el servicio se conecta con ese rol (`pg_stat_activity`), que `DELETE` falla con `permission denied`, y que Claude Desktop también lo usa. La contraseña nueva del administrador la probé por la red de Docker, con una contraseña incorrecta como control.

## 6. Gasto aproximado

| Concepto | Gasto |
|---|---|
| Claude Pro (chat) | US$ 20 |
| Cursor | US$ 19 (primer mes; el regular es US$ 37). Consumí el 47 % de los créditos semanales al 21/11; se reinician el 24/11 |
| API de Anthropic (Haiku 5.5) | US$ 5 de crédito cargado; usé US$ 0,25 (saldo US$ 4,75, según la Console al 21/11) |
| **Total desembolsado** | **US$ 44** (20 + 19 + 5) |

Se me asignó un presupuesto para herramientas de IA; declaré US$ 44 aplicados a estas herramientas. La suscripción de Claude la uso también para otros trabajos, así que parte de ese gasto no corresponde solo a este proyecto.

## 7. Qué no confío en la IA y cómo lo cubrí

- **Citas:** el validador comprueba que la cita exista en la página, no que respalde toda la afirmación. Por eso audité las citas de los canales a mano.
- **Mapeos de formatos:** el relevamiento automático no extrae layouts de archivos. Los mapeos de Itaú, BBVA, BCU y Aspel están asistidos y verificados a mano; solo Itaú es real y el resto está rotulado como ilustrativo, y el MCP lo advierte.
- **Código generado:** probado contra un servidor simulado, no contra Fintoc real.
- **Tests de la IA:** los tests de Cursor no bastan. Varios pasaban con el comportamiento real roto (sección 3), así que cada pieza la ejecuté contra la base real y con un cliente real.