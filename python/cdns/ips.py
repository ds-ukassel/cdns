from ipaddress import IPv4Network, IPv6Network, IPv4Address, IPv6Address
from typing import Mapping, Iterable

from pytricia import PyTricia

from cdns.utils import get_ip_version, IPVersion

IPLike = str | IPv4Address | IPv6Address
IPNetworkLike = str | IPv4Network | IPv6Network

def compile_ips(ranges: Mapping[str, Iterable[IPNetworkLike]]) -> Mapping[IPVersion, PyTricia]:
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


def match_ips(
    mappings: Mapping[IPVersion, PyTricia],
    ips: Iterable[IPLike] | IPLike
) -> Mapping[IPLike, set[str]]:
    """
    Matches the given IPs against the CDN IP mappings.

    :param ips: the ips
    :param mappings: the mappings to use for checking IP 'ownership'
    :return: a dictionary mapping IPs to sets of CDNs using this IP.
        If an IP doesn't belong to a CDN, it is not included in the dictionary.
    """
    ips = [ips] if isinstance(ips, IPLike) else [ips]
    return {ip: mappings[get_ip_version(ip)].get(ip) for ip in ips if ip in mappings[get_ip_version(ip)]}
