import allure

from src.ips_api_tests.models import ResetBlockResponse
from test.constants import LOW_GLUCOSE, NORMAL_GLUCOSE
from test.helpers import assert_response, send_glucose, validate


@allure.epic("Pumps")
@allure.feature("Блокировка помпы")
@allure.title("Сброс блокировки помпы")
def test_reset_block(client, pump_id):
    send_glucose(client, pump_id, NORMAL_GLUCOSE)

    response = client.reset_block(pump_id)
    assert_response(response, 200)
    validate(response, ResetBlockResponse)


@allure.epic("Pumps")
@allure.feature("Блокировка помпы")
@allure.title("Сброс блокировки при низком уровне глюкозы запрещён")
def test_reset_block_with_low_glucose(client, pump_id):
    send_glucose(client, pump_id, LOW_GLUCOSE)

    response = client.reset_block(pump_id)
    assert_response(response, 403)
    result = validate(response, ResetBlockResponse)
    assert result.status == "FAILED", f"Неожиданный статус: {result.status}"
    assert result.message, "В ответе отсутствует причина отказа"
