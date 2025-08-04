import pyshark

cap = pyshark.FileCapture("/app/tests/sample_bgp.pcap", display_filter="bgp")

for pkt in cap:
    if "bgp" not in pkt:
        continue
    print("="*40)
    print("Packet summary:", pkt)
    print("All BGP fields:")
    print(pkt.bgp._all_fields)
    break  # Just show the first BGP packet
