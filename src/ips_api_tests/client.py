from urllib.parse import quote

import allure
import requests


class PumpsClient:
    def __init__(self, base_url: str, timeout: float = 10):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()

    def close(self):
        self.session.close()

    def _request(self, method: str, pump_id: str, path: str, **kwargs):
        url = f"{self.base_url}/api/v1/pumps/{quote(pump_id, safe='')}/{path}"
        return self.session.request(method, url, timeout=self.timeout, **kwargs)

    @allure.step("Получить статус помпы {pump_id}")
    def status(self, pump_id):
        return self._request("GET", pump_id, "status")

    @allure.step("Получить оповещения помпы {pump_id}")
    def alerts(self, pump_id):
        return self._request("GET", pump_id, "alerts")

    @allure.step("Удалить оповещение помпы {pump_id}")
    def delete_alert(self, pump_id, payload):
        return self._request("DELETE", pump_id, "alerts", json=payload)

    @allure.step("Удалить все оповещения помпы {pump_id}")
    def delete_all_alerts(self, pump_id):
        return self._request("DELETE", pump_id, "alerts/all")

    @allure.step("Сбросить блокировку помпы {pump_id}")
    def reset_block(self, pump_id):
        return self._request("POST", pump_id, "block/reset")

    @allure.step("Запросить подачу болюса для помпы {pump_id}")
    def deliver_bolus(self, pump_id):
        return self._request("POST", pump_id, "bolus/deliver")

    @allure.step("Отправить телеметрию помпы {pump_id}")
    def send_telemetry(self, pump_id, payload):
        return self._request("POST", pump_id, "telemetry", json=payload)

    @allure.step("Получить телеметрию помпы {pump_id}")
    def get_telemetry(self, pump_id):
        return self._request("GET", pump_id, "telemetry")

    @allure.step("Получить настройки помпы {pump_id}")
    def get_settings(self, pump_id):
        return self._request("GET", pump_id, "settings")

    @allure.step("Обновить настройки помпы {pump_id}")
    def update_settings(self, pump_id, payload):
        return self._request("POST", pump_id, "settings", json=payload)

    @allure.step("Получить список сценариев")
    def get_scenarios(self, pump_id):
        return self._request("GET", pump_id, "scenarios")

    @allure.step("Получить текущий сценарий помпы {pump_id}")
    def get_current_scenario(self, pump_id):
        return self._request("GET", pump_id, "scenario/current")

    @allure.step("Запустить сценарий {scenario_name} для помпы {pump_id}")
    def start_scenario(self, pump_id, scenario_name):
        return self._request("POST", pump_id, f"scenarios/{quote(scenario_name, safe='')}")

    @allure.step("Остановить сценарий помпы {pump_id}")
    def stop_scenario(self, pump_id):
        return self._request("POST", pump_id, "scenario/stop")
