from datetime import datetime, timezone


class ValidationError(ValueError):
    pass


def parse_meal_payload(data, partial=False):
    if not isinstance(data, dict):
        raise ValidationError("O corpo da requisição deve ser um objeto JSON.")

    allowed = {"name", "description", "date_time", "in_diet"}
    unknown = set(data) - allowed
    if unknown:
        raise ValidationError("Campo(s) não permitido(s): " + ", ".join(sorted(unknown)) + ".")

    if not partial:
        missing = allowed - set(data)
        if missing:
            raise ValidationError("Campo(s) obrigatório(s) ausente(s): " + ", ".join(sorted(missing)) + ".")

    result = {}
    if "name" in data:
        name = data["name"]
        if not isinstance(name, str) or not name.strip():
            raise ValidationError("'name' deve ser um texto não vazio.")
        if len(name.strip()) > 120:
            raise ValidationError("'name' deve ter no máximo 120 caracteres.")
        result["name"] = name.strip()

    if "description" in data:
        description = data["description"]
        if description is None:
            description = ""
        if not isinstance(description, str):
            raise ValidationError("'description' deve ser um texto.")
        result["description"] = description.strip()

    if "date_time" in data:
        raw_date = data["date_time"]
        if not isinstance(raw_date, str) or not raw_date.strip():
            raise ValidationError("'date_time' deve ser uma data/hora ISO 8601.")
        try:
            parsed = datetime.fromisoformat(raw_date.strip().replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValidationError("'date_time' inválido. Use ISO 8601, por exemplo 2026-12-07T12:30:00-03:00.") from exc
        if parsed.tzinfo is not None:
            parsed = parsed.astimezone(timezone.utc).replace(tzinfo=None)
        result["date_time"] = parsed

    if "in_diet" in data:
        if not isinstance(data["in_diet"], bool):
            raise ValidationError("'in_diet' deve ser true ou false.")
        result["in_diet"] = data["in_diet"]

    if partial and not result:
        raise ValidationError("Informe ao menos um campo para atualizar.")
    return result
