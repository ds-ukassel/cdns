from ipaddress import IPv4Address, IPv4Network, IPv6Address, IPv6Network

from cdns import get_ip_version, compile_ips, match_ips


class TestGetIpVersion:
    def test_returns_ipv4_for_ipv4_address(self):
        assert get_ip_version('192.168.1.1') == 4
        assert get_ip_version(IPv4Address('192.168.1.1')) == 4

    def test_returns_ipv4_for_ipv4_network(self):
        assert get_ip_version('192.168.1.0/24') == 4
        assert get_ip_version(IPv4Network('192.168.1.0/24')) == 4

    def test_returns_ipv6_for_ipv6_address(self):
        assert get_ip_version('2001:db8::1') == 6
        assert get_ip_version(IPv6Address('2001:db8::1')) == 6

    def test_returns_ipv6_for_ipv6_network(self):
        assert get_ip_version('2001:db8::/32') == 6
        assert get_ip_version(IPv6Network('2001:db8::/32')) == 6

    def test_accepts_networks_with_host_bits(self):
        assert get_ip_version('192.168.1.10/24') == 4
        assert get_ip_version('2001:db8::1/32') == 6


class TestCompileIps:
    def test_creates_ipv4_and_ipv6_mappings(self):
        mappings = compile_ips({
            'a': ['192.0.2.0/24', '2001:db8::/32']
        })

        assert mappings[4].has_key('192.0.2.0/24')
        assert mappings[6].has_key('2001:db8::/32')

    def test_compiles_single_ipv4_prefix(self):
        mappings = compile_ips({
            'a': ['192.0.2.0/24']
        })

        assert mappings[4].has_key('192.0.2.0/24')
        assert mappings[4]['192.0.2.0/24'] == {'a'}
        assert mappings[4]['192.0.2.0'] == {'a'}

    def test_compiles_single_ipv6_prefix(self):
        mappings = compile_ips({
            'a': ['2001:db8::/32']
        })

        assert mappings[6].has_key('2001:db8::/32')
        assert mappings[6]['2001:db8::/32'] == {'a'}

    def test_compiles_multiple_prefixes_for_same_cdn(self):
        mappings = compile_ips({
            'a': [
                '192.0.2.0/24',
                '192.0.3.0/24',
                '2001:db8::/32'
            ]
        })

        assert mappings[4]['192.0.2.0/24'] == {'a'}
        assert mappings[4]['192.0.3.0/24'] == {'a'}
        assert mappings[6]['2001:db8::/32'] == {'a'}
        assert mappings[4]['192.0.2.0'] == {'a'}
        assert mappings[4]['192.0.3.0'] == {'a'}
        assert mappings[6]['2001:db8::'] == {'a'}

    def test_compiles_prefixes_for_multiple_cdns(self):
        mappings = compile_ips({
            'a': ['192.0.2.0/24'],
            'b': ['192.0.3.0/24']
        })

        assert mappings[4]['192.0.2.0/24'] == {'a'}
        assert mappings[4]['192.0.3.0/24'] == {'b'}
        assert mappings[4]['192.0.2.0'] == {'a'}
        assert mappings[4]['192.0.3.0'] == {'b'}

    def test_associates_multiple_cdns_with_same_prefix(self):
        mappings = compile_ips({
            'a': ['192.0.2.0/24'],
            'b': ['192.0.2.0/24']
        })

        assert mappings[4]['192.0.2.0/24'] == {'a', 'b'}
        assert mappings[4]['192.0.2.0'] == {'a', 'b'}

    def test_accepts_ipv4_network_objects(self):
        mappings = compile_ips({
            'a': [IPv4Network('192.0.2.0/24')]
        })

        assert mappings[4]['192.0.2.0/24'] == {'a'}
        assert mappings[4]['192.0.2.0'] == {'a'}

    def test_accepts_ipv6_network_objects(self):
        mappings = compile_ips({
            'a': [IPv6Network('2001:db8::/32')]
        })

        assert mappings[6]['2001:db8::/32'] == {'a'}
        assert mappings[6]['2001:db8::'] == {'a'}


class TestMatchIps:
    def test_matches_ipv4_address(self):
        mappings = compile_ips({
            'a': ['192.0.2.0/24']
        })

        result = match_ips(mappings, '192.0.2.1')

        assert result == {
            '192.0.2.1': {'a'}
        }

    def test_matches_ipv6_address(self):
        mappings = compile_ips({
            'a': ['2001:db8::/32']
        })

        result = match_ips(mappings, '2001:db8::1')

        assert result == {
            '2001:db8::1': {'a'}
        }

    def test_matches_multiple_ipv4_addresses(self):
        mappings = compile_ips({
            'a': ['192.0.2.0/24']
        })

        result = match_ips(mappings, [
            '192.0.2.1',
            '192.0.2.2'
        ])

        assert result == {
            '192.0.2.1': {'a'},
            '192.0.2.2': {'a'}
        }

    def test_matches_multiple_ip_versions(self):
        mappings = compile_ips({
            'a': [
                '192.0.2.0/24',
                '2001:db8::/32'
            ]
        })

        result = match_ips(mappings, [
            '192.0.2.1',
            '2001:db8::1'
        ])

        assert result == {
            '192.0.2.1': {'a'},
            '2001:db8::1': {'a'}
        }

    def test_matches_ipv4_address_objects(self):
        mappings = compile_ips({
            'a': ['192.0.2.0/24']
        })

        ip = IPv4Address('192.0.2.1')
        result = match_ips(mappings, ip)

        assert result == {
            ip: {'a'}
        }

    def test_matches_ipv6_address_objects(self):
        mappings = compile_ips({
            'a': ['2001:db8::/32']
        })

        ip = IPv6Address('2001:db8::1')
        result = match_ips(mappings, ip)

        assert result == {
            ip: {'a'}
        }

    def test_does_not_match_addresses_outside_prefixes(self):
        mappings = compile_ips({
            'a': ['192.0.2.0/24']
        })

        result = match_ips(mappings, '192.0.3.1')

        assert result == {}

    def test_does_not_match_addresses_from_unconfigured_ip_version(self):
        mappings = compile_ips({
            'a': ['192.0.2.0/24']
        })

        result = match_ips(mappings, '2001:db8::1')

        assert result == {}

    def test_matches_addresses_in_overlapping_prefixes(self):
        mappings = compile_ips({
            'a': ['192.0.0.0/16'],
            'b': ['192.0.2.0/24']
        })

        result = match_ips(mappings, '192.0.2.1')

        assert result == {
            '192.0.2.1': {'b'}
        }

    def test_returns_empty_dict_for_empty_ip_list(self):
        mappings = compile_ips({
            'a': ['192.0.2.0/24']
        })

        assert match_ips(mappings, []) == {}

    def test_returns_empty_dict_for_unmatched_addresses(self):
        mappings = compile_ips({
            'a': ['192.0.2.0/24']
        })

        result = match_ips(mappings, [
            '192.0.3.1',
            '192.0.4.1'
        ])

        assert result == {}
