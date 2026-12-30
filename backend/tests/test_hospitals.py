"""주변 병원 검색의 좌표/반경 검증에 대한 테스트."""
import pytest
from fastapi.testclient import TestClient

from app.api.routes import hospitals
from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def fake_find_nearby(monkeypatch):
    """실제 Overpass API를 호출하지 않도록 대체한다."""

    async def find_nearby(lat, lng, radius_m):
        return []

    monkeypatch.setattr(hospitals, "find_nearby", find_nearby)


@pytest.mark.parametrize(
    "params",
    [
        {"lat": 91, "lng": 127},
        {"lat": 37.5, "lng": -181},
        {"lat": "nan", "lng": 127},
        {"lat": 37.5, "lng": 127, "radius_m": 0},
        {"lat": 37.5, "lng": 127, "radius_m": 10001},
    ],
)
def test_out_of_range_values_return_422(params):
    assert client.get("/api/hospitals/nearby", params=params).status_code == 422


@pytest.mark.parametrize("params", [{"lat": 37.5, "lng": 127}, {"lat": -90, "lng": 180}])
def test_valid_values_are_accepted(params):
    assert client.get("/api/hospitals/nearby", params=params).status_code == 200
