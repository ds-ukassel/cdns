import re
from typing import Mapping, Iterable


def match_headers(
    headers: Mapping[str, str],
    matchers: Iterable[Mapping[str, str | None]],
) -> Mapping[str, str]:
    """
    Matches the given response headers against the CDN header matchers.

    :param headers: the response headers. Keys must be lowercase.
    :param matchers: the CDN header matchers.
    :return: all matching headers from the response headers.
        If this Mapping is empty, no matchers matched the response headers.
    """
    result: dict[str, str] = {}
    for matcher in matchers:
        if not matches(headers, matcher):
            continue
        for key in matcher.keys():
            result[key] = headers[key.lower()]
    return result


def matches(headers: Mapping[str, str], matcher: Mapping[str, str | None]) -> bool:
    """
    Checks if the given response headers match the given CDN header matcher.

    :param headers: the response headers. Keys must be lowercase.
    :param matcher: the CDN header matcher.
    :return: True if the response headers match the CDN header matcher, False otherwise.
    """
    for key, expected_value in matcher.items():
        header_value = headers.get(key.lower())
        if expected_value is None:  # any value is acceptable
            if header_value is None:
                return False
        elif not _value_matches(header_value, expected_value):
            return False
    return True


def _value_matches(header_value: str | None, expected_value: str) -> bool:
    if header_value is None:
        return False
    if "*" in expected_value:
        pattern = header2pattern(expected_value)
        return re.fullmatch(pattern, header_value) is not None
    return header_value == expected_value


def header2pattern(header: str) -> str:
    def replace(match: re.Match) -> str:
        token = match.group(0)
        if token == "*":
            return ".*"
        elif token == "\\*":
            return token
        else:
            return "\\" + token

    return (
        "^"
        + re.sub(r"\\\*|\*|\.|\+|\?|\^|\$|\||\\|\(|\)|\[|\]|\{|\}", replace, header)
        + "$"
    )
