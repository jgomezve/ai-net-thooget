import requests
from langchain.tools import tool
import os
from dotenv import load_dotenv
from utils.agent_logger import logger
from utils.utils import split_slash_ignore_brackets
import ipaddress
from typing import Any
import urllib3

load_dotenv()

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class ApicClient():

    def __init__(self) -> None:
        self.username = os.getenv("APIC_USERNAME")
        self.password = os.getenv("APIC_PASSWORD")
        self.apic_url = os.getenv("APIC_URL")
        self._authenticate()

    def _authenticate(self) -> None:
        auth_url = f"{self.apic_url}/api/aaaLogin.json"
        payload = {
            "aaaUser": {
                "attributes": {"name": self.username, "pwd": self.password}
            }
        }

        auth_response = requests.post(auth_url, json=payload, verify=False)
        auth_response.raise_for_status()
        token = auth_response.json()["imdata"][0]["aaaLogin"]["attributes"]["token"]
        self.headers = {"Cookie": f"APIC-cookie={token}"}

    def make_call(self, url, filter='') -> Any:
        call_response = requests.get(f"{self.apic_url}{url}.json{filter}", verify=False, headers=self.headers)

        if call_response.status_code not in [200, 201]:
            return f"HTTP error {call_response.content.decode('utf-8')}"

        # Parse faults
        return call_response.json()


apic_client = ApicClient()


@tool("get_endpoint_location")
def get_endpoint_location(ip_addr: str) -> str:
    """
    Fetch information about an Endpoint attached to an ACI Fabric based on the IP Address

    Args:
        ip_addr (str): Endpoint's IP Address

    Returns:
        str: Information about endpoints with the given IP Address
    """
    logger.info(f"[tools - get_endpoint_location]\tIP Address: {ip_addr}")
    info = apic_client.make_call("/api/node/class/fvIp", f'?query-target-filter=eq(fvIp.addr,"{ip_addr}")')

    response = ""
    for ep_raw in info.get('imdata', []):
        ep = ep_raw['fvIp']['attributes']
        response += f"\tEndpoint attached to {ep['fabricPathDn']}\n\tBD Dn: {ep['bdDn']}\n\tVRF Dn: {ep['vrfDn']}\n\tMAC and EPG Info {ep['dn']}"

    if len(info.get('imdata', [])) == 0:
        return f" The IP {ip_addr} is not in the ACI Fabric"

    return f"There are {len(info.get('imdata', []))} Endpoint(s) with IP {ip_addr}. This is the respective information:\n{response}"


@tool("get_epg_contract_information")
def get_epg_contract_information(epg_name: str, app_name: str, tenant_name : str) -> str:
    """
    Fetch information about contract provided and consumed by an Application EPG
    Args:
        epg_name (str): EPG name
        app_name (str): Application Profile name
        tenant_name (str): Tenant name

    Returns:
        str: Information about contracts provided and consumed by an Application EPG
    """
    logger.info(f"[tools - get_epg_contract_information]\EPG: {epg_name} in Tenant: {tenant_name}")
    info = apic_client.make_call(f"/api/node/mo/uni/tn-{tenant_name}/ap-{app_name}/epg-{epg_name}", '?query-target=subtree&query-target=subtree&target-subtree-class=fvRsCons')

    consumed_contracts = ""
    for c_cons_raw in info.get('imdata', []):
        ep = c_cons_raw['fvRsCons']['attributes']
        consumed_contracts += ep['tnVzBrCPName']

    info = apic_client.make_call(f"/api/node/mo/uni/tn-{tenant_name}/ap-{app_name}/epg-{epg_name}", '?query-target=subtree&query-target=subtree&target-subtree-class=fvRsProv')

    provided_contracts = ""
    for c_cons_raw in info.get('imdata', []):
        ep = c_cons_raw['fvRsProv']['attributes']
        provided_contracts += ep['tnVzBrCPName']

    return f"These are the contract(s) consumed by Application EPG {epg_name} in Tenant {tenant_name}: {consumed_contracts}\nThese are the contract(s) provided by EPG IP {epg_name} in Tenant {tenant_name}: {provided_contracts} "


@tool("get_external_epg_subnets")
def get_external_epg_subnets(tenant_name: str) -> str:
    """
    Fetch information about the External EPG subnet defined inside a Tenant
    Args:
        tenant_name (str): Tenant name

    Returns:
        str: Information about the External Subnets, scoep behaviour and respective External EPG
    """
    logger.info(f"[tools - get_external_epg_subnets]\Tenant: {tenant_name}")
    info = apic_client.make_call(f"/api/node/mo/uni/tn-{tenant_name}", '?query-target=subtree&query-target=subtree&target-subtree-class=l3extSubnet')

    subnets = ""
    for ext_sub_raw in info.get('imdata', []):
        ext_sub = ext_sub_raw['l3extSubnet']['attributes']
        subnets += f"\tExternal Subnet {ext_sub['ip']}\n\tDistinguished Name (External EPG Name) {ext_sub['dn']}\n\tScope: {ext_sub['scope']}"

    return f"There are {len(info.get('imdata', []))} Extermal Subnets inside Tenant IP {tenant_name}. This is the respective information:\n{subnets}"


@tool("get_ext_epg_contract_information")
def get_ext_epg_contract_information(ext_epg_name: str, l3out_name: str, tenant_name : str) -> str:
    """
    Fetch information about contract provided and consumed by an External EPG
    Args:
        ext_epg_name (str): EPG name
        l3out_name (str): L3Out name
        tenant_name (str): Tenant name

    Returns:
        str: Information about contracts provided and consumed by an External EPG
    """
    logger.info(f"[tools - get_ext_epg_contract_information]\ExtEPG: {ext_epg_name} in Tenant: {tenant_name}")
    info = apic_client.make_call(f"/api/node/mo/uni/tn-{tenant_name}/out-{l3out_name}/instP-{ext_epg_name}", '?query-target=subtree&query-target=subtree&target-subtree-class=fvSubnet')

    consumed_contracts = ""
    for c_cons_raw in info.get('imdata', []):
        ep = c_cons_raw['fvRsCons']['attributes']
        consumed_contracts += ep['tnVzBrCPName']

    info = apic_client.make_call(f"/api/node/mo/uni/tn-{tenant_name}/out-{l3out_name}/instP-{ext_epg_name}", '?query-target=subtree&query-target=subtree&target-subtree-class=fvRsProv')

    provided_contracts = ""
    for c_cons_raw in info.get('imdata', []):
        ep = c_cons_raw['fvRsProv']['attributes']
        provided_contracts += ep['tnVzBrCPName']

    return f"These are the contract(s) consumed by External EPG IP {ext_epg_name} in Tenant {tenant_name} in L3Out {l3out_name}: {consumed_contracts}\nThese are the contract(s) provided by Ext EPG IP {ext_epg_name} in Tenant {tenant_name}: {provided_contracts} "


@tool("get_aci_advertised_subnets")
def get_aci_advertised_subnets(bd_name: str, tenant_name : str) -> str:
    """
    Fetch information about which subnets are being advertised on the ACI Fabric
    Args:
        tenant_name (str): Tenant name

    Returns:
        str: Information about which subnet(s) are being advertised, and over which L3Out(s)
    """
    logger.info(f"[tools - get_aci_advertised_subnets]\BD: {bd_name} in Tenant: {tenant_name}")
    info = apic_client.make_call(f"/api/node/mo/uni/tn-{tenant_name}/BD-{bd_name}", '?query-target=subtree&query-target=subtree&target-subtree-class=fvRsBDToOut')

    l3outs = ""
    for l3out_raw in info.get('imdata', []):
        l3out = l3out_raw['fvRsBDToOut']['attributes']
        l3outs += l3out['tnL3extOutName']

    if l3outs == "":
        return f"The subnets configured under BD {bd_name} are not being advertised out of the ACI Fabric using a BD-to-L3OUT assignment"

    info = apic_client.make_call(f"/api/node/mo/uni/tn-{tenant_name}/BD-{bd_name}", '?query-target=subtree&query-target=subtree&target-subtree-class=fvSubnet')
    subnets = ""
    for subnet_raw in info.get('imdata', []):
        subnet = subnet_raw['fvSubnet']['attributes']
        if 'public' in subnet['scope']:
            subnets += subnet['ip']

    return f"The following subnet(s): {subnets} are being advertised out of the L3Out(s): {l3outs}"


@tool("get_aci_routes")
def get_aci_routes(prefix : str) -> str:
    """
    Fetch information about which routes are learned by the ACI over L3OUTs usinng routing protocols
    Args:
        prefix (str): IP Address

    Returns:
        str: Information about how an IP is learned in the ACI Fabric
    """
    logger.info(f"[tools - get_aci_routes]\Prefix: {prefix}")
    info = apic_client.make_call("/api/node/class/uribv4Nexthop", '?query-target-filter=eq(uribv4Nexthop.routeType,"ebgp")')  # TODO
    target = ipaddress.IPv4Address(prefix)
    best_match = None
    best_match_mo = {}
    max_prefix_length = -1

    for route_raw in info.get('imdata', []):
        route = split_slash_ignore_brackets(route_raw['uribv4Nexthop']['attributes']['dn'])[-2].split('[')[1].replace(']', '')
        if route_raw['uribv4Nexthop']['attributes']['vrf'] == 'common:default':  # TODO
            continue
        try:
            net = ipaddress.IPv4Network(route)
        except ValueError:
            continue
        if target in net and net.prefixlen > max_prefix_length:
            best_match = net
            best_match_mo = route_raw['uribv4Nexthop']['attributes']
            best_match_nh_addr = best_match_mo['addr']
            max_prefix_length = net.prefixlen

    next_hops_if = ""
    info_nh = apic_client.make_call("/api/node/class/uribv4Nexthop", f'?query-target-filter=eq(uribv4Nexthop.addr,"{best_match_nh_addr}")')
    if len(info_nh.get('imdata', [])) == 0:
        return f"Invalid route to Prefix {prefix}. There is no route for the next-hop {best_match_mo['addr']}"
    else:
        for nh_raw in info_nh.get('imdata', []):
            nh = nh_raw['uribv4Nexthop']['attributes']
            if nh['type'] == 'attached':
                next_hops_if += nh['if']

    if best_match is None:
        return f"The prefix {prefix} is not learned in the ACI Fabric over eBGP"
    else:
        return f"There is a route fro prefix {prefix}, learned over eBGP (ASN {best_match_mo['Nhtag']}) in VRF {best_match_mo['vrf']}.\n\t The NH Address ({best_match_mo['addr']}) is reachable over interafaces: {next_hops_if}.\n\t Here some additional topology information: {best_match_mo['dn']}"
