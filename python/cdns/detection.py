import itertools
from dataclasses import dataclass
from ipaddress import IPv4Address, IPv6Address
from re import Pattern

from pytricia import PyTricia

from cdns import CDN, IPVersion, compile_ips, IPRange, match_ips, compile_domain_mapping, match_headers

@dataclass
class DetectionInput:
    asn: int | None = None
    ips: str | IPv4Address | IPv6Address | list[str | IPv4Address | IPv6Address] | None = None
    cnames: list[str] | None = None
    headers: dict[str, str] | None = None
    certificate: str | None = None

def match_cdns(
    detection_input: DetectionInput | dict[str, int | str | IPv4Address | IPv6Address | list[str | IPv4Address | IPv6Address]],
    cdns: list[CDN] | None = None,
    ip_mappings: dict[IPVersion, PyTricia] | None = None,
    cname_mapping: dict[Pattern, CDN] | None = None
) -> dict[str, list[str]]:

    if isinstance(detection_input, dict):
        detection_input = DetectionInput(**detection_input)

    result = {}

    cdns = cdns or CDN.load_cdns()

    if detection_input.asn:
        result["asn"] = list(sorted({cdn.name for cdn in cdns if cdn.asns and detection_input.asn in cdn.asns}))

    if detection_input.ips:
        ip_mappings = ip_mappings or compile_ips(IPRange.load_ranges())
        result["ips"] = list(sorted(itertools.chain(*match_ips(ip_mappings, detection_input.ips).values())))

    if detection_input.cnames:
        cname_mapping = cname_mapping or compile_domain_mapping(cdns)
        result["cnames"] = list(sorted({cdn.name for pattern, cdn in cname_mapping.items() if any(pattern.match(cname) for cname in detection_input.cnames)}))

    if detection_input.headers:
        result["headers"] = list(sorted({cdn.name for cdn in cdns if cdn.headers and match_headers(detection_input.headers, cdn.headers)}))

    if detection_input.certificate:
        result["certificates"] = list(sorted({cdn.name for cdn in cdns if any(keyword.lower() in detection_input.certificate.lower() for keyword in (cdn.certificates or []) + [cdn.name])}))

    return {cdn: [method for method, cdns in result.items() if cdn in cdns] for cdn in set().union(*result.values())}
