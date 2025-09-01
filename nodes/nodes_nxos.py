from langgraph.prebuilt import create_react_agent
from system.prompts import nxos_tshooter_agent_prompt
from system.models import llm
from tools.tools_nxos import execute_show_command
from system.state import State
from langgraph.types import Command
from langchain_core.messages import AIMessage
from utils.agent_logger import logger
from system.outputs import TshooterResponse
from typing import Literal
from langgraph.graph import END


nexus_tshooter_agent = create_react_agent(
    llm,
    [execute_show_command],
    prompt=nxos_tshooter_agent_prompt,
    response_format=TshooterResponse
)


def nexus_tshooter_node(state: State,) -> Command[Literal[END]]:
    logger.info(f"[nexus_tshooter_node] Analizing instructions:\n\t {state['instructions_root']}")
    result = nexus_tshooter_agent.invoke({'messages': state['instructions_root']})
    conclusion = AIMessage(f"Message from the nexus_tshooter Agent: '{result['structured_response'].summary}'")
    logger.info(f"[nexus_tshooter_node]\n\tSummary: {result['structured_response'].summary}\n\tMetadata: {result['structured_response'].metadata}")
    return Command(
        goto="END",
        update={
            "messages": conclusion,
        }
    )
