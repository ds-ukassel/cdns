import datetime
from typing import Any

from scraper.clickhouse_service import ClickhouseService
from scraper.logger import LOGGER
from scraper.utils import RangeRow

RANGE_SOURCE_IPINFO = "ipinfo"


def get_networks(service: ClickhouseService, asn: int) -> list[str]:
    result = service.execute_query(
        "SELECT network FROM {table} WHERE asn={asn:UInt32}", parameters={"asn": asn}
    )
    return [row[0] for row in result.result_rows]


def detect_range_type(ip_range: str) -> int:
    if "." in ip_range:
        return 4
    if ":" in ip_range:
        return 6
    raise ValueError(f"Unexpected network type: {ip_range}")


def get_ranges(
    clickhouse: ClickhouseService, timestamp: datetime.datetime, cdn: dict[str, Any]
) -> list[RangeRow]:
    name: str = cdn["name"]
    asns: list[int] = cdn.get("asns", [])
    if not asns:
        LOGGER.info(f"No ASNs found for CDN '{name}'. Skipping...")
        return []

    LOGGER.info(f"Fetching ranges for CDN '{name}' from IPInfo database...")

    rows: list[RangeRow] = []
    for asn in asns:
        for ip_range in get_networks(clickhouse, asn):
            try:
                range_type = detect_range_type(ip_range)
            except ValueError:
                LOGGER.exception(
                    f"Error detecting network type for CDN '{name}' and ASN '{asn}'."
                )
                continue
            rows.append((name, timestamp, ip_range, range_type, RANGE_SOURCE_IPINFO))

    LOGGER.info(f"Fetched {len(rows)} ranges for {len(asns)} ASNs.")
    return rows
