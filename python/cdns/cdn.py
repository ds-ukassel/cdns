import json
from dataclasses import dataclass
from functools import cache
from importlib.resources import files
from types import MappingProxyType
from typing import Any, Literal, Mapping, NotRequired, TypedDict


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

ImmutableDict = MappingProxyType


@dataclass(frozen=True)
class IPRange:
    range_type: Literal["ipv4", "ipv6", "combined"]
    ranges: tuple[str, ...] | None = None
    last_updated: str | None = None  # ISO8601 date
    url: str | None = None

    @staticmethod
    def from_dict(data: Mapping[str, Any]):
        return IPRange(
            range_type=data["range_type"],
            ranges=tuple(data["ranges"]) if "ranges" in data else None,
            last_updated=data.get("last_updated"),
            url=data.get("url"),
        )

    @staticmethod
    def load_ranges() -> Mapping[str, tuple[str, ...]]:
        path = files("cdns").joinpath("dist/ranges.json")

        with path.open("r", encoding="utf-8") as file:
            return {
                cdn_name: tuple(sorted(data.get("ranges") or ()))
                for cdn_name, data in json.load(file).items()
            }


@dataclass(frozen=True)
class CDN:
    name: str
    type: str | None = None
    website: str | None = None
    domains: tuple[str, ...] | None = None
    headers: tuple[ImmutableDict[str, str | None], ...] | None = None
    ranges: tuple[IPRange, ...] | None = None
    asns: tuple[int, ...] | None = None
    certificates: tuple[str, ...] | None = None
    history: tuple[HistoryEvent, ...] | None = None

    @staticmethod
    def from_dict(data: Mapping[str, Any]):
        return CDN(
            name=data["name"],
            type=data.get("type"),
            website=data.get("website"),
            domains=tuple(data["domains"]) if "domains" in data else None,
            headers=tuple(ImmutableDict(d) for d in data["headers"])
            if "headers" in data
            else None,
            ranges=tuple(IPRange.from_dict(ip_range) for ip_range in data["ranges"])
            if "ranges" in data
            else None,
            asns=tuple(data["asns"]) if "asns" in data else None,
            certificates=tuple(data["certificates"])
            if "certificates" in data
            else None,
            history=tuple(data["history"]) if "history" in data else None,
        )

    @staticmethod
    @cache
    def load_cdns() -> tuple["CDN", ...]:
        path = files("cdns").joinpath("dist/cdns.json")

        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        return tuple(CDN.from_dict(d) for d in data)
