from pyvis.network import Network
import matplotlib.pyplot as plt
import networkx as nx
import streamlit as st  # For debug output in Streamlit

def build_as_path_graph(entries, selected_prefix=None):
    net = Network(height='600px', directed=True)
    added_edges = 0
    added_nodes = 0

    st.write(f"Total entries received: {len(entries)}")

    for idx, entry in enumerate(entries):
        prefix = entry.get('prefix')
        path = entry.get('as_path', [])

        st.write(f"Entry {idx}: prefix={prefix}, as_path={path}")

        if selected_prefix and prefix != selected_prefix:
            st.write(f"Skipping entry {idx} due to prefix filter mismatch")
            continue

        if not path:
            st.write(f"Skipping entry {idx} due to empty AS path")
            continue

        if len(path) == 1:
            # Add isolated node for single-AS path
            net.add_node(path[0], label=str(path[0]))
            added_nodes += 1
            st.write(f"Added isolated node for entry {idx} with single AS {path[0]}")
            continue

        # For longer paths, add edges as usual
        for i in range(len(path) - 1):
            src = path[i]
            dst = path[i + 1]
            net.add_node(src, label=str(src))
            net.add_node(dst, label=str(dst))
            net.add_edge(src, dst)
            added_edges += 1

    st.write(f"Added {added_edges} edges and {added_nodes} isolated nodes to the graph.")
    if added_edges + added_nodes == 0:
        st.warning("No edges or nodes added. Check your data or filtering criteria.")
    return net


def export_as_graph_image(entries, output_file="as_graph.png"):
    G = nx.DiGraph()
    for idx, entry in enumerate(entries):
        path = entry.get('as_path', [])
        if not path:
            st.write(f"Skipping entry {idx} in export due to empty AS path")
            continue

        if len(path) == 1:
            # Add isolated node for single AS
            G.add_node(path[0])
            continue

        for i in range(len(path) - 1):
            G.add_edge(path[i], path[i + 1])

    if G.number_of_edges() == 0 and G.number_of_nodes() == 0:
        st.warning("No edges or nodes found to export as image.")
        return

    plt.figure(figsize=(10, 8))
    nx.draw(
        G,
        with_labels=True,
        node_color='skyblue',
        node_size=1000,
        font_size=10,
        arrows=True
    )
    plt.savefig(output_file)
    plt.close()
