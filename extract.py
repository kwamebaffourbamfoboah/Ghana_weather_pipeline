import logging
from datetime import datetime, timedelta, timezone

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger(__name__)


class ExtractError(Exception):
    """The weather data could not be downloaded or was not in the expected shape."""


def make_session(backoff_factor=1):
    """A requests session that retries failed calls with growing waits (1s, 2s, 4s, 8s)."""
    retry = Retry(
        total=4,
        backoff_factor=backoff_factor,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=("GET",),
    )
    adapter = HTTPAdapter(max_retries=retry)
    session = requests.Session()
    session.mount("https://", adapter)
    session.mount("http://", adapter)    # so tests can use a local server
    return session


def date_range(days, today=None):
    """The last `days` complete days: from `days` ago up to yesterday."""
    # Ghana is on UTC all year, so UTC dates match local dates
    today = today or datetime.now(timezone.utc).date()
    return today - timedelta(days=days), today - timedelta(days=1)


def fetch_city(session, config, city, start, end):
    params = {
        "latitude": city["latitude"],
        "longitude": city["longitude"],
        "daily": ",".join(config["daily_variables"]),
        "timezone": config["timezone"],
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
    }
    try:
        response = session.get(config["api_url"], params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
    except (requests.RequestException, ValueError) as e:
        raise ExtractError(f"Could not fetch weather for {city['name']}: {e}") from e

    if "daily" not in data:
        raise ExtractError(f"Response for {city['name']} has no 'daily' section: {data}")

    logger.info("Fetched %s: %d days", city["name"], len(data["daily"]["time"]))
    return {"city": city["name"], "params": params, "response": data}


def extract(config):
    """Fetch the last N days of daily weather for every city. Returns the raw payload."""
    start, end = date_range(config["days"])
    session = make_session()
    cities = [fetch_city(session, config, city, start, end) for city in config["cities"]]
    return {
        "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "cities": cities,
    }