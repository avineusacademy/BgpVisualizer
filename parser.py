import os
import re
import tempfile
import pyshark
import subprocess

def parse_cli_bgp_output(raw_text):
    """
    Parses BGP output from a CLI command (like `show ip bgp`) and returns route entries.
    Expected columns: Network, Next Hop, Metric, LocPrf, Weight, Path
    """
    entries = []
    lines = raw_text.strip().splitlines()

    for line in lines:
        line = line.strip()
        # Skip header or empty lines
        if not line or line.startswith("Network"):
            continue

        # Remove leading BGP status indicators such as "*", ">", "i", "s"
        # This can be multiple chars at start, so remove all at start
        while line and line[0] in "*>i s":
            line = line[1:].strip()

        parts = line.split()
        if len(parts) < 6:
            # Not enough fields, skip line
            continue

        try:
            prefix = parts[0]
            next_hop = parts[1]
            metric = int(parts[2])
            local_pref = int(parts[3])
            weight = int(parts[4])
            # The rest is the AS path + possibly a trailing 'i' or 'e'
            as_path_parts = parts[5:]

            # Remove trailing BGP path attribute like 'i', 'e', 's' if present
            if as_path_parts and as_path_parts[-1] in ('i', 'e', 's'):
                as_path_parts = as_path_parts[:-1]

            # Extract only numeric ASNs from AS path parts
            as_path = [int(asn) for asn in as_path_parts if asn.isdigit()]

            entry = {
                "prefix": prefix,
                "next_hop": next_hop,
                "med": metric,
                "local_pref": local_pref,
                "weight": weight,
                "as_path": as_path
            }
            entries.append(entry)
        except Exception as e:
            print(f"Failed to parse line: {line}. Error: {e}")
            continue

    return entries

def parse_bgp_from_pcap(file_input):
    """
    Accepts a PCAP file path or file-like object (e.g., Streamlit upload).
    Parses BGP entries using pyshark.
    """
    entries = []

    # Handle both file paths and uploaded files
    if isinstance(file_input, (str, bytes, os.PathLike)):
        file_path = file_input
    else:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pcap") as tmp:
            tmp.write(file_input.read())
            tmp.flush()
            file_path = tmp.name

    try:
        cap = pyshark.FileCapture(file_path, display_filter="bgp", keep_packets=False)
        for packet in cap:
            try:
                bgp_layer = packet['bgp']
                prefix = getattr(bgp_layer, 'nlri_prefix', "")
                next_hop = getattr(bgp_layer, 'next_hop', "")
                as_path_raw = getattr(bgp_layer, 'as_path', "")
                as_path = [int(asn) for asn in as_path_raw.split() if asn.isdigit()]
                entries.append({
                    "prefix": prefix,
                    "next_hop": next_hop,
                    "as_path": as_path,
                    "local_pref": 100,
                    "med": 0,
                    "communities": [],
                })
            except Exception as e:
                print(f"⚠️ Error parsing BGP packet: {e}")
        cap.close()
    finally:
        if not isinstance(file_input, (str, bytes, os.PathLike)):
            os.remove(file_path)

    return entries


def parse_mrt_dump(file_path):
    """
    Parses an MRT dump file using `bgpdump` tool.
    You must have bgpdump installed and accessible in PATH.
    """
    entries = []
    try:
        output = subprocess.check_output(["bgpdump", "-m", file_path], text=True)
    except Exception as e:
        print(f"Error running bgpdump: {e}")
        return []

    for line in output.strip().splitlines():
        if not line.startswith("BGP4MP") or "|A|" not in line:
            continue
        parts = line.split("|")
        try:
            prefix = parts[5]
            as_path = [int(asn) for asn in parts[6].split() if asn.isdigit()]
            next_hop = parts[8] if len(parts) > 8 else ""
            entries.append({
                "prefix": prefix,
                "next_hop": next_hop,
                "as_path": as_path,
                "local_pref": 100,
                "med": 0,
                "communities": [],
            })
        except Exception as e:
            print(f"⚠️ Error parsing MRT line: {e}")
            continue

    return entries
