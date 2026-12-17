from collections import defaultdict
from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass
from functools import cache
from itertools import chain
from re import Pattern
from typing import Any

from pytricia import PyTricia

from .headers import match_headers
from .cdn import IPRange, CDN
from .ips import compile_ips, match_ips
from .domains import compile_domain_mapping
from .utils import IPVersion, IPLike


@dataclass
class DetectionInput:
    asn: int | None = None
    ips: IPLike | Iterable[IPLike] | None = None
    cnames: Iterable[str] | None = None
    headers: Mapping[str, str] | None = None
    certificate: str | None = None


@cache
def _default_ip_mappings() -> Mapping[IPVersion, PyTricia]:
    return compile_ips(IPRange.load_ranges())


@cache
def _default_cname_mapping() -> Mapping[str, Pattern]:
    return compile_domain_mapping(CDN.load_cdns())


def match_cdns(
    detection_input: DetectionInput | Mapping[str, Any],
    cdns: Collection[CDN] | None = None,
    ip_mapping: Mapping[IPVersion, PyTricia] | None = None,
    cname_mapping: Mapping[str, Pattern] | None = None,
) -> dict[str, list[str]]:
    data = (
        detection_input
        if isinstance(detection_input, DetectionInput)
        else DetectionInput(**detection_input)
    )

    if cname_mapping is None:
        cname_mapping = (
            _default_cname_mapping() if cdns is None else compile_domain_mapping(cdns)
        )
    if cdns is None:
        cdns = CDN.load_cdns()
    if ip_mapping is None:
        ip_mapping = _default_ip_mappings()

    matches: dict[str, list[str]] = defaultdict(list)

    def record(method: str, names: Iterable[str]) -> None:
        for name in set(names):
            matches[name].append(method)

    if data.asn is not None:
        record("asn", (c.name for c in cdns if data.asn in (c.asns or ())))

    if data.ips:
        record("ips", chain.from_iterable(match_ips(ip_mapping, data.ips).values()))

    if data.cnames:
        cnames = tuple(data.cnames)
        record(
            "cnames",
            (
                name
                for name, pattern in cname_mapping.items()
                if any(pattern.match(cname) for cname in cnames)
            ),
        )

    if data.headers:
        headers = {key.lower(): value for key, value in data.headers.items()}
        record(
            "headers",
            (c.name for c in cdns if c.headers and match_headers(headers, c.headers)),
        )

    if data.certificate:
        certificate = data.certificate.lower()
        record(
            "certificates",
            (
                c.name
                for c in cdns
                if any(
                    keyword.lower() in certificate
                    for keyword in (c.name, *(c.certificates or ()))
                )
            ),
        )

    return dict(sorted(matches.items()))
