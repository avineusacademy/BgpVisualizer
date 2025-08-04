import streamlit as st
import pandas as pd
import os
import tempfile

from parser import parse_cli_bgp_output, parse_bgp_from_pcap
from graph_utils import build_as_path_graph, export_as_graph_image
from compare import compare_route_tables

st.title("📡 BGP Route Table Visualizer")

tab1, tab2 = st.tabs(["📥 Upload & Visualize", "📊 Compare Two Tables"])

# === TAB 1: Upload & Visualize ===
with tab1:
    uploaded_file = st.file_uploader("Upload BGP Dump (Text or PCAP)", type=["txt", "pcap", "cap"])

    if uploaded_file:
        # Parse file
        if uploaded_file.name.endswith((".pcap", ".cap")):
            parsed_entries = parse_bgp_from_pcap(uploaded_file)
        else:
            raw_text = uploaded_file.read().decode("utf-8")
            parsed_entries = parse_cli_bgp_output(raw_text)

        st.success(f"Parsed {len(parsed_entries)} routes.")

        # Debug output: show AS paths
        for i, entry in enumerate(parsed_entries):
            st.text(f"Entry {i}: Prefix = {entry['prefix']}, AS Path = {entry['as_path']}")

        # Filtering options
        prefix = st.text_input("🔍 Prefix filter")
        origin_as = st.text_input("Origin AS filter")
        med_range = st.slider("MED range", 0, 1000, (0, 1000))
        local_pref_range = st.slider("Local Pref range", 0, 500, (0, 500))

        filtered = [
            e for e in parsed_entries if
            (not prefix or e['prefix'].startswith(prefix)) and
            (not origin_as or (e['as_path'] and str(e['as_path'][-1]) == origin_as)) and
            (med_range[0] <= e.get('med', 0) <= med_range[1]) and
            (local_pref_range[0] <= e.get('local_pref', 0) <= local_pref_range[1])
        ]

        st.write("🧾 Filtered Entries:")
        st.dataframe(pd.DataFrame(filtered))

        # === GRAPH VISUALIZATION ===
        if filtered:
            st.subheader("🧭 AS Path Visualization")
            graph = build_as_path_graph(filtered)

            tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.html')
            graph.save_graph(tmp_file.name)

            file_size = os.path.getsize(tmp_file.name)
            st.write(f"Graph HTML file size: {file_size} bytes")

            if file_size == 0:
                st.error("Graph HTML file is empty. Unable to display graph.")
            else:
                with open(tmp_file.name, 'r', encoding='utf-8') as f:
                    st.components.v1.html(f.read(), height=600, scrolling=True)

            if st.button("🖼️ Export AS Graph to PNG"):
                export_as_graph_image(filtered)
                with open("as_graph.png", "rb") as f:
                    st.download_button("Download Graph Image", f, "as_graph.png")
        else:
            st.warning("No filtered entries to visualize.")

# === TAB 2: Compare ===
with tab2:
    st.subheader("📊 Compare Two Route Tables")
    col1, col2 = st.columns(2)

    with col1:
        file1 = st.file_uploader("Upload First File", type=["txt", "pcap"], key="file1")
    with col2:
        file2 = st.file_uploader("Upload Second File", type=["txt", "pcap"], key="file2")

    if file1 and file2:
        def parse(file):
            if file.name.endswith(".pcap"):
                return parse_bgp_from_pcap(file)
            else:
                return parse_cli_bgp_output(file.read().decode())

        table1 = parse(file1)
        table2 = parse(file2)

        diff = compare_route_tables(table1, table2)

        st.write("🟦 Only in File 1:", diff['only_in_file1'])
        st.write("🟥 Only in File 2:", diff['only_in_file2'])
