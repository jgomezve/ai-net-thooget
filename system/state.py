from langgraph.graph import MessagesState
from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages
from typing import Annotated


class State(MessagesState):
    instructions_root : str
    messages_topology: Annotated[list[AnyMessage], add_messages]
    messages_aci: Annotated[list[AnyMessage], add_messages]
