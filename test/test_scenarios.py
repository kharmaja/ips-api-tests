from collections import Counter

import allure

from src.ips_api_tests.models import (
    ScenarioResponse,
    StartScenarioResponse,
    StopScenarioResponse,
)
from test.helpers import assert_response, validate


@allure.epic("Insulin Pump Simulator")
@allure.feature("Telemetry Scenarios")
@allure.title("Каталог содержит сценарии с уникальными именами")
def test_list_scenarios(client, pump_id):
    response = client.get_scenarios(pump_id)
    assert_response(response, 200)
    scenarios = validate(response, list[ScenarioResponse])

    assert scenarios, "Сервер вернул пустой каталог сценариев"
    name_counts = Counter(scenario.scenario_name for scenario in scenarios)
    duplicate_names = [name for name, count in name_counts.items() if count > 1]
    assert not duplicate_names, f"В каталоге есть повторяющиеся имена: {duplicate_names}"


@allure.epic("Insulin Pump Simulator")
@allure.feature("Telemetry Scenarios")
@allure.title("Запущенный сценарий становится текущим и останавливается")
def test_scenario_lifecycle(client, pump_id):
    catalog = client.get_scenarios(pump_id)
    assert_response(catalog, 200)
    scenarios = validate(catalog, list[ScenarioResponse])
    assert scenarios, "В каталоге нет сценария для запуска"
    name = scenarios[0].scenario_name

    start = client.start_scenario(pump_id, name)
    assert_response(start, 200)

    try:
        started = validate(start, StartScenarioResponse)
        assert started.pump_id == pump_id, f"Сценарий запущен для другой помпы: {started}"
        assert started.scenarios_name == name, f"Запущен другой сценарий: {started}"

        response = client.get_current_scenario(pump_id)
        assert_response(response, 200)
        current = validate(response, ScenarioResponse)
        assert current.scenario_name == name, f"Ожидался сценарий {name}, получен {current}"
    finally:
        stopped = client.stop_scenario(pump_id)

    assert_response(stopped, 200)
    result = validate(stopped, StopScenarioResponse)
    assert result.pump_id == pump_id, f"Остановлен сценарий другой помпы: {result}"
