from typing import Mapping, Iterable

from pytricia import PyTricia  # ty: ignore[unresolved-import]

from .utils import get_ip_version, IPVersion, IPNetworkLike, IPLike


class IPMapping:
    def __init__(self, ip_version: IPVersion):
        self._tree = PyTricia(32 if ip_version == 4 else 128)

    def __contains__(self, key: IPLike | IPNetworkLike) -> bool:
        return key in self._tree

    def __getitem__(self, key: IPLike | IPNetworkLike) -> set[str] | None:
        return self.get(key)

    def has_key(self, key: IPLike | IPNetworkLike) -> bool:
        return self._tree.has_key(key)

    def get(self, key: IPLike | IPNetworkLike) -> set[str] | None:
        return self._tree.get(key)

    def add(self, prefix: IPNetworkLike, cdn: str) -> None:
        if self._tree.has_key(prefix):
            self._tree[prefix].add(cdn)
        else:
            self._tree[prefix] = {cdn}


def compile_ips(
    ranges: Mapping[str, Iterable[IPNetworkLike]],
) -> Mapping[IPVersion, IPMapping]:
    """
    Compiles a mapping of CDN names to IP ranges into two separate
    IPMapping instances for IPv4 and IPv6.

    :param ranges: the dictionary mapping CDN names to IP ranges
    :return: a mapping of IP version to IPMapping instances
    """
    mappings = {
        4: IPMapping(4),
        6: IPMapping(6),
    }

    for cdn, prefixes in ranges.items():
        for prefix in prefixes:
            mappings[get_ip_version(prefix)].add(prefix, cdn)

    return mappings  # ty: ignore[invalid-return-type]


def match_ips(
    mappings: Mapping[IPVersion, IPMapping],
    ips: Iterable[IPLike] | IPLike,
) -> Mapping[IPLike, set[str]]:
    """
    Matches the given IPs against the CDN IP mappings.

    :param ips: the ips
    :param mappings: the mappings to use for checking IP ownership
    :return: a dictionary mapping IPs to sets of CDNs using this IP.
        If an IP doesn't belong to a CDN, it is not included.
    """
    ips = [ips] if isinstance(ips, IPLike) else ips

    return {  # ty: ignore[invalid-return-type]
        ip: mappings[get_ip_version(ip)].get(ip)
        for ip in ips
        if ip in mappings[get_ip_version(ip)]
    }
