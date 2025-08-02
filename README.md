# BGP Route Table Visualizer

This package includes:
- Streamlit app with CLI, PCAP, MRT (`bgpdump`) support
- Filters: prefix, origin AS, MED/local-pref ranges
- AS-path graph exportable as PNG
- Route comparison tool

## Quick Start

```bash
docker-compose build
docker-compose up -d

## Then browse to http://localhost:8501.

#Test only
docker-compose up bgp-tests

#Start App only
docker-compose up -d bgp-visualizer