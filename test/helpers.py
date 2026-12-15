from datetime import datetime, timezone

from pydantic import TypeAdapter, ValidationError


def assert_response(response, status):
    assert response.status_code == status, (
        f"{response.request.method} {response.url}: ожидался HTTP {status}, "
        f"получен {response.status_code}; ответ: {response.text[:1000]}"
    )


def validate(response, model):
    try:
        return TypeAdapter(model).validate_python(response.json())
    except (ValueError, ValidationError) as exc:
        raise AssertionError(
            f"Ответ {response.url} не соответствует схеме {model}: {exc}; "
            f"тело: {response.text[:1000]}"
        ) from exc


def assert_field_validation_error(response, field):
    assert_response(response, 422)
    errors = validate(response, dict).get("detail")
    assert isinstance(errors, list), f"В ответе нет списка detail: {response.text}"

    locations = [error.get("loc") for error in errors if isinstance(error, dict)]
    assert ["body", field] in locations, (
        f"Ожидалась ошибка в поле {field}, получены ошибки в полях: {locations}"
    )


def send_glucose(client, pump_id, value):
    response = client.send_telemetry(
        pump_id,
        {
            "glucose_value": value,
            "glucose_unit": "mmol/L",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    )
    assert_response(response, 200)
