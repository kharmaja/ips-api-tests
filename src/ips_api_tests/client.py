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
