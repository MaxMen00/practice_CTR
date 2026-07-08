from decimal import Decimal, InvalidOperation


class ValidationError(Exception):
    pass


def require_fields(row: dict[str, str], fields: list[str], row_index: int) -> None:
    missing = [field for field in fields if not row.get(field)]
    if missing:
        raise ValidationError(
            f"Row {row_index}: missing required fields: {', '.join(missing)}"
        )


def parse_decimal(value: str, field_name: str, row_index: int) -> Decimal:
    if not value:
        raise ValidationError(f"Row {row_index}: field '{field_name}' is empty")
    try:
        normalized = value.replace(" ", "").replace(",", ".")
        return Decimal(normalized)
    except InvalidOperation as exc:
        raise ValidationError(
            f"Row {row_index}: invalid decimal in '{field_name}': {value}"
        ) from exc


def parse_int(value: str, field_name: str, row_index: int) -> int:
    if not value:
        raise ValidationError(f"Row {row_index}: field '{field_name}' is empty")
    try:
        return int(float(value.replace(",", ".")))
    except ValueError as exc:
        raise ValidationError(
            f"Row {row_index}: invalid integer in '{field_name}': {value}"
        ) from exc
