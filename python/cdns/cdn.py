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
        with path.open("r") as file:
            return json.loads(file.read())


@dataclass
class CDN:
    name: str
    domains: list[str]
    headers: list[dict[str, str | None]]
    ranges: list[IPRange]
    asns: list[int]
    certificates: list[str]

    @staticmethod
    def load_cdns() -> list[CDN]:
        path = files("cdns").joinpath("dist/cdns.json")
        with path.open("r") as file:
            return [CDN(**obj) for obj in json.loads(file.read())]
