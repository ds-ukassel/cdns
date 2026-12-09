import ipaddress
from ipaddress import IPv4Network, IPv6Network, IPv4Address, IPv6Address

from pytricia import PyTricia
from typing_extensions import Literal

IPVersion = Literal[4, 6]


def get_ip_version(ip: str | IPv4Network | IPv6Network | IPv4Address | IPv6Address) -> IPVersion:
    """
    Returns the IP version of the given input

    :param ip: the IP (range) to check the version of
    :return: the IP version of the given input
    """
    return ipaddress.ip_network(ip, strict=False).version


def compile_ips(ranges: dict[str, list[str | IPv4Network | IPv6Network]]) -> dict[IPVersion, PyTricia]:
    """
    Compiles a mapping of CDN names to IP ranges into two separate PyTricia trees for IPv4 and IPv6

    :param ranges: the dictionary mapping CDN names to IP ranges
    :return: a mapping of IP version to PyTricia tress containing a mapping for the given version
    """
    mappings = {
        4: PyTricia(32),
        6: PyTricia(128)
    }

    for cdn, prefixes in ranges.items():
        for prefix in prefixes:
            mapping = mappings[get_ip_version(prefix)]
            if mapping.has_key(prefix):
                mapping[prefix].add(cdn)
            else:
                mapping[prefix] = {cdn}

    return mappings


def match_ips(mappings: dict[IPVersion, PyTricia], ips: list[str | IPv4Address | IPv6Address] | str | IPv4Address | IPv6Address) -> dict[str | IPv4Address | IPv6Address, set[str]]:
    """
    Matches the given IPs against the CDN IP mappings.

    :param ips: the ips
    :param mappings: the mappings to use for checking IP 'ownership'
    :return: a dictionary mapping IPs to sets of CDNs using this IP.
        If an IP doesn't belong to a CDN, it is not included in the dictionary.
    """
    ips = ips if isinstance(ips, list) else [ips]
    return {ip: mappings[get_ip_version(ip)].get(ip) for ip in ips if ip in mappings[get_ip_version(ip)]}
