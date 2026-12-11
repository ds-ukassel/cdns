import json
from dataclasses import dataclass
from importlib.resources import files
from typing import Literal


@dataclass
class IPRange:
    range_type: Literal["ipv4", "ipv6", "combined"]
    ranges: list[str] | None = None
    last_updated: str | None = None  # ISO8601 date
    url: str | None = None

    @staticmethod
    def load_ranges() -> dict[str, list[str]]:
        path = files("cdns").joinpath("dist/ranges.json")

        with path.open("r", encoding="utf-8") as file:
            return {cdn_name: data.get("ranges") for cdn_name, data in json.load(file).items()}


@dataclass
class CDN:
    name: str
    type: str | None = None
    website: str | None = None
    domains: list[str] | None = None
    headers: list[dict[str, str | None]] | None = None
    ranges: list[IPRange] | None = None
    asns: list[int] | None = None
    certificates: list[str] | None = None

    @staticmethod
    def load_cdns() -> list["CDN"]:
        path = files("cdns").joinpath("dist/cdns.json")

        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        return [CDN(
            **{
                **obj,
                "ranges": [IPRange(**ip_range) for ip_range in (obj.get("ranges") or [])] or None
            }
        ) for obj in data]
