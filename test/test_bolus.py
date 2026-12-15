import allure

from src.ips_api_tests.models import BolusDeliverResponse
from test.constants import NORMAL_GLUCOSE
from test.helpers import assert_response, send_glucose, validate


@allure.epic("Pumps")
@allure.feature("Болюс")
@allure.title("Запрос на подачу болюса при нормальном уровне глюкозы")
def test_deliver_bolus(client, pump_id):
    send_glucose(client, pump_id, NORMAL_GLUCOSE)

    response = client.deliver_bolus(pump_id)
    assert_response(response, 200)
    validate(response, BolusDeliverResponse)
