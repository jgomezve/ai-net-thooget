from pydantic import BaseModel, Field
from typing import Literal, List


class NetValidatorRouter(BaseModel):
    """Agent to route to agent. If no agent needed, route to FINISH."""

    next: Literal["topology_validator", "aci_validator", "nexus_standalone_validator", "FINISH"] = Field(description="Next agent from the list to be executed")
    instructions: str = Field(description="Detailed instructions to the next agent. Provide as much information as possible from the original question. Eg: IPs, names, protocols etc")
    answer: str = Field(description="Answer to general questions that do not have to be routed to another agent. Use this only if the next agent is FINISH")


class TopologyRouter(BaseModel):
    """Agent to route to agent. If no agent needed, route to FINISH."""

    next: Literal["ip_locator", "path_discoverer", "FINISH"] = Field(description="Next node from the agent list to be executed")
    instructions: str = Field(description="Instructions to the next agent")
    locations: str = Field(description="Location of the discovered endpoints as a list")
    path: str = Field(description="Path between the endpoints with clear information about the type (technology) of the nodes")
    answer: str = Field(description="Answer to general questions that do not have to be routed to another agent. Use this only if the next agent is FINISH")


class AciRouter(BaseModel):
    """Worker to route to next. If no workers needed, route to FINISH."""

    next: Literal["aci_tshooter_policy", "aci_tshooter_forward", "FINISH"] = Field(description="Next node from the workers list to be executed")
    instructions: str = Field(description="Instructions to the next agent. Keep as much information as possible from the original prompt")
    answer: str = Field(description="If the next agent is FINISH, please give a summary based on the information recolected by the other agents.")


class TshooterResponse(BaseModel):
    """Schema for Verification information."""
    summary: str = Field(description="Summary about the current status of the connection")
    metadata: List[str] = Field(description="List of metadata from the involved endpoints (EPGs, BDs, VRF, etc)")
    communication_possible: bool = Field(description="Flag to signal that communication is possible")


class PathDiscovererResponse(BaseModel):
    """Schema for Path  information."""
    hops: List[str] = Field(description="List of hops in the network between source and destination. For ACI Fabric be explicit the fabric those node belong. Use notation por item <node_name>(<area> - <type>)")
    intermediate_hops: str = Field(description="Information about hidden nodes due to summarization. This applies for ACI, where you could summarize multiple switche belonging to the same fabric as one node. Be explicit about the type (technology) of the nodes ACI, SDWAM, IOSXR, NXOS, ISXE")
    neighbors: str = Field(description="List of connected devices")


class SingleLocation(BaseModel):
    """Schema for IP Location  information."""
    ip: str = Field(description="IP address whose location was identified")
    area: str = Field(description="Area within the network where the IP is")
    node: str = Field(description="Node within the area where the IP is")
    node_type: str = Field(description="Netowrking technology od the node, also know as the type. Example: ACI, SDWAN, NDFC, NXOS, IOSXE etc")
    metadata: str = Field(description="Additional information about the endpoint location. Example: VRF, VLAN, EPG, Interface etc")


class IpLocationResponse(BaseModel):
    """Schema for IPs Location  information."""

    locations: List[SingleLocation] = Field(description="List of locations of IP Addresses")
