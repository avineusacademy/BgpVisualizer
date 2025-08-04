# BGP Route Table Visualizer

This package includes:
- Streamlit app with CLI, PCAP, MRT (`bgpdump`) support
- Filters: prefix, origin AS, MED/local-pref ranges
- AS-path graph exportable as PNG
- Route comparison tool

## Quick Start
# To get bgpdump
wsl --install
sudo apt update
sudo apt install bgpdump

#To run
bgpdump -m /mnt/c/path/to/your/sample_mrt.mrt


#To check fields in bgp type

tshark -r /app/tests/sample_bgp.pcap -Y bgp -T fields -e bgp.type

To generate bgp pcap
python3.12.exe .\generate_bgp_pcap.py

```bash
docker-compose build
docker-compose up -d

## Then browse to http://localhost:8501.

#Test only
docker-compose up bgp-tests

#Start App only
docker-compose up -d bgp-visualizer