from langgraph.graph import END
from dotenv import load_dotenv
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langgraph.types import Command
from system.state import State
from utils.agent_logger import logger
from system.prompts import topology_supervisor_prompt, path_discoverer_agent_prompt, ip_locator_agent_prompt
from system.outputs import TopologyRouter, PathDiscovererResponse, IpLocationResponse
from tools.tools_topology import get_areas, get_node_neighbors
from tools.tools_aci import get_endpoint_location
from tools.tools_nxos import execute_show_command
from typing import Literal
from system.models import llm


load_dotenv()


def topology_supervisor_node(state: State) -> Command[Literal["path_discoverer", "ip_locator", END]]:

    logger.info(f"[topology_supervisor] Analizing message:\n\t {HumanMessage(state['instructions_root'])}")
    # Subgraph doesn't need to see the whole chain of messages in parent graph
    messages = [SystemMessage(topology_supervisor_prompt)] + [HumanMessage(state['instructions_root'])] + state.get("messages_topology", [])
    response = llm.with_structured_output(TopologyRouter).invoke(messages)
    logger.info(f"[topology_supervisor] {response}")
    goto = response.next

    # Upstream
    if goto == "FINISH":
        return Command(
            goto=END,
            update={
                "messages": [AIMessage(f"Message from the topology_validator Agent: '{response.answer}'")]}
        )

    # Downstream
    return Command(
        goto=goto,
        update={
            "messages_topology": [HumanMessage(response.instructions)]}
    )


path_discoverer_agent = create_react_agent(
    llm,
    [get_node_neighbors],
    prompt=path_discoverer_agent_prompt,
    response_format=PathDiscovererResponse
)


def path_discoverer_node(state: State) -> Command:
    logger.info(f"[path_discoverer] Analizing instructions:\n\t {state['messages_topology']}")
    result = path_discoverer_agent.invoke({'messages': state['messages_topology']})
    conclusion = AIMessage(f"Message from the path_discoverer Agent: 'The path is {result['structured_response'].hops}. Addition_information: {result['structured_response'].intermediate_hops}. Neighbors {result['structured_response'].neighbors}.'")
    logger.info(f"[path_discoverer]\n\tThe path is {conclusion} ")
    return Command(
        goto="topology_supervisor",
        update={
            "messages_topology": [conclusion]
        }
    )


ip_locator_agent = create_react_agent(
    llm,
    [get_endpoint_location, execute_show_command, get_areas],
    prompt=ip_locator_agent_prompt,
    response_format=IpLocationResponse
)


def ip_locator_node(state: State) -> Command:
    logger.info(f"[ip_locator] Analizing instructions:\n\t {state['messages_topology']}")
    result = ip_locator_agent.invoke({'messages': state['messages_topology']})

    locations = ""
    for location in result['structured_response'].locations:
        if "unknown" in location.area.lower() or "unknown" in location.node.lower():
            locations += f"IP {location.ip} does not exist in the network. No further action can be taken.\n"
        else:
            locations += f"IP {location.ip} is in Area {location.area}, Node {location.node}\n of type {location.node_type}. Additional context of this endpoint {location.metadata}\n"
    if locations == "":
        locations = "No IPs were found in the network. No further action can be taken.\n"
    conclusion = AIMessage(f"Message from ip_locator Agent: '{locations.rstrip()}'")
    logger.info(f"[ip_locator]\n\t {conclusion}")

    return Command(
        goto="topology_supervisor",
        update={
            "messages_topology": [conclusion]
        }
    )
