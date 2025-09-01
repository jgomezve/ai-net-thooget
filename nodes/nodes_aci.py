from langgraph.graph import END
from langgraph.types import Command
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from dotenv import load_dotenv
from utils.agent_logger import logger
from system.prompts import aci_supervisor_prompt, aci_tshooter_policy_prompt, aci_tshooter_forward_agent_prompt
from tools.tools_aci import get_endpoint_location, get_epg_contract_information, get_external_epg_subnets, get_ext_epg_contract_information, get_aci_advertised_subnets, get_aci_routes
from tools.tools_db import aci_connectivity_tshoot
from system.outputs import AciRouter, TshooterResponse
from typing import Literal
from system.state import State
from system.models import llm


load_dotenv()


def aci_supervisor_node(state: State) -> Command[Literal["aci_tshooter_policy", "aci_tshooter_forward", END]]:

    logger.info(f"[aci_supervisor] Analizing message:\n\t {state['instructions_root']}")
    # Subgraph doesn't need to see the whole chain of messages in parent graph
    # HumanMessage the last. Also it should be the originnal question to the graph

    messages = [SystemMessage(aci_supervisor_prompt)] + [HumanMessage(state['instructions_root'])] + state.get('messages_aci', [])
    response = llm.with_structured_output(AciRouter).invoke(messages)
    logger.info(f"[aci_supervisor] {response}")
    goto = response.next

    if goto == "FINISH":
        return Command(
            goto=END,
            update={
                "messages": [AIMessage(f"Message from the aci_validator Agent: '{response.answer}'")]
            }
        )
    return Command(
        goto=goto,
        update={
            "messages_aci": [HumanMessage(response.instructions)]
        }
    )


aci_tshooter_policy_agent = create_react_agent(
    llm,
    [get_endpoint_location, get_epg_contract_information, get_external_epg_subnets, get_ext_epg_contract_information],
    prompt=aci_tshooter_policy_prompt,
    response_format=TshooterResponse
)


def aci_tshooter_policy_node(state: State,) -> Command:
    logger.info(f"[aci_tshooter_policy] Analizing instructions:\n\t {state['messages_aci']}")
    result = aci_tshooter_policy_agent.invoke({'messages': state['messages_aci']})
    conclusion = AIMessage(f"Message from the aci_tshooter_policy Agent: '{result['structured_response'].summary}'")
    logger.info(f"[aci_tshooter_policy]\n\tSummary: {result['structured_response'].summary}\n\tMetadata: {result['structured_response'].metadata}")
    return Command(
        goto="aci_supervisor",
        update={
            "messages_aci": conclusion
        }
    )


aci_tshooter_forward_agent = create_react_agent(
    llm,
    [get_endpoint_location, get_aci_advertised_subnets, aci_connectivity_tshoot, get_aci_routes],
    prompt=aci_tshooter_forward_agent_prompt,
    response_format=TshooterResponse
)


def aci_tshooter_forward_node(state: State,) -> Command:
    logger.info(f"[aci_tshooter_forward] Analizing instructions:\n\t {state['messages_aci']}")
    result = aci_tshooter_forward_agent.invoke({'messages': state['messages_aci']})
    conclusion = AIMessage(f"Message from the aci_tshooter_forward Agent: '{result['structured_response'].summary}'")
    logger.info(f"[aci_tshooter_forward]\n\tSummary: {result['structured_response'].summary}\n\tMetadata: {result['structured_response'].metadata}")
    return Command(
        goto="aci_supervisor",
        update={
            "messages_aci": conclusion
        }
    )
