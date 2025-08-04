import os
from parser import parse_cli_bgp_output, parse_bgp_from_pcap, parse_mrt_dump

BASE_DIR = os.path.dirname(__file__)
PCAP_PATH = os.path.join(BASE_DIR, "sample_bgp.pcap")
CISCO_DUMP_PATH = os.path.join(BASE_DIR, "sample_cisco.txt")
MRT_PATH = os.path.join(BASE_DIR, "sample_dump.mrt")

def test_parse_cisco_file():
    assert os.path.exists(CISCO_DUMP_PATH), "Cisco sample file not found"
    with open(CISCO_DUMP_PATH, encoding="utf-8") as f:
        entries = parse_cli_bgp_output(f.read())
    assert isinstance(entries, list)
    assert len(entries) > 0
    assert all("prefix" in e for e in entries)
    print(f"✅ Parsed {len(entries)} Cisco routes")

def test_parse_pcap_file():
    assert os.path.exists(PCAP_PATH), f"PCAP file not found at {PCAP_PATH}"
    with open(PCAP_PATH, "rb") as f:
        entries = parse_bgp_from_pcap(f)
    assert isinstance(entries, list)
    assert len(entries) > 0, "No BGP entries parsed from the PCAP file"
    for e in entries:
        assert isinstance(e['prefix'], str)
        assert isinstance(e['as_path'], list)
    print(f"✅ Parsed {len(entries)} PCAP routes")

def test_parse_mrt_file():
    assert os.path.exists(MRT_PATH), "MRT file not found"
    entries = parse_mrt_dump(MRT_PATH)
    assert isinstance(entries, list)
    assert len(entries) > 0
    print(f"✅ Parsed {len(entries)} MRT routes")
