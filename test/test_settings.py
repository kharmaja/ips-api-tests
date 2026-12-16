import allure
import pytest

from src.ips_api_tests.models import SettingsResponse
from test.helpers import assert_field_validation_error, assert_response, validate

pytestmark = [allure.epic("Insulin Pump Simulator"), allure.feature("Settings")]


@pytest.fixture
def settings_payload(client, pump_id):
    response = client.get_settings(pump_id)
    assert_response(response, 200)
    return validate(response, SettingsResponse).model_dump(exclude={"range"})


@allure.title("Настройки содержат допустимые границы")
def test_settings_range(client, pump_id):
    response = client.get_settings(pump_id)
    assert_response(response, 200)
    settings = validate(response, SettingsResponse)

    limits = settings.range
    assert limits.min_level < limits.max_level, f"Некорректные границы уровня: {limits}"
    assert limits.min_basal < limits.max_basal, f"Некорректные границы лимита: {limits}"
    assert limits.min_basal <= settings.user_max_basal_limit <= limits.max_basal, (
        f"Сохранённый лимит {settings.user_max_basal_limit} за пределами {limits}"
    )


@allure.title("Лимит на границе {limit} сохраняется")
@pytest.mark.parametrize("limit", [100, 350], ids=["minimum", "maximum"])
def test_settings_accept_boundary(client, pump_id, settings_payload, limit):
    payload = {**settings_payload, "user_max_basal_limit": limit}
    updated = client.update_settings(pump_id, payload)

    try:
        assert_response(updated, 200)
        actual = validate(updated, SettingsResponse)
        assert actual.user_max_basal_limit == limit, f"В ответе POST получен другой лимит: {actual}"

        response = client.get_settings(pump_id)
        assert_response(response, 200)
        saved = validate(response, SettingsResponse)
        assert saved.model_dump(exclude={"range"}) == payload, (
            f"Сохранённые настройки отличаются: отправлено {payload}, получено {saved}"
        )
    finally:
        if updated.ok:
            assert_response(client.update_settings(pump_id, settings_payload), 200)


@allure.title("Настройки отклоняют {field} со значением {value}")
@pytest.mark.parametrize(
    ("field", "value"),
    [
        pytest.param("user_max_basal_limit", 99, id="basal-below-minimum"),
        pytest.param("user_max_basal_limit", 351, id="basal-above-maximum"),
        pytest.param("user_max_basal_limit", 100.5, id="fractional-basal-limit"),
        pytest.param("low_critical_level", 1.99, id="level-below-minimum"),
        pytest.param("high_critical_level", 20.01, id="level-above-maximum"),
    ],
)
def test_settings_reject_invalid_value(client, pump_id, settings_payload, field, value):
    payload = {**settings_payload, field: value}
    response = client.update_settings(pump_id, payload)

    try:
        assert_field_validation_error(response, field)
    finally:
        if response.ok:
            assert_response(client.update_settings(pump_id, settings_payload), 200)
