import json
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent


def load_config():
    with open(PROJECT_DIR / "config.json", encoding="utf-8") as f:
        config = json.load(f)

    raw_dir = Path(config["raw_dir"])
    if not raw_dir.is_absolute():
        raw_dir = PROJECT_DIR / raw_dir
    config["raw_dir"] = str(raw_dir)
    return config