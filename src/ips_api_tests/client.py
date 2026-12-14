from urllib.parse import quote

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

    def status(self, pump_id):
        return self._request("GET", pump_id, "status")

    def alerts(self, pump_id):
        return self._request("GET", pump_id, "alerts")

    def delete_alert(self, pump_id, payload):
        return self._request("DELETE", pump_id, "alerts", json=payload)

    def delete_all_alerts(self, pump_id):
        return self._request("DELETE", pump_id, "alerts/all")

    def reset_block(self, pump_id):
        return self._request("POST", pump_id, "block/reset")

    def deliver_bolus(self, pump_id):
        return self._request("POST", pump_id, "bolus/deliver")

    def send_telemetry(self, pump_id, payload):
        return self._request("POST", pump_id, "telemetry", json=payload)

    def get_telemetry(self, pump_id):
        return self._request("GET", pump_id, "telemetry")

    def get_settings(self, pump_id):
        return self._request("GET", pump_id, "settings")

    def update_settings(self, pump_id, payload):
        return self._request("POST", pump_id, "settings", json=payload)

    def get_scenarios(self, pump_id):
        return self._request("GET", pump_id, "scenarios")

    def get_current_scenario(self, pump_id):
        return self._request("GET", pump_id, "scenario/current")

    def start_scenario(self, pump_id, scenario_name):
        return self._request("POST", pump_id, f"scenarios/{quote(scenario_name, safe='')}")

    def stop_scenario(self, pump_id):
        return self._request("POST", pump_id, "scenario/stop")
