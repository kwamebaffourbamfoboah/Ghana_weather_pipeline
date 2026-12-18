import logging

from config import load_config
from extract import extract, ExtractError
from raw_store import save_raw

logger = logging.getLogger(__name__)


def main():
    config = load_config()
    try:
        payload = extract(config)
    except ExtractError as e:
        logger.error("Extract failed: %s", e)
        raise SystemExit(1)
    save_raw(payload, config["raw_dir"])


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    main()