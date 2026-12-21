import datetime
from typing import Any

from requests import Session

from scraper.logger import LOGGER
from scraper.parser import PARSERS, Parser
from scraper.utils import RangeRow

RANGE_SOURCE_API = "api"
RANGE_SOURCE_STATIC = "static"


def _fetch_url_source(
    cdn_name: str, source: dict[str, Any], session: Session
) -> tuple[set[str], set[str]]:
    parser: type[Parser] | None = PARSERS.get(cdn_name)
    if parser is None:
        raise LookupError(f"No parser found for CDN '{cdn_name}'.")
    content = parser.fetch(source["url"], session)
    return parser.parse(content)


def get_ranges(
    session: Session, timestamp: datetime.datetime, cdn: dict[str, Any]
) -> list[RangeRow]:
    name: str = cdn["name"]
    sources: list[dict[str, Any]] = cdn.get("ranges", [])
    if not sources:
        LOGGER.info(f"No ranges found for CDN '{name}'. Skipping...")
        return []

    rows: list[RangeRow] = []

    for source in sources:
        try:
            # Official API
            if "url" in source:
                LOGGER.info(f"Fetching URL source for CDN '{name}'...")
                ipv4, ipv6 = _fetch_url_source(name, source, session)
                rows += [
                    (name, timestamp, ip_range, 4, RANGE_SOURCE_API)
                    for ip_range in ipv4
                ]
                rows += [
                    (name, timestamp, ip_range, 6, RANGE_SOURCE_API)
                    for ip_range in ipv6
                ]
                LOGGER.info(
                    f"Parsed {len(ipv4)} IPv4 and {len(ipv6)} IPv6 ranges for CDN '{name}'."
                )

            # Static IP Ranges
            elif "ranges" in source:
                range_type = source.get("range_type")
                version = int(range_type.replace("ipv", "")) if range_type else None
                if version is None:
                    raise ValueError(
                        f"Invalid range type '{range_type}' for static ranges of CDN '{name}'."
                    )
                static_ranges = source["ranges"]
                rows += [
                    (name, timestamp, ip_range, version, RANGE_SOURCE_STATIC)
                    for ip_range in static_ranges
                ]
                LOGGER.info(
                    f"Added {len(static_ranges)} static {range_type} ranges for CDN '{name}'."
                )

            else:
                raise ValueError(f"No valid source found for CDN '{name}'.")

        except Exception:
            LOGGER.exception(f"Error processing source for CDN '{name}'. Skipping...")

    return rows
