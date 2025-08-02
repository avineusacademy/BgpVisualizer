from pyvis.network import Network
import matplotlib.pyplot as plt
import networkx as nx

def build_as_path_graph(entries, selected_prefix=None):
    net = Network(height='600px', directed=True)
    for entry in entries:
        if selected_prefix and entry['prefix'] != selected_prefix:
            continue
        path = entry['as_path']
        for i in range(len(path) - 1):
            net.add_node(path[i], label=str(path[i]))
            net.add_node(path[i+1], label=str(path[i+1]))
            net.add_edge(path[i], path[i+1])
    return net

def export_as_graph_image(entries, output_file="as_graph.png"):
    G = nx.DiGraph()
    for entry in entries:
        path = entry['as_path']
        for i in range(len(path) - 1):
            G.add_edge(path[i], path[i + 1])
    plt.figure(figsize=(10, 8))
    nx.draw(G, with_labels=True, node_color='skyblue', node_size=1000, font_size=10, arrows=True)
    plt.savefig(output_file)
