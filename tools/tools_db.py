
from langchain.tools import tool
from utils.agent_logger import logger
from utils.stores import vector_store_aci_tshoot


@tool("aci_connectivity_tshoot")
def aci_connectivity_tshoot(query: str) -> str:
    """
    Knowledge base about troubleshooting connectivity in a ACI Fabric

    Args:
        query (str, optional): Query about the type of troublesooting

    Returns:
        str: Information about the steps required to execute troubleshooting
    """
    logger.info(f"[tools - aci_on_field_troubleshooting] Query: {query}")

    retrieved_docs = vector_store_aci_tshoot.similarity_search(query, k=3)
    serialized = "\n\n".join(doc.page_content for doc in retrieved_docs)
    return serialized
