import ipaddress
from ipaddress import IPv4Network, IPv6Network, IPv4Address, IPv6Address
from typing import Literal

IPVersion = Literal[4, 6]

IPLike = str | IPv4Address | IPv6Address
IPNetworkLike = str | IPv4Network | IPv6Network


def get_ip_version(
    ip: str | IPv4Network | IPv6Network | IPv4Address | IPv6Address,
) -> IPVersion:
    """
    Returns the IP version of the given input

    :param ip: the IP (range) to check the version of
    :return: the IP version of the given input
    """
    return ipaddress.ip_network(ip, strict=False).version
