"""Mapeo declarativo de archivos (correo, SFTP…) hacia normalize."""

from __future__ import annotations

import csv
import json
import re
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Callable, Literal

import yaml
from pydantic import BaseModel, Field, field_validator, model_validator

from app.integration.target_schema import TransactionIn
from app.integration.normalize import (
    TARGET_FW_SIN_DISCRIMINADOR_KEY,
    SignConvention,
    normalize_lote,
    normalize_movimiento,
)

TARGET_FIELDS = frozenset(
    {
        "fecha",
        "concepto",
        "referencia",
        "cuenta",
        "tipo_transaccion",
        "debe",
        "haber",
        "moneda",
        "fecha_valor",
        "contraparte",
        "numero_documento",
        "saldo",
        "id_externo",
        "descripcion_original",
        "origen",
        "metadata",
        "importe",
        "monto",
        "descripcion",
        "tipo",
        "signo",
    }
)

RecordRole = Literal["header", "movement", "continuation", "trailer"]
FieldKind = Literal["text", "date", "amount", "sign", "date_ddmmmaa_en", "currency"]

_DDMMMAA_EN_MONTHS: dict[str, int] = {
    "JAN": 1,
    "FEB": 2,
    "MAR": 3,
    "APR": 4,
    "MAY": 5,
    "JUN": 6,
    "JUL": 7,
    "AUG": 8,
    "SEP": 9,
    "OCT": 10,
    "NOV": 11,
    "DEC": 12,
}
DbDialect = Literal["firebird", "sqlserver"]


class MappingFuente(BaseModel):
    """Evidencia bibliográfica del layout (opcional)."""

    fuente_id: str = Field(min_length=1)
    url: str = Field(min_length=1)
    fecha_consulta: str = Field(min_length=1)
    citas: list[str] = Field(default_factory=list)
    nota: str | None = None


class ConstantFieldMapping(BaseModel):
    """Valor fijo destino no presente en el resultado SQL (documentar supuestos en nota)."""

    target: str = Field(min_length=1)
    valor: str = Field(min_length=1)
    nota: str | None = None

    @field_validator("target")
    @classmethod
    def _target_conocido(cls, value: str) -> str:
        if value not in TARGET_FIELDS and not value.startswith("metadata."):
            msg = f"campo target no soportado: {value}"
            raise ValueError(msg)
        return value


FIELD_MAPPING_PERSIST_SCHEMA = "field_mapping_v2"


def serialize_constant_transform(const: ConstantFieldMapping) -> str:
    """JSON en field_mappings.transform para preservar valor y nota."""
    payload: dict[str, str] = {"valor": const.valor}
    if const.nota is not None:
        payload["nota"] = const.nota
    return json.dumps(payload, sort_keys=True, ensure_ascii=False)


def serialize_ilustrativo_meta(ilustrativo: bool) -> str:
    return json.dumps({"ilustrativo": ilustrativo}, sort_keys=True, ensure_ascii=False)


def parse_ilustrativo_meta(transform: str | None) -> bool | None:
    if transform is None or not str(transform).strip():
        return None
    try:
        data = json.loads(str(transform).strip())
    except json.JSONDecodeError:
        return None
    if isinstance(data, dict) and "ilustrativo" in data:
        return bool(data["ilustrativo"])
    return None


def parse_constant_transform(transform: str | None) -> tuple[str | None, str | None]:
    """
    Interpreta transform de una fila constante:*.
    Formato nuevo: JSON con valor (y nota opcional).
    Formato viejo: etiqueta libre → valor None, nota = texto.
    """
    if transform is None or not str(transform).strip():
        return None, None
    text = str(transform).strip()
    if text.startswith("{"):
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            return None, text
        if isinstance(data, dict) and "valor" in data:
            valor = str(data["valor"])
            nota_raw = data.get("nota")
            nota = str(nota_raw) if nota_raw is not None else None
            return valor, nota
    return None, text


class ColumnMapping(BaseModel):
    fuente: str = Field(min_length=1)
    target: str = Field(min_length=1)
    transform: list[str] = Field(default_factory=list)

    @field_validator("target")
    @classmethod
    def _target_conocido(cls, value: str) -> str:
        if value not in TARGET_FIELDS and not value.startswith("metadata."):
            msg = f"campo target no soportado: {value}"
            raise ValueError(msg)
        return value


class RecordTypePosition(BaseModel):
    start: int = Field(default=0, ge=0)
    length: int = Field(default=2, ge=0)


class FixedWidthField(BaseModel):
    name: str = Field(min_length=1)
    start: int = Field(ge=0)
    length: int = Field(gt=0)
    type: FieldKind = "text"
    date_format: str | None = None
    decimals: int = Field(default=0, ge=0)
    target: str | None = None
    sign_debe: str = "D"
    sign_haber: str = "H"
    currency_map: dict[str, str] = Field(default_factory=dict)

    @field_validator("target")
    @classmethod
    def _target_ok(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if value not in TARGET_FIELDS and not value.startswith("metadata."):
            msg = f"campo target no soportado: {value}"
            raise ValueError(msg)
        return value


class RecordTypeSpec(BaseModel):
    code: str = Field(min_length=1)
    role: RecordRole
    fields: list[FixedWidthField] = Field(min_length=1)


class FileMappingSpec(BaseModel):
    channel: str = Field(min_length=1)
    counterparty: str = Field(min_length=1)
    country: str = Field(min_length=2, max_length=2)
    cuenta: str = Field(min_length=1)
    origen: str = Field(min_length=1)
    format: Literal["delimited", "fixed_width", "database"] = "delimited"
    dialect: DbDialect | None = None
    query: str | None = None
    query_params: list[str] = Field(default_factory=list)
    constantes: list[ConstantFieldMapping] = Field(default_factory=list)
    delimiter: str = ";"
    encoding: str = "utf-8"
    header: bool = True
    decimal_separator: str = ","
    date_format: str | None = None
    convencion_signo: SignConvention = "normal"
    ejemplo_ilustrativo: bool = False
    fuente: MappingFuente | None = None
    columnas: list[ColumnMapping] = Field(default_factory=list)
    line_length: int | None = None
    record_type: RecordTypePosition = Field(default_factory=RecordTypePosition)
    record_types: list[RecordTypeSpec] = Field(default_factory=list)

    @field_validator("country")
    @classmethod
    def _country_upper(cls, value: str) -> str:
        return value.upper()

    @field_validator("channel")
    @classmethod
    def _channel_known(cls, value: str) -> str:
        if value not in ("email", "sftp", "db"):
            msg = f"canal no soportado para mapeo declarativo: {value}"
            raise ValueError(msg)
        return value

    @model_validator(mode="after")
    def _format_fields(self) -> FileMappingSpec:
        if self.format == "delimited" and not self.columnas:
            msg = "format delimited requiere columnas"
            raise ValueError(msg)
        if self.format == "fixed_width":
            if not self.record_types:
                msg = "format fixed_width requiere record_types"
                raise ValueError(msg)
            if self.line_length is None or self.line_length < 1:
                msg = "format fixed_width requiere line_length"
                raise ValueError(msg)
            if self.record_type.length == 0 and len(self.record_types) != 1:
                msg = "sin discriminador de registro requiere un solo record_types"
                raise ValueError(msg)
        if self.format == "database":
            if not self.columnas:
                msg = "format database requiere columnas"
                raise ValueError(msg)
            if not self.query or not self.query.strip():
                msg = "format database requiere query SELECT"
                raise ValueError(msg)
            if self.dialect is None:
                msg = "format database requiere dialect (firebird|sqlserver)"
                raise ValueError(msg)
        return self

    def record_types_by_code(self) -> dict[str, RecordTypeSpec]:
        return {rt.code: rt for rt in self.record_types}


def load_mapping_yaml(path: Path | str) -> FileMappingSpec:
    text = Path(path).read_text(encoding="utf-8")
    data = yaml.safe_load(text)
    if not isinstance(data, dict):
        msg = "mapping.yaml debe ser un objeto"
        raise ValueError(msg)
    return FileMappingSpec.model_validate(data)


def _apply_transforms(value: Any, transforms: list[str], *, decimal_separator: str) -> Any:
    if value is None:
        return None
    result: Any = value
    for name in transforms:
        fn = _TRANSFORMS.get(name)
        if fn is None:
            msg = f"transform desconocido: {name}"
            raise ValueError(msg)
        result = fn(result, decimal_separator=decimal_separator)
    return result


def _strip_val(value: Any, **_kwargs: object) -> Any:
    return str(value).strip()


def _upper_val(value: Any, **_kwargs: object) -> Any:
    return str(value).strip().upper()


def _lower_val(value: Any, **_kwargs: object) -> Any:
    return str(value).strip().lower()


def _decimal_coma(value: Any, *, decimal_separator: str, **_kwargs: object) -> str:
    text = str(value).strip()
    if decimal_separator == ",":
        if "," in text and "." in text:
            text = text.replace(".", "").replace(",", ".")
        elif "," in text:
            text = text.replace(",", ".")
    return text


def _empty_to_none(value: Any, **_kwargs: object) -> Any:
    text = str(value).strip()
    return None if text == "" else text


_TRANSFORMS: dict[str, Callable[..., Any]] = {
    "strip": _strip_val,
    "upper": _upper_val,
    "lower": _lower_val,
    "decimal_coma": _decimal_coma,
    "empty_to_none": _empty_to_none,
}

_FORBIDDEN_SQL = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|TRUNCATE|MERGE|EXEC|EXECUTE)\b",
    re.IGNORECASE,
)
_BLOCK_COMMENT = re.compile(r"/\*.*?\*/", re.DOTALL)
_LINE_COMMENT = re.compile(r"--[^\n]*")
_HIDDEN_IN_COMMENT = re.compile(
    r"(/\*.*?\*/|--[^\n]*)",
    re.IGNORECASE | re.DOTALL,
)


def _strip_sql_comments(sql: str) -> str:
    text = _BLOCK_COMMENT.sub(" ", sql)
    return _LINE_COMMENT.sub(" ", text)


def _reject_hidden_sql_in_comments(sql: str) -> None:
    for match in _HIDDEN_IN_COMMENT.finditer(sql):
        fragment = match.group(0)
        inner = fragment
        if fragment.startswith("/*"):
            inner = fragment[2:-2] if fragment.endswith("*/") else fragment[2:]
        elif fragment.startswith("--"):
            inner = fragment[2:]
        if ";" in inner:
            msg = "comentario SQL con punto y coma no permitido"
            raise ValueError(msg)
        if _FORBIDDEN_SQL.search(inner):
            msg = "comentario SQL oculta operaciones no permitidas"
            raise ValueError(msg)


def validate_readonly_select(sql: str) -> str:
    """Valida que la consulta sea un único SELECT de solo lectura."""
    _reject_hidden_sql_in_comments(sql)
    cleaned = _strip_sql_comments(sql).strip().rstrip(";").strip()
    if ";" in cleaned:
        msg = "solo se permite una sentencia SQL (sin ; adicionales)"
        raise ValueError(msg)
    if not re.match(r"^\s*SELECT\b", cleaned, re.IGNORECASE):
        msg = "solo se permiten consultas SELECT"
        raise ValueError(msg)
    if _FORBIDDEN_SQL.search(cleaned):
        msg = "la consulta contiene operaciones no permitidas"
        raise ValueError(msg)
    return cleaned


def fetch_database_rows(
    connection: Any,
    spec: FileMappingSpec,
    params: dict[str, Any],
) -> list[dict[str, Any]]:
    """Ejecuta el SELECT declarado y devuelve filas como dict (nombres de columna)."""
    if spec.format != "database" or not spec.query:
        msg = "spec no es format database"
        raise ValueError(msg)
    query = validate_readonly_select(spec.query)
    bind: dict[str, Any] = {}
    for name in spec.query_params:
        if name not in params:
            msg = f"falta parámetro de consulta: {name}"
            raise ValueError(msg)
        bind[name] = params[name]
    execute_params: Any = bind if spec.query_params else params
    cur = connection.cursor()
    try:
        cur.execute(query, execute_params)
        if cur.description is None:
            return []
        columns = [str(col[0]) for col in cur.description]
        return [dict(zip(columns, row, strict=True)) for row in cur.fetchall()]
    finally:
        cur.close()


def _apply_constantes(raw: dict[str, Any], spec: FileMappingSpec) -> None:
    for const in spec.constantes:
        raw[const.target] = const.valor
        if const.nota:
            meta = raw.setdefault("metadata", {})
            if isinstance(meta, dict):
                notes = meta.setdefault("mapeo_notas", {})
                if isinstance(notes, dict):
                    notes[const.target] = const.nota


def _source_row_to_raw(
    source_row: dict[str, Any],
    spec: FileMappingSpec,
) -> dict[str, Any]:
    raw: dict[str, Any] = {}
    metadata: dict[str, Any] = {}
    for col in spec.columnas:
        src_val = source_row.get(col.fuente)
        if src_val is None:
            continue
        transformed = _apply_transforms(
            src_val,
            col.transform,
            decimal_separator=spec.decimal_separator,
        )
        if col.target.startswith("metadata."):
            meta_key = col.target.split(".", 1)[1]
            metadata[meta_key] = transformed
        else:
            raw[col.target] = transformed
    if metadata:
        raw["metadata"] = metadata
    _apply_constantes(raw, spec)
    return raw


def parse_delimited_file(path: Path | str, spec: FileMappingSpec) -> list[dict[str, str]]:
    file_path = Path(path)
    text = file_path.read_text(encoding=spec.encoding)
    lines = text.splitlines()
    reader = csv.reader(lines, delimiter=spec.delimiter)
    rows_iter = iter(reader)
    if spec.header:
        header = next(rows_iter, None)
        if not header:
            return []
        keys = [h.strip() for h in header]
    else:
        keys = [col.fuente for col in spec.columnas]

    parsed: list[dict[str, str]] = []
    for line in rows_iter:
        if not line or all(not cell.strip() for cell in line):
            continue
        row = {keys[i]: line[i].strip() if i < len(line) else "" for i in range(len(keys))}
        parsed.append(row)
    return parsed


def _slice_field(line: str, fw: FixedWidthField) -> str:
    end = fw.start + fw.length
    if end > len(line):
        return line[fw.start :].ljust(fw.length)
    return line[fw.start :end]


def _parse_ddmmmaa_en(text: str) -> str:
    raw = text.strip().upper()
    if len(raw) != 7:
        msg = f"fecha DDMMMAA inválida: {text!r}"
        raise ValueError(msg)
    day = int(raw[0:2])
    month = _DDMMMAA_EN_MONTHS.get(raw[2:5])
    if month is None:
        msg = f"mes DDMMMAA desconocido: {raw[2:5]!r}"
        raise ValueError(msg)
    yy = int(raw[5:7])
    year = 2000 + yy
    return date(year, month, day).isoformat()


def _parse_fw_value(text: str, fw: FixedWidthField) -> Any:
    raw = text.strip()
    if not raw and fw.type != "text":
        return None
    if fw.type == "text":
        return raw
    if fw.type == "date_ddmmmaa_en":
        return _parse_ddmmmaa_en(text)
    if fw.type == "currency":
        key = text.strip()
        if not key:
            msg = "moneda vacía"
            raise ValueError(msg)
        mapped = fw.currency_map.get(key)
        if mapped is None:
            msg = f"moneda no reconocida: {key!r}"
            raise ValueError(msg)
        return mapped
    if fw.type == "date":
        if not fw.date_format:
            msg = f"campo {fw.name} tipo date sin date_format"
            raise ValueError(msg)
        return datetime.strptime(raw, fw.date_format).date().isoformat()
    if fw.type == "amount":
        try:
            minor = int(raw)
        except ValueError as exc:
            msg = f"importe inválido en {fw.name}: {raw!r}"
            raise ValueError(msg) from exc
        scale = Decimal(10) ** fw.decimals
        return Decimal(minor) / scale
    if fw.type == "sign":
        upper = raw.upper()
        if upper == fw.sign_debe.upper():
            return "cargo"
        if upper == fw.sign_haber.upper():
            return "abono"
        msg = f"signo no reconocido en {fw.name}: {raw!r}"
        raise ValueError(msg)
    return raw


def _extract_record_fields(line: str, record: RecordTypeSpec) -> dict[str, Any]:
    raw: dict[str, Any] = {}
    metadata: dict[str, Any] = {}
    for fw in record.fields:
        text = _slice_field(line, fw)
        value = _parse_fw_value(text, fw)
        if value is None and fw.type == "text":
            value = ""
        target = fw.target
        if record.role == "continuation" and not target:
            target = "concepto"
        if not target:
            continue
        if target.startswith("metadata."):
            metadata[target.split(".", 1)[1]] = value
        elif target in ("importe", "monto", "debe", "haber") and isinstance(value, Decimal):
            raw[target] = value
        else:
            raw[target] = value
    if metadata:
        raw["metadata"] = metadata
    return raw


@dataclass
class InvalidRow:
    line_number: int
    reason: str
    source: dict[str, str] | str


@dataclass
class FileNormalizeResult:
    transactions: list[TransactionIn] = field(default_factory=list)
    invalid: list[InvalidRow] = field(default_factory=list)
    duplicates_ignored: int = 0
    trailer_report: list[str] = field(default_factory=list)


def _merge_header_context(raw: dict[str, Any], header_ctx: dict[str, Any]) -> dict[str, Any]:
    merged = dict(raw)
    if "cuenta" not in merged and "cuenta" in header_ctx:
        merged["cuenta"] = header_ctx["cuenta"]
    if "moneda" not in merged and "moneda" in header_ctx:
        merged["moneda"] = header_ctx["moneda"]
    return merged


def _normalize_raw_rows(
    raw_rows: list[dict[str, Any]],
    *,
    spec: FileMappingSpec,
    invalid: list[InvalidRow],
    line_refs: list[int],
) -> FileNormalizeResult:
    valid_raw: list[dict[str, Any]] = []
    for line_no, raw in zip(line_refs, raw_rows, strict=True):
        if raw.get(TARGET_FW_SIN_DISCRIMINADOR_KEY):
            cuenta = str(raw.get("cuenta") or spec.cuenta)
        else:
            cuenta = spec.cuenta
        try:
            trial = dict(raw)
            if "cuenta" not in trial:
                trial["cuenta"] = cuenta
            normalize_movimiento(
                trial,
                cuenta=cuenta,
                convencion_signo=spec.convencion_signo,
                origen=spec.origen,
                contraparte=spec.counterparty,
            )
        except (ValueError, TypeError) as exc:
            invalid.append(
                InvalidRow(line_number=line_no, reason=str(exc), source=str(raw)[:120]),
            )
            continue
        valid_raw.append(trial)

    if not valid_raw:
        return FileNormalizeResult(invalid=invalid, duplicates_ignored=0)

    all_parsed = [
        normalize_movimiento(
            raw,
            cuenta=(
                str(raw.get("cuenta") or spec.cuenta)
                if raw.get(TARGET_FW_SIN_DISCRIMINADOR_KEY)
                else spec.cuenta
            ),
            convencion_signo=spec.convencion_signo,
            origen=spec.origen,
            contraparte=spec.counterparty,
        )
        for raw in valid_raw
    ]
    kept = normalize_lote(
        valid_raw,
        cuenta=spec.cuenta,
        convencion_signo=spec.convencion_signo,
        origen=spec.origen,
        contraparte=spec.counterparty,
    )
    return FileNormalizeResult(
        transactions=kept,
        invalid=invalid,
        duplicates_ignored=len(all_parsed) - len(kept),
    )


def _trailer_validation_report(
    transactions: list[TransactionIn],
    trailer: dict[str, Any],
) -> list[str]:
    if not trailer:
        return []
    messages: list[str] = []
    meta = trailer.get("metadata") or {}
    expected_count = meta.get("count") or trailer.get("count")
    if expected_count is not None:
        try:
            exp = int(str(expected_count).strip())
            if exp != len(transactions):
                messages.append(
                    f"trailer: conteo declarado {exp} distinto de movimientos leídos {len(transactions)}"
                )
        except ValueError:
            messages.append(f"trailer: conteo inválido {expected_count!r}")

    expected_total = meta.get("total") or trailer.get("total_importe") or trailer.get("importe")
    if expected_total is not None:
        try:
            if isinstance(expected_total, Decimal):
                exp_total = expected_total
            else:
                exp_total = Decimal(str(expected_total))
            actual = sum(
                (t.debe or Decimal(0)) + (t.haber or Decimal(0)) for t in transactions
            )
            if exp_total != actual:
                messages.append(
                    f"trailer: importe total declarado {exp_total} distinto de suma leída {actual}"
                )
        except (InvalidOperation, ValueError):
            messages.append(f"trailer: total inválido {expected_total!r}")
    return messages


def normalize_fixed_width_file(path: Path | str, spec: FileMappingSpec) -> FileNormalizeResult:
    by_code = spec.record_types_by_code()
    text = Path(path).read_text(encoding=spec.encoding)
    lines = [ln for ln in text.splitlines() if ln.strip()]
    movement_rows: list[dict[str, Any]] = []
    movement_lines: list[int] = []
    invalid: list[InvalidRow] = []
    header_ctx: dict[str, Any] = {}
    trailer_ctx: dict[str, Any] = {}

    for line_no, line in enumerate(lines, start=1):
        if len(line) != spec.line_length:
            invalid.append(
                InvalidRow(
                    line_number=line_no,
                    reason=f"largo de línea {len(line)} distinto de {spec.line_length}",
                    source=line,
                )
            )
            continue
        if spec.record_type.length == 0:
            record = spec.record_types[0]
        else:
            rt_start = spec.record_type.start
            rt_len = spec.record_type.length
            code = line[rt_start : rt_start + rt_len]
            record = by_code.get(code)
            if record is None:
                invalid.append(
                    InvalidRow(
                        line_number=line_no,
                        reason=f"tipo de registro desconocido: {code!r}",
                        source=line,
                    )
                )
                continue
        try:
            extracted = _extract_record_fields(line, record)
        except (ValueError, TypeError) as exc:
            invalid.append(InvalidRow(line_number=line_no, reason=str(exc), source=line))
            continue

        if record.role == "header":
            header_ctx = extracted
            continue
        if record.role == "trailer":
            trailer_ctx = extracted
            continue
        if record.role == "continuation":
            if not movement_rows:
                invalid.append(
                    InvalidRow(
                        line_number=line_no,
                        reason="registro 88 sin movimiento previo",
                        source=line,
                    )
                )
                continue
            extra = str(extracted.get("concepto") or "").strip()
            if extra:
                prev = movement_rows[-1]
                prev["concepto"] = f"{str(prev.get('concepto') or '')} {extra}".strip()
                prev["descripcion"] = prev["concepto"]
            continue
        if record.role == "movement":
            merged = _merge_header_context(extracted, header_ctx)
            if spec.record_type.length == 0:
                merged[TARGET_FW_SIN_DISCRIMINADOR_KEY] = True
                merged["descripcion_original"] = line
                _apply_constantes(merged, spec)
            movement_rows.append(merged)
            movement_lines.append(line_no)

    result = _normalize_raw_rows(movement_rows, spec=spec, invalid=invalid, line_refs=movement_lines)
    result.trailer_report = _trailer_validation_report(result.transactions, trailer_ctx)
    return result


def normalize_file(
    source_rows: list[dict[str, Any]],
    *,
    spec: FileMappingSpec,
    start_line: int = 2,
) -> FileNormalizeResult:
    """Convierte filas fuente a TransactionIn; no aborta ante errores parciales."""
    invalid: list[InvalidRow] = []
    raw_rows: list[dict[str, Any]] = []
    line_refs: list[int] = []

    for offset, source_row in enumerate(source_rows):
        line_no = start_line + offset
        try:
            raw = _source_row_to_raw(source_row, spec)
            normalize_movimiento(
                raw,
                cuenta=spec.cuenta,
                convencion_signo=spec.convencion_signo,
                origen=spec.origen,
                contraparte=spec.counterparty,
            )
        except (ValueError, TypeError) as exc:
            invalid.append(
                InvalidRow(
                    line_number=line_no,
                    reason=str(exc),
                    source={k: str(v) for k, v in source_row.items()},
                ),
            )
            continue
        raw_rows.append(raw)
        line_refs.append(line_no)

    return _normalize_raw_rows(raw_rows, spec=spec, invalid=invalid, line_refs=line_refs)


def normalize_database_query(
    connection: Any,
    spec: FileMappingSpec,
    params: dict[str, Any],
    *,
    start_row: int = 1,
) -> FileNormalizeResult:
    """Lee movimientos vía DB-API y los normaliza con el mismo flujo que archivos delimitados."""
    if spec.format != "database":
        msg = "spec debe ser format database"
        raise ValueError(msg)
    source_rows = fetch_database_rows(connection, spec, params)
    return normalize_file(source_rows, spec=spec, start_line=start_row)


def load_and_normalize(path: Path | str, mapping_path: Path | str) -> FileNormalizeResult:
    spec = load_mapping_yaml(mapping_path)
    if spec.format == "fixed_width":
        return normalize_fixed_width_file(path, spec)
    if spec.format == "database":
        msg = "format database requiere normalize_database_query con conexión DB-API"
        raise ValueError(msg)
    rows = parse_delimited_file(path, spec)
    return normalize_file(rows, spec=spec)


def load_and_normalize_database(
    connection: Any,
    mapping_path: Path | str,
    params: dict[str, Any],
    *,
    start_row: int = 1,
) -> FileNormalizeResult:
    spec = load_mapping_yaml(mapping_path)
    return normalize_database_query(connection, spec, params, start_row=start_row)