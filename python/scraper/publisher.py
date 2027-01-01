import datetime
import json
from pathlib import Path

from requests import Session

from scraper.config import CDN_YAML
from scraper.logger import LOGGER
from scraper.scraper.range_api import get_ranges
from scraper.utils import read_yaml


def main():
    cdns = read_yaml(Path(CDN_YAML))
    timestamp = datetime.datetime.now(datetime.timezone.utc)

    result: dict[str, dict] = {}
    failed: list[str] = []

    with Session() as session:
        for cdn in cdns:
            name = cdn["name"]
            try:
                rows = get_ranges(session, timestamp, cdn)
            except Exception:
                LOGGER.exception(f"Failed to fetch ranges for CDN '{name}'.")
                failed.append(name)
                continue
            if rows:
                result[name] = {
                    "ranges": sorted({row[2] for row in rows}),
                    "timestamp": timestamp.isoformat(),
                }

    if failed:
        LOGGER.error(f"Failed CDNs: {', '.join(failed)}.")

    result = dict(sorted(result.items()))
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
