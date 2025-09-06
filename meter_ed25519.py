import json
import time
import random
from nacl.signing import SigningKey

# Load private key
with open("private.key", "rb") as f:
    sk = SigningKey(f.read())

def create_telemetry(meter_id, area, seq_no):
    reading = {
        "energy_kwh": round(random.uniform(0.5, 5.0), 2),
        "voltage_v": round(random.uniform(220, 240), 1),
        "current_a": round(random.uniform(2, 10), 1)
    }

    telemetry = {
        "MeterID": meter_id,
        "Area": area,
        "SeqNo": seq_no,
        "Timestamp": int(time.time()),
        "Reading": reading,
        "status": "OK" if 225 <= reading["voltage_v"] <= 235 else "ALERT"
    }

    # Sign telemetry
    telemetry_bytes = json.dumps(telemetry, sort_keys=True).encode()
    signature = sk.sign(telemetry_bytes).signature
    telemetry["Signature"] = signature.hex()

    return telemetry
