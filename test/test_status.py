import allure
import pytest

from src.ips_api_tests.models import PumpStatus
from test.constants import HIGH_GLUCOSE, LOW_GLUCOSE, NORMAL_GLUCOSE
from test.helpers import assert_response, send_glucose, validate


@allure.epic("Pumps")
@allure.feature("Статус помпы")
@allure.title("Получение статуса помпы")
def test_get_status(client, pump_id):
    response = client.status(pump_id)
    assert_response(response, 200)
    status = validate(response, PumpStatus)
    assert status.alerts_count >= 0, f"Количество оповещений отрицательно: {status.alerts_count}"


@allure.epic("Pumps")
@allure.feature("Статус помпы")
@allure.title("Статус отражает полученное значение глюкозы")
@pytest.mark.parametrize(
    "glucose",
    [
        pytest.param(LOW_GLUCOSE, id="low"),
        pytest.param(NORMAL_GLUCOSE, id="normal"),
        pytest.param(HIGH_GLUCOSE, id="high"),
    ],
)
def test_status_reflects_glucose(client, pump_id, glucose):
    send_glucose(client, pump_id, glucose)

    response = client.status(pump_id)
    assert_response(response, 200)
    status = validate(response, PumpStatus)
    assert status.current_glucose_value == glucose, (
        f"После отправки {glucose} в статусе указано {status.current_glucose_value}"
    )


@allure.epic("Pumps")
@allure.feature("Проверка идентификатора помпы")
@allure.title("Получение статуса с разными значениями pump_id")
@pytest.mark.parametrize(
    "pump_id",
    [
        "1",
        "0",
        "-1",
        "abc",
        "несуществующая-помпа",
        "a" * 255,
        "pump id",
        "pump@id",
    ],
    ids=["number", "zero", "negative", "letters", "unicode", "long", "space", "special-character"],
)
def test_status_with_different_pump_ids(client, pump_id):
    response = client.status(pump_id)

    # Swagger определяет pump_id как строку, но не описывает допустимые ID и 404.
    assert response.status_code in (200, 404, 422), (
        f"Для pump_id={pump_id!r} получен неожиданный HTTP {response.status_code}: "
        f"{response.text[:500]}"
    )

    if response.status_code == 200:
        validate(response, PumpStatus)
    elif response.status_code == 422:
        assert isinstance(response.json().get("detail"), list), (
            f"Для pump_id={pump_id!r} ответ 422 не содержит список ошибок: {response.text}"
        )
