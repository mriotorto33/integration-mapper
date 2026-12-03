# Guía de integración API — `mx-fintoc-movements-v1`

Generado desde `integration_specs` (fuentes: mx-fintoc-movements-v1).

## Autenticación

### Credenciales

**Valor:** API key en el header Authorization (apiKey, in: header). Además, el parámetro de query obligatorio link_token identifica el link de la cuenta.

- **Cita:** `securitySchemes:
  api_key:
    type: apiKey
    name: Authorization
    in: header`
- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md

## Endpoints (orden de la especificación)

### 1. `GET /v1/accounts/{id}/movements`

- **Cita:** `GET /v1/accounts/{id}/movements`
- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md

**Parámetros:**

| nombre | ubicación | obligatorio | tipo | descripción | cita |
| --- | --- | --- | --- | --- | --- |
| id | path | True | string | El `id` de la cuenta que contiene los movimientos a listar. | The `id` of the account that holds the movements to list. |
| link_token | query | True | string | El `link_token` del link que contiene la cuenta, obtenido al intercambiar el link. | The `link_token` of the link that holds the account, obtained when |
| since | query | False | string (date, ISO 8601) | Devuelve solo movimientos con `post_date` en o después de `since`. | If present, Fintoc returns only movements with
            `post_date` on or after `since`. |
| until | query | False | string (date, ISO 8601) | Devuelve solo movimientos con `post_date` en o antes de `until`. | If present, Fintoc returns only movements with
            `post_date` on or before `until`. |
| updated_since | query | False | string (date, ISO 8601) | Devuelve solo movimientos creados o actualizados después de `updated_since`. | If present, Fintoc returns only movements created or
            updated after `updated_since`. |
| per_page | query | False | string | Cantidad de movimientos por página. Por defecto 30; máximo 300. | Number of movements per page. Defaults to `30`. The maximum is
            `300`. |
| page | query | False | integer (int32) | Número de página a recuperar. Comienza en 1. | Page number to retrieve. Starts at `1`. |
| confirmed_only | query | False | boolean | Si es true, devuelve solo movimientos confirmados. Por defecto true. Si es false, también incluye movimientos con status processing, reversed y manually_reversed. | Whether to return only confirmed movements. Defaults to `true`. When
            `false`, the endpoint also returns movements with status
            `processing`, `reversed`, and `manually_reversed`. |

**Campos del objeto movimiento:**

| nombre | tipo | descripción | cita |
| --- | --- | --- | --- |
| id | string | Identificador único del movimiento. | Unique identifier of the movement. |
| object | string (const: movement) | Tipo de objeto. Siempre `movement`. | Type of the object. Always `movement`. |
| amount | integer | Monto en la unidad más pequeña de la moneda; negativo para salidas. En CLP no tiene decimales. | Amount of the movement, in the smallest unit of the currency |
| comment | string | null | Comentario que el emisor adjuntó al movimiento, tal como figura en la institución. | Comment the sender attached to the movement, as registered at the |
| currency | string (patrón ^[A-Z]{3}$) | Código de moneda ISO 4217 de tres letras. | Three-letter ISO 4217 currency code of the movement. |
| description | string | Descripción del movimiento, tal como figura en la institución. | Description of the movement, as registered at the institution. |
| document_number | string | null | Número del documento asociado al movimiento (por ejemplo, número de cheque). null si no tiene documento. | Number of the document associated to the movement |
| pending | boolean | Indica si el movimiento está pendiente de consolidación por la institución. | Whether the movement is pending consolidation by the institution. |
| post_date | string (date-time) | Timestamp ISO 8601 de cuándo la institución consolidó el movimiento. | ISO 8601 timestamp of when the institution consolidated the |
| recipient_account | object (transfer_account) | null | Cuenta que recibió la transferencia. Solo presente en transferencias; null en otros tipos. | Account that received the transfer. Only present for transfers; |
| reference_id | string | null | Identificador del movimiento en la institución: el transfer_id si existe, si no el document_number. | Identifier of the movement at the institution: the `transfer_id` if |
| sender_account | object (transfer_account) | null | Cuenta que envió la transferencia. Solo presente en transferencias; null en otros tipos. | Account that sent the transfer. Only present for transfers; `null` |
| status | string (enum: confirmed, reversed, processing, manually_reversed) | Estado del movimiento. processing indica que Fintoc está verificando si la institución duplicó o revirtió el movimiento. | Status of the movement. `processing` means Fintoc is verifying |
| transaction_date | string (date-time) | null | Timestamp ISO 8601 de cuándo ocurrió el movimiento, con precisión de hora. null si la institución solo informa post_date. | ISO 8601 timestamp of when the movement happened, with time |
| transfer_id | string | null | Identificador de la transferencia en la institución. null si el movimiento no es una transferencia. | Identifier of the transfer at the institution. `null` if the |
| type | string (enum: check, transfer, other) | Tipo de movimiento. | Type of the movement. |

## Base URL

### URL base

**Valor:** https://api.fintoc.com

- **Cita:** `servers:
  - url: https://api.fintoc.com`
- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md

## Paginación

- **El tamaño de página por defecto de per_page es 30.**
- **Cita:** `The default is `30`, and the maximum is `300`.`
- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md

- **El máximo de per_page es 300.**
- **Cita:** `Number of movements per page. Defaults to `30`. The maximum is
            `300`.`
- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md

- **Para obtener los movimientos restantes se usa el parámetro page cuando la cuenta tiene más movimientos que los que devuelve per_page.**
- **Cita:** `If the account has more movements than `per_page` returns, use `page` to request the remaining pages.`
- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md

- **La numeración de page comienza en 1.**
- **Cita:** `Page number to retrieve. Starts at `1`.`
- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md

- **La información de paginación viaja en los headers Link y X-Total-Count de la respuesta.**
- **Cita:** `The `Link` and `X-Total-Count` headers carry the pagination information.`
- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md

## Límites de uso

### Rate limits

**Valor:** desconocido

*(Sin evidencia en la especificación — ver supuestos del cliente.)*

## Manejo de errores (por código)

- **400: solicitud inválida; el link_token falta o está vacío, o un filtro de fecha no es una fecha ISO 8601 válida.**
- **Cita:** `Invalid request: the `link_token` is missing or empty, or a date
            filter is not a valid ISO 8601 date.`
- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md

- **401: API key inválida o ausente.**
- **Cita:** `Invalid or missing API key.`
- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md

- **402: la organización no puede acceder al producto de movimientos; venció la ventana de prueba o hay un pago pendiente.**
- **Cita:** `The organization cannot access the movements product: the trial
            window expired or a payment is pending.`
- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md

- **403: el link_token es inválido o pertenece a un modo distinto al de la API key.**
- **Cita:** `The `link_token` is invalid or belongs to a different mode than the
            API key.`
- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md

- **404: la cuenta no existe o no pertenece al link.**
- **Cita:** `The account does not exist or does not belong to the link.`
- **Fuente:** https://docs.fintoc.com/api/movements-api/movements/movements-list.md

El cliente lanza excepciones tipadas para los códigos documentados (incluido **400** cuando aplica).

## Idempotencia

### Idempotencia

**Valor:** desconocido

*(Sin evidencia en la especificación — ver supuestos del cliente.)*

## Mapeo a las 16 columnas IntegrationMapper

| Columna IntegrationMapper | Campo fuente |
| --- | --- |
| fecha | `transaction_date` o `post_date` |
| concepto | `description` |
| referencia | `reference_id` |
| cuenta | configuración local / env |
| tipo_transaccion | `type` |
| debe / haber | signo de `amount` (unidad mínima → decimal) |
| moneda | `currency` |
| fecha_valor | `post_date` |
| contraparte | vacío (no en fuente) |
| numero_documento | `document_number` |
| saldo | vacío (no en fuente) |
| id_externo | `id` |
| descripcion_original | `description` |
| origen | `fintoc|api` |
| metadata | `status`, `pending`, `transfer_id`, `comment` |

## Supuestos del cliente (comportamiento implementado)

1. **Autenticación:** envía la API key desde `FINTOC_SECRET_KEY` en el header `Authorization` tal cual indica la especificación (sin prefijo adicional si la fuente no lo exige).
2. **Path:** sustituye `{id}` en el path por `FINTOC_ACCOUNT_ID`; `link_token` sale de `FINTOC_LINK_TOKEN`.
3. **Paginación:** sigue `Link` con `rel="next"` cuando está presente; si no, incrementa `page` hasta una página vacía o con menos de `per_page` ítems. `X-Total-Count` se usa solo para verificar el total recibido.
4. **429:** reintentos con `Retry-After` son defensivos ante rate limiting no detallado en la spec.
5. **Montos:** MXN, USD y UYU con 2 decimales; CLP sin decimales (la fuente puede no listar todas las monedas).
