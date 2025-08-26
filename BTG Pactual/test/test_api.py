from fastapi.testclient import TestClient
from main import app
from deps.auth import create_token

client = TestClient(app)
jwt = create_token("u1", "CLIENT")
headers = {"Authorization": f"Bearer {jwt}"}


def test_list_funds():
    r = client.get("/funds", headers=headers)
    assert r.status_code == 200
    assert isinstance(r.json(), list)
