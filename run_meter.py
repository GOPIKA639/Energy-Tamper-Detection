import requests
import time
from meter_ed25519 import create_telemetry

meters = ["MTR-001", "MTR-002", "MTR-003"]
areas = {
    "MTR-001": "Medavakkam",
    "MTR-002": "Velachery",
    "MTR-003": "Tambaram"
}

seq = {m: 0 for m in meters}
URL = "http://127.0.0.1:5000/logs"

while True:
    for meter in meters:
        seq[meter] += 1
        telemetry = create_telemetry(meter, areas[meter], seq[meter])
        try:
            r = requests.post(URL, json=telemetry)
            print(f"Sent telemetry: {telemetry}")
        except Exception as e:
            print("Error sending telemetry:", e)
    time.sleep(5)
