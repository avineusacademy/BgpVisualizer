import os
import pytest

# Import parsing functions from the main application (make sure PYTHONPATH=/app is set)
from parser import parse_cli_bgp_output, parse_bgp_from_pcap, parse_mrt_dump

# Use fixed paths relative to the /app/ root inside Docker
CISCO_DUMP_PATH = "tests/sample_cisco.txt"
PCAP_PATH = "tests/sample_bgp.pcap"
MRT_PATH = "tests/sample_dump.mrt"

def test_parse_cisco_file():
    assert os.path.exists(CISCO_DUMP_PATH), "Cisco sample file not found"
    with open(CISCO_DUMP_PATH) as f:
        entries = parse_cli_bgp_output(f.read())
    assert isinstance(entries, list)
    assert len(entries) > 0
    assert all("prefix" in e for e in entries)
    print(f"Parsed {len(entries)} Cisco routes")

def test_parse_pcap_file():
    assert os.path.exists(PCAP_PATH), "PCAP file not found"
    entries = parse_bgp_from_pcap(PCAP_PATH)
    assert isinstance(entries, list)
    assert len(entries) > 0
    assert all("prefix" in e for e in entries)
    print(f"Parsed {len(entries)} BGP updates from PCAP")

def test_parse_mrt_file():
    assert os.path.exists(MRT_PATH), "MRT file not found"
    entries = parse_mrt_dump(MRT_PATH)
    assert isinstance(entries, list)
    assert len(entries) > 0
    assert all("prefix" in e for e in entries)
    print(f"Parsed {len(entries)} MRT routes")
