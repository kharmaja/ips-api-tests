import allure
import pytest

from src.ips_api_tests.models import Alert
from test.constants import LOW_GLUCOSE
from test.helpers import assert_response, send_glucose, validate


@allure.epic("Pumps")
@allure.feature("Оповещения")
@allure.title("Получение списка оповещений")
def test_get_alerts(client, pump_id):
    response = client.alerts(pump_id)
    assert_response(response, 200)
    validate(response, list[Alert])


@allure.epic("Pumps")
@allure.feature("Оповещения")
@allure.title("Удаление всех оповещений")
def test_delete_all_alerts(client, pump_id):
    response = client.delete_all_alerts(pump_id)
    assert_response(response, 200)
    alerts = validate(response, list[Alert])
    assert alerts == [], f"После удаления всех оповещений получен непустой список: {alerts}"

    after = client.alerts(pump_id)
    assert_response(after, 200)
    assert validate(after, list[Alert]) == [], (
        f"Оповещения сохранились после удаления: {after.text}"
    )


@allure.epic("Pumps")
@allure.feature("Оповещения")
@allure.title("Удаление оповещения с некорректными данными")
@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"level": "unknown", "timestamp": "2026-01-01T00:00:00Z"},
        {"level": "critical", "timestamp": "not-a-date"},
        {"level": None, "timestamp": "2026-01-01T00:00:00Z"},
    ],
    ids=["empty", "invalid-level", "invalid-timestamp", "null-level"],
)
def test_delete_alert_invalid_body(client, pump_id, payload):
    response = client.delete_alert(pump_id, payload)
    assert_response(response, 422)

    body = response.json()
    assert isinstance(body.get("detail"), list) and body["detail"], (
        f"Нет подробностей ошибки валидации: {body}"
    )


@allure.epic("Pumps")
@allure.feature("Оповещения")
@allure.title("Удаление корректного оповещения")
def test_delete_alert(client, pump_id):
    send_glucose(client, pump_id, LOW_GLUCOSE)
    before = client.alerts(pump_id)
    assert_response(before, 200)
    alerts = validate(before, list[Alert])
    assert alerts, "После отправки низкого уровня глюкозы оповещение не появилось"
    target = alerts[0]

    response = client.delete_alert(pump_id, target.model_dump(mode="json"))
    assert_response(response, 200)
    remaining = validate(response, list[Alert])
    assert remaining.count(target) < alerts.count(target), f"Оповещение не удалено: {target}"


@allure.epic("Pumps")
@allure.feature("Оповещения")
@allure.title("Повторное удаление всех оповещений")
def test_delete_all_alerts_twice(client, pump_id):
    first = client.delete_all_alerts(pump_id)
    assert_response(first, 200)

    second = client.delete_all_alerts(pump_id)
    assert_response(second, 200)
    assert validate(second, list[Alert]) == [], (
        f"После повторного удаления остались оповещения: {second.text}"
    )


@allure.epic("Pumps")
@allure.feature("Оповещения")
@allure.title("Количество оповещений в статусе совпадает со списком")
def test_alert_count_matches_list(client, pump_id):
    from src.ips_api_tests.models import PumpStatus

    send_glucose(client, pump_id, LOW_GLUCOSE)

    alerts_response = client.alerts(pump_id)
    assert_response(alerts_response, 200)
    alerts = validate(alerts_response, list[Alert])

    status_response = client.status(pump_id)
    assert_response(status_response, 200)
    status = validate(status_response, PumpStatus)
    assert status.alerts_count == len(alerts), (
        f"В статусе {status.alerts_count} оповещений, в списке {len(alerts)}"
    )
