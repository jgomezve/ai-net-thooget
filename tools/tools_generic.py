import requests
from langchain.tools import tool
import os
from dotenv import load_dotenv
from utils.agent_logger import logger


load_dotenv()


@tool("fetch_aci_dn")
def fetch_aci_dn(dn: str = None):
    """
    Fetch information from any Distinguised name inside the  Cisco ACI APIC.

    Args:
        dn (str, optional): Distinguished Name of MO to query

    Returns:
        list: Information about the Dn with its respective attributes
    """

    logger.info(f"[tools - fetch_aci_dn]\tQuery: {dn}")

    apic_url = "https://10.122.18.27"
    username = os.getenv("APIC_USERNAME")
    password = os.getenv("APIC_PASSWORD")

    auth_url = f"{apic_url}/api/aaaLogin.json"
    payload = {
        "aaaUser": {
            "attributes": {"name": username, "pwd": password}
        }
    }

    auth_response = requests.post(auth_url, json=payload, verify=False)
    auth_response.raise_for_status()
    token = auth_response.json()["imdata"][0]["aaaLogin"]["attributes"]["token"]
    headers = {"Cookie": f"APIC-cookie={token}"}

    if '.json' not in dn:
        dn_url = f"{apic_url}/api/node/mo/{dn}.json"
    else:
        dn_url = f"{apic_url}/api/node/mo/{dn}"

    # Get DN
    dn_response = requests.get(dn_url, verify=False, headers=headers)

    if dn_response.status_code not in [200, 201]:
        return f"HTTP error {dn_response.content}"

    # Parse faults
    dn_data = dn_response.json()

    mo = (list(dn_data['imdata'][0].keys())[0])
    dict_return = {}
    for key, value in dn_data['imdata'][0][mo]['attributes'].items():
        dict_return[key] = value

    return dn_data['imdata'][0][mo]  # How to deal with children?


@tool("fetch_aci_class")
def fetch_aci_class(class_: str = None):
    """
    Fetch information all the instances of a Class

    Args:
        class (str, optional): Class name

    Returns:
        list: Information about the Dn with its respective attributes
    """

    logger.info(f"[tools - fetch_aci_class]\tQuery: {class_}")

    apic_url = "https://10.122.18.27"
    username = os.getenv("APIC_USERNAME")
    password = os.getenv("APIC_PASSWORD")

    auth_url = f"{apic_url}/api/aaaLogin.json"
    payload = {
        "aaaUser": {
            "attributes": {"name": username, "pwd": password}
        }
    }

    auth_response = requests.post(auth_url, json=payload, verify=False)
    auth_response.raise_for_status()
    token = auth_response.json()["imdata"][0]["aaaLogin"]["attributes"]["token"]
    headers = {"Cookie": f"APIC-cookie={token}"}

    class_url = f"{apic_url}/api/node/class/{class_}.json"

    # Get DN
    class_response = requests.get(class_url, verify=False, headers=headers)
    if class_response.status_code not in [200, 201]:
        return f"HTTP error {class_response.content}"

    # Parse faults
    class_data = class_response.json()
    dict_return = class_data.get('imdata', [])

    # To reduce number of tokens in the LLM
    for inst in dict_return:
        inst[class_]['attributes'].pop('modTs', None)
        inst[class_]['attributes'].pop('userdom', None)
        inst[class_]['attributes'].pop('annotation', None)
        inst[class_]['attributes'].pop('monPolDn', None)
        inst[class_]['attributes'].pop('lcOwn', None)
        inst[class_]['attributes'].pop('uid', None)
        inst[class_]['attributes'].pop('childAction', None)
        inst[class_]['attributes'].pop('extMngdBy', None)
        inst[class_]['attributes'].pop('status', None)
        inst[class_]['attributes'].pop('ownerKey', None)
        inst[class_]['attributes'].pop('ownerTag', None)
    return dict_return
