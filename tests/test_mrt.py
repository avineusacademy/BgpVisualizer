# test_mrt_parser.py
from parser import parse_mrt_dump

entries = parse_mrt_dump("tests/sample_dump.mrt")
print(f"Parsed {len(entries)} entries")
for e in entries[:5]:
    print(e)
