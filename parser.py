import subprocess
import re
from scapy.all import rdpcap
from scapy.layers.inet import TCP
from scapy.contrib.bgp import BGPUpdate

def parse_cli_bgp_output(raw_text):
    entries = []
    for line in raw_text.strip().split('\n'):
        if re.match(r'^\*|^>', line.strip()):
            parts = re.split(r'\s+', line.strip())
            try:
                prefix = parts[1]
                next_hop = parts[2]
                as_path = [int(asn) for asn in parts[5:-4] if asn.isdigit()]
                local_pref = int(parts[-4])
                med = int(parts[-3])
                communities = parts[-1].split(',') if parts[-1] != '-' else []
                entries.append({
                    'prefix': prefix,
                    'next_hop': next_hop,
                    'as_path': as_path,
                    'local_pref': local_pref,
                    'med': med,
                    'communities': communities
                })
            except Exception:
                continue
    return entries

def parse_bgp_from_pcap(file):
    packets = rdpcap(file)
    entries = []
    for pkt in packets:
        if BGPUpdate in pkt:
            bgp = pkt[BGPUpdate]
            for attr in bgp.path_attr:
                if hasattr(attr, 'prefixes'):
                    prefix_list = attr.prefixes
                else:
                    continue
                as_path = []
                next_hop = '0.0.0.0'
                local_pref = 100
                med = 0
                for pa in bgp.path_attr:
                    if pa.type == 3:  # Next Hop
                        next_hop = pa.value
                    elif pa.type == 5:  # AS Path
                        as_path = [segment.AS for segment in pa.segments[0].segment]
                    elif pa.type == 4:  # MED
                        med = pa.value
                    elif pa.type == 6:  # Local Pref
                        local_pref = pa.value
                for p in prefix_list:
                    entries.append({
                        'prefix': p,
                        'next_hop': next_hop,
                        'as_path': as_path,
                        'local_pref': local_pref,
                        'med': med,
                        'communities': []
                    })
    return entries

def parse_mrt_dump(mrt_file_path):
    out = subprocess.run(['bgpdump', '-m', mrt_file_path],
                         capture_output=True, text=True)
    txt = out.stdout
    entries = []
    for line in txt.strip().split('\n'):
        parts = line.split('|')
        if len(parts) > 10 and parts[2] == 'B':
            prefix = parts[5]
            as_path = [int(x) for x in parts[6].split()]
            local_pref = int(parts[10]) if parts[10].isdigit() else 0
            med = int(parts[11]) if parts[11].isdigit() else 0
            communities = parts[12].split() if len(parts) >= 13 else []
            entries.append({
                'prefix': prefix,
                'as_path': as_path,
                'local_pref': local_pref,
                'med': med,
                'communities': communities,
                'next_hop': parts[8]
            })
    return entries
