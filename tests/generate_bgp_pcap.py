from scapy.all import Ether, IP, TCP, raw, wrpcap
from scapy.contrib.bgp import BGPHeader, BGPUpdate, BGPPathAttr
import ipaddress

def build_path_attr(type_code, value_bytes):
    attr = BGPPathAttr()
    attr.flags = 0x40  # well-known, transitive
    attr.type_code = type_code
    attr.value = value_bytes
    return attr

def build_origin_attr():
    return build_path_attr(1, b"\x00")

def build_med_attr(med_value):
    return build_path_attr(4, med_value.to_bytes(4, byteorder='big'))

def build_local_pref_attr(local_pref_value):
    return build_path_attr(5, local_pref_value.to_bytes(4, byteorder='big'))

def build_community_attr(communities):
    value_bytes = b"".join(c.to_bytes(4, byteorder='big') for c in communities)
    return build_path_attr(8, value_bytes)

def build_as_path_attr(as_path):
    segment_type = 2  # AS_SEQUENCE
    segment_len = len(as_path)
    asn_bytes = b"".join(asn.to_bytes(4, byteorder='big') for asn in as_path)
    segment_bytes = bytes([segment_type, segment_len]) + asn_bytes
    return build_path_attr(2, segment_bytes)

def build_nlri(prefix):
    network = ipaddress.IPv4Network(prefix)
    prefix_len = network.prefixlen
    net_bytes = network.network_address.packed
    num_bytes = (prefix_len + 7) // 8
    return bytes([prefix_len]) + net_bytes[:num_bytes]

routes = [
    ("20.0.0.0/24", [5001, 5002, 5003]),
    ("20.0.1.0/24", [5001, 5002, 5004]),
    ("20.0.2.0/24", [5005, 5006, 5007]),
    ("20.0.3.0/24", [5005, 5008, 5009]),
    ("20.0.4.0/24", [5100]),
    ("20.0.5.0/24", []),
]

output_pcap = "sample_bgp.pcap"
pkts = []

src_ip = "122.0.2.10"
dst_ip = "122.0.2.1"

for prefix, as_path in routes:
    nlri = build_nlri(prefix)

    path_attrs = [
        build_origin_attr(),
        build_med_attr(100),
        build_local_pref_attr(100),
        build_community_attr([65536]),
    ]

    if as_path:
        path_attrs.append(build_as_path_attr(as_path))

    bgp_update = BGPUpdate(
        withdrawn_routes_len=0,
        path_attr=path_attrs,
        nlri=[nlri]
    )

    pkt = (
        Ether() /
        IP(src=src_ip, dst=dst_ip) /
        TCP(sport=179, dport=179, seq=100, ack=1, flags="PA") /
        BGPHeader(type=2, len=19 + len(raw(bgp_update))) /
        bgp_update
    )

    pkts.append(pkt)

wrpcap(output_pcap, pkts)
print(f"✅ PCAP file written to: {output_pcap}")
