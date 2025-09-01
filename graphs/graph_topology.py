from langgraph.graph import StateGraph, START
from system.state import State
from nodes.nodes_topology import topology_supervisor_node, ip_locator_node, path_discoverer_node


topology_builder = StateGraph(State)
topology_builder.add_edge(START, "topology_supervisor")
topology_builder.add_node("topology_supervisor", topology_supervisor_node)
topology_builder.add_node("path_discoverer", path_discoverer_node)
topology_builder.add_node("ip_locator", ip_locator_node)
topology_builder.add_edge("path_discoverer", "topology_supervisor")
topology_builder.add_edge("ip_locator", "topology_supervisor")
topology_graph = topology_builder.compile()
topology_graph.get_graph(xray=1).draw_mermaid_png(output_file_path="img/img_topo_graph.png")
