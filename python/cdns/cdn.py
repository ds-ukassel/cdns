from dataclasses import dataclass
from typing import Literal, NotRequired, TypedDict


HistoryEvent = TypedDict(
    "HistoryEvent",
    {
        "date": str,
        "event": Literal[
            "acquisition",
            "merger",
            "rebrand",
            "announcement",
            "company_rename",
            "asset_sale",
            "customer_contract_sale",
            "bankruptcy",
            "service_closure",
        ],
        "subject": str,
        "from": NotRequired[str],
        "to": NotRequired[str],
    },
)


@dataclass
class IPRange:
    range_type: Literal["ipv4", "ipv6", "combined"]
    ranges: list[str] | None = None
    last_updated: str | None = None  # ISO8601 date
    url: str | None = None


@dataclass
class CDN:
    name: str
    domains: list[str]
    headers: list[dict[str, str | None]]
    ranges: list[IPRange]
    asns: list[int]
    certificates: list[str]
    history: list[HistoryEvent] | None = None
