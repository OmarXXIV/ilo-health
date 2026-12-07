import os
import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Required: set ILO_HOST, ILO_USER and ILO_PASS as environment variables (see README)
ILO_HOST = os.environ["ILO_HOST"]
ILO_USER = os.environ["ILO_USER"]
ILO_PASS = os.environ["ILO_PASS"]
BASE_URL = f"https://{ILO_HOST}"



def get(path):
    """Ask iLO for one Redfish page and return it as a dictionary."""
    response = requests.get(BASE_URL + path, auth=(ILO_USER, ILO_PASS),
                            verify=False, timeout=10)
    response.raise_for_status()
    return response.json()


def post(path, data):
    """Send a command to iLO and return its reply as a dictionary."""
    response = requests.post(BASE_URL + path, json=data, auth=(ILO_USER, ILO_PASS),
                             verify=False, timeout=10)
    response.raise_for_status()
    return response.json()

def get_server_model():
    system = get("/redfish/v1/Systems/1/")
    return system.get("Model")

def get_power_state():
    system = get("/redfish/v1/Systems/1/")
    return system.get("PowerState")
