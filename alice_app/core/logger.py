import json
import os
from datetime import datetime
from pathlib import Path

APPDATA_DIR = Path(os.getenv("APPDATA", ".")) / "AliceHalcyonAI"
LOG_FILE = APPDATA_DIR / "activity_log.json"

def log_action(action, details):
    APPDATA_DIR.mkdir(parents=True, exist_ok=True)

    if LOG_FILE.exists():
        try:
            data = json.loads(LOG_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            data = []
    else:
        data = []

    data.append({
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "action": action,
        "details": details
    })

    LOG_FILE.write_text(json.dumps(data, indent=4, ensure_ascii=False), encoding="utf-8")
