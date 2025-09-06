
import json, time, base64
from nacl.signing import VerifyKey
from nacl.exceptions import BadSignatureError
import secrets

REGISTRY = {
    "MTR-001": {
      
        "pubkey_b64": "3RdXQnzE4j+5dUR1sv0xgHOoOjEAHOV/qDIMBDSdZ3E=",
        "last_seq": 0,
        "last_nonce": None
    }
}

CHALLENGE_TTL = 30  

def verify_ed25519_signature(pubkey_b64: str, message: bytes, signature_b64: str) -> bool:
    try:
        vk = VerifyKey(base64.b64decode(pubkey_b64))
        signature = base64.b64decode(signature_b64)
        vk.verify(message, signature)  
        return True
    except (BadSignatureError, Exception) as e:
        return False

def verify_telemetry(payload_json: str):
    try:
        payload = json.loads(payload_json)
        mid = payload["MeterID"]
        seq = payload["SeqNo"]
        sig_b64 = payload["Signature"]
        reg = REGISTRY.get(mid)
        if not reg:
            return False, "Unknown MeterID"

        
        if seq <= reg["last_seq"]:
            return False, "SeqNo not monotonic (possible replay)"

        
        signed_part = json.dumps({
            "MeterID": mid,
            "SeqNo": seq,
            "Timestamp": payload["Timestamp"],
            "Reading": payload["Reading"]
        }, separators=(",", ":"), sort_keys=True).encode()

        if not verify_ed25519_signature(reg["pubkey_b64"], signed_part, sig_b64):
            return False, "Ed25519 signature verification failed"

      
        r = payload["Reading"]
        energy = float(r["energy_kwh"])
        voltage = float(r["voltage_v"])
        current = float(r["current_a"])
        power_kw = (voltage * current) / 1000.0
        if power_kw > 0:
            ratio = energy / power_kw
            if not (0.5 <= ratio <= 1.5):
                return False, f"Physics inconsistency (ratio {ratio:.2f})"

        reg["last_seq"] = seq
        return True, "OK"
    except Exception as e:
        return False, f"Error: {e}"

def issue_challenge(meter_id: str):
    reg = REGISTRY.get(meter_id)
    if not reg:
        raise KeyError("unknown meter")
    nonce = secrets.token_hex(16)
    reg["last_nonce"] = {"nonce": nonce, "issued_at": time.time()}
    return {"MeterID": meter_id, "Nonce": nonce, "TTL": CHALLENGE_TTL, "Timestamp": int(time.time())}

def verify_challenge_response(payload_json: str):
    try:
        payload = json.loads(payload_json)
        mid = payload["MeterID"]
        resp_b64 = payload["Response"]
        reg = REGISTRY.get(mid)
        if not reg:
            return False, "Unknown MeterID"
        info = reg["last_nonce"]
        if not info:
            return False, "No challenge issued"
        if time.time() - info["issued_at"] > CHALLENGE_TTL:
            return False, "Challenge expired"

        signed_part = (info["nonce"] + "|" + str(payload["Timestamp"])).encode()
        if not verify_ed25519_signature(reg["pubkey_b64"], signed_part, resp_b64):
            return False, "Challenge signature verification failed"

        reg["last_nonce"] = None
        return True, "Challenge verified"
    except Exception as e:
        return False, f"Error: {e}"


if __name__ == "__main__":
    print("Backend started. Registry meters:", list(REGISTRY.keys()))
 
    print("Issue challenge for MTR-001 ->", issue_challenge("MTR-001"))
