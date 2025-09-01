from graphs.graph_topology import topology_graph
from graphs.graph_aci import aci_graph
from graphs.graph_nxos import nxos_graph
from system.state import State
from langgraph.graph import START, StateGraph
from system.models import llm
from utils.agent_logger import logger
from langgraph.types import Command
from langchain_core.messages import AIMessage, SystemMessage
from system.outputs import NetValidatorRouter
from langgraph.graph import END
from system.prompts import net_validator_prompt
from typing import Literal


def network_validator_node(state: State) -> Command[Literal["topology_validator", "aci_validator", "nexus_standalone_validator", END]]:

    logger.info(f"[network_validator_node] Analizing messages:\n\t {state['messages']}")
    messages = [SystemMessage(net_validator_prompt)] + state.get("messages", [])
    response = llm.with_structured_output(NetValidatorRouter).invoke(messages)
    logger.info(f"[network_validator_node] {response}")
    goto = response.next

    if goto == "FINISH":
        return Command(
            goto=END,
            update={
                "instructions_root": f"{response.instructions}",
                "messages": [AIMessage(response.answer)]
            }
        )

    return Command(
        goto=goto,
        update={
            "next": goto,
            "instructions_root": f"{response.instructions}"
        }
    )


validator_builder = StateGraph(State)
validator_builder.add_edge(START, "network_validator")
validator_builder.add_node("network_validator", network_validator_node)
validator_builder.add_node("topology_validator", topology_graph)
validator_builder.add_node("aci_validator", aci_graph)
validator_builder.add_node("nexus_standalone_validator", nxos_graph)
validator_builder.add_edge("topology_validator", "network_validator")
validator_builder.add_edge("aci_validator", "network_validator")
validator_builder.add_edge("nexus_standalone_validator", "network_validator")
validator_graph = validator_builder.compile()
validator_graph.get_graph(xray=1).draw_mermaid_png(output_file_path="img/img_net_val_graph.png")
