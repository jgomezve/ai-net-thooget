from langgraph.graph import StateGraph, START, END
from system.state import State
from nodes.nodes_nxos import nexus_tshooter_node

nxos_graph_builder = StateGraph(State)
nxos_graph_builder.add_edge(START, "nexus_tshooter")
nxos_graph_builder.add_node("nexus_tshooter", nexus_tshooter_node)
nxos_graph_builder.add_edge("nexus_tshooter", END)
nxos_graph = nxos_graph_builder.compile()
nxos_graph.get_graph(xray=1).draw_mermaid_png(output_file_path="img/img_nxos_graph.png")
