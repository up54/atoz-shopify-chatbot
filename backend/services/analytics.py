import json, time, os

LOG_PATH = "./chat_analytics.log"

def log_turn(user_id: str, intent: str, confidence: float, escalated: bool):
    rec = {
        "ts": time.time(),
        "user_id": user_id,
        "intent": intent,
        "confidence": confidence,
        "escalated": escalated
    }
    line = json.dumps(rec, ensure_ascii=False)
    print("ANALYTICS:", line, flush=True)
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(line + "\n")
