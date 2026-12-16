from uuid import uuid4

import pytest

from src.ips_api_tests.client import PumpsClient


@pytest.fixture
def client():
    api = PumpsClient("https://ips.alexgallax-edu.ru")
    yield api
    api.close()


@pytest.fixture
def pump_id():
    return str(uuid4())
