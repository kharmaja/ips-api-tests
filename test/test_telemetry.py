from datetime import datetime, timezone

import allure
import pytest

from src.ips_api_tests.models import TelemetryRequest, TelemetryResponse
from test.constants import NORMAL_GLUCOSE
from test.helpers import (
    assert_field_validation_error,
    assert_response,
    send_glucose,
    validate,
)

pytestmark = [allure.epic("Insulin Pump Simulator"), allure.feature("Telemetry")]


@pytest.fixture
def telemetry():
    return TelemetryRequest(
        glucose_value=NORMAL_GLUCOSE,
        glucose_unit="mmol/L",
        timestamp=datetime.now(timezone.utc),
    )


@allure.title("Отправленная телеметрия считывается через GET")
def test_telemetry_round_trip(client, pump_id, telemetry):
    posted = client.send_telemetry(pump_id, telemetry.model_dump(mode="json"))
    assert_response(posted, 200)

    response = client.get_telemetry(pump_id)
    assert_response(response, 200)
    actual = validate(response, TelemetryResponse)
    assert actual.model_dump() == telemetry.model_dump(), (
        f"Телеметрия не совпадает с отправленной: отправлено {telemetry}, получено {actual}"
    )


@allure.title("GET возвращает последнее значение телеметрии")
def test_get_latest_telemetry(client, pump_id):
    latest_glucose = 6.0
    send_glucose(client, pump_id, NORMAL_GLUCOSE)
    send_glucose(client, pump_id, latest_glucose)

    response = client.get_telemetry(pump_id)
    assert_response(response, 200)
    actual = validate(response, TelemetryResponse)
    assert actual.glucose_value == latest_glucose, (
        f"Ожидалось последнее значение {latest_glucose}, получено {actual.glucose_value}"
    )


@allure.title("Телеметрия отклоняется с указанием поля {field}")
@pytest.mark.parametrize(
    ("field", "value"),
    [
        pytest.param("glucose_value", "invalid", id="value-not-a-number"),
        pytest.param("glucose_unit", 123, id="unit-not-a-string"),
        pytest.param("timestamp", "not-a-date", id="invalid-timestamp"),
    ],
)
def test_telemetry_rejects_invalid_field(client, pump_id, telemetry, field, value):
    payload = telemetry.model_dump(mode="json")
    payload[field] = value

    response = client.send_telemetry(pump_id, payload)
    assert_field_validation_error(response, field)


@allure.title("Телеметрия отклоняется без поля {field}")
@pytest.mark.parametrize("field", ["glucose_value", "glucose_unit", "timestamp"])
def test_telemetry_rejects_missing_field(client, pump_id, telemetry, field):
    payload = telemetry.model_dump(mode="json")
    del payload[field]

    response = client.send_telemetry(pump_id, payload)
    assert_field_validation_error(response, field)
