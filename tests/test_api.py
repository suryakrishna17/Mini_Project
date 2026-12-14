from fastapi.testclient import TestClient

from backend.main import app


def test_api_health_dataset_models_and_predict():
    with TestClient(app) as client:
        assert client.get("/api/health").status_code == 200

        ds = client.get("/api/dataset").json()
        assert ds["profile"]["total_rows"] == 240
        assert len(ds["hardware_capture"]) == 20

        models = client.get("/api/models").json()
        assert len(models["comparison"]) >= 4

        pred_norm = client.post(
            "/api/predict",
            json={
                "voltage": 3.75,
                "current": 0.74,
                "battery_temp": 28.9,
                "ambient_temp": 24.4,
                "humidity_percent": 45.0,
            },
        )
        assert pred_norm.status_code == 200
        assert pred_norm.json()["result"]["fault_type"] == "Normal"

        pred_ov = client.post(
            "/api/predict",
            json={
                "voltage": 4.28,
                "current": 0.80,
                "battery_temp": 30.2,
                "ambient_temp": 24.5,
                "humidity_percent": 45.0,
            },
        )
        assert pred_ov.status_code == 200
        assert pred_ov.json()["result"]["fault_type"] == "Overvoltage"

        csv_resp = client.get("/api/readings/export.csv")
        assert csv_resp.status_code == 200
        assert "voltage,current,battery_temp" in csv_resp.text


def test_api_serial_parse_endpoint():
    with TestClient(app) as client:
        bad = client.post("/api/serial/parse", json={"line": "bad_line"})
        assert bad.status_code == 422

        ok = client.post("/api/serial/parse", json={"line": "3.74,0.85,29.5,24.8,47.0"})
        assert ok.status_code == 200
        assert ok.json()["result"]["voltage"] == 3.74
