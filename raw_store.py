import json
import logging
from datetime import datetime, timezone
from pathlib import Path

logger = logging.getLogger(__name__)


def save_raw(payload, raw_dir, name="weather"):
    """Save the raw API payload exactly as fetched, with a timestamp in the file name."""
    folder = Path(raw_dir)
    folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = folder / f"{name}_{stamp}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    logger.info("Saved raw data to %s", path)
    return path


def load_raw(path):
    """Read a saved raw payload back in."""
    with open(path, encoding="utf-8") as f:
        return json.load(f)