from langgraph.graph import StateGraph, START
from system.state import State
from nodes.nodes_aci import aci_supervisor_node, aci_tshooter_forward_node, aci_tshooter_policy_node


aci_graph_builder = StateGraph(State)
aci_graph_builder.add_edge(START, "aci_supervisor")
aci_graph_builder.add_node("aci_supervisor", aci_supervisor_node)
aci_graph_builder.add_node("aci_tshooter_policy", aci_tshooter_policy_node)
aci_graph_builder.add_node("aci_tshooter_forward", aci_tshooter_forward_node)
aci_graph_builder.add_edge("aci_tshooter_policy", "aci_supervisor")
aci_graph_builder.add_edge("aci_tshooter_forward", "aci_supervisor")
aci_graph = aci_graph_builder.compile()
aci_graph.get_graph(xray=1).draw_mermaid_png(output_file_path="img/img_aci_graph.png")
