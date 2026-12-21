import datetime
from pathlib import Path

from requests import Session

from scraper import ipinfo, range_api
from scraper.clickhouse_service import ClickhouseService
from scraper.config import CDN_DATABASE, CDN_YAML, IPINFO_DATABASE
from scraper.logger import LOGGER
from scraper.utils import read_yaml


def main():
    cdns = read_yaml(Path(CDN_YAML))
    timestamp = datetime.datetime.now(datetime.timezone.utc)
    failed: set[str] = set()

    with (
        Session() as session,
        ClickhouseService(**CDN_DATABASE) as clickhouse_cdn,  # ty: ignore[invalid-argument-type]
        ClickhouseService(**IPINFO_DATABASE) as clickhouse_ipinfo,  # ty: ignore[invalid-argument-type]
    ):
        LOGGER.info("Scraping ranges...")
        for cdn in cdns:
            name = cdn["name"]
            rows = []

            try:
                LOGGER.info(f"Fetching ranges for CDN '{name}'...")
                rows += range_api.get_ranges(session, timestamp, cdn)
            except Exception:
                LOGGER.exception(f"Failed to fetch ranges for CDN '{name}'.")
                failed.add(f"{name} (API)")

            try:
                LOGGER.info(f"Looking up IPINfo data for CDN '{name}'...")
                rows += ipinfo.get_ranges(clickhouse_ipinfo, timestamp, cdn)
            except Exception:
                LOGGER.exception(f"IPInfo lookup failed for CDN '{name}'.")
                failed.add(f"{name} (IPInfo)")

            if rows:
                try:
                    LOGGER.info(f"Inserting rows into ClickHouse for CDN '{name}'...")
                    clickhouse_cdn.insert_data(rows)
                except Exception:
                    LOGGER.exception(
                        f"Inserting rows into ClickHouse failed for CDN '{name}'."
                    )
                    failed.add(f"{name} (ClickHouse)")

    if failed:
        LOGGER.error(f"Finished with errors for: {', '.join(sorted(failed))}")
    LOGGER.info("Done.")


if __name__ == "__main__":
    main()
