from langchain.tools import tool
import json
from utils.agent_logger import logger


@tool("get_node_neighbors")
def get_node_neighbors(node: str) -> str:
    """
   Get information about devices connected to specific nodes. It also list the interconnection links

    Args:
        node (str): Name of the node

    Returns:
        str: List of devices connected to a node
    """

    logger.info(f"[tools - get_node_neighbors] Node: {node}")
    with open('topology_db.json', 'r') as file:
        topology = json.load(file)

    neigh_info = ""
    for _, info in topology.get("nodes", {}).items():
        if info['name'] == node:
            for neigh in info['neighbors']:
                neigh_name = topology['nodes'][neigh['id']]['name']
                neigh_type = topology['nodes'][neigh['id']]['type']
                neigh_area = topology['nodes'][neigh['id']]['area']
                neigh_info += f"Node {neigh_name} is connected on interface {neigh['interface']}. The neigh is a switch of type {neigh_type} part of area {neigh_area}\n"
            if neigh_info == "":
                neigh_info = "No nodes connected"
    if neigh_info == "":
        neigh_info = f"Node {node} does not exist"

    return neigh_info


@tool("get_areas")
def get_areas() -> str:
    """
    Get information of the areas a network. This tools can be used to correlate information between area specific names and general name

    Returns:
        str: Information about the areas, their type (ACI, NXOS, SDWAN etc) and the devices part of those areas
    """
    logger.info("[tools - get_areas]")
    with open('topology_db.json', 'r') as file:
        topology = json.load(file)

    areas_info = ""
    for _, area_info in topology.get("areas", {}).items():
        nodes = []
        for _, node_info in topology.get("nodes", {}).items():
            if node_info['area'] == area_info['name']:
                nodes.append(node_info['name'])

        nodes_full = ",".join(nodes)
        areas_info += f"Area {area_info['name']} of type {area_info['type']} has the following nodes {nodes_full}"
    return areas_info
