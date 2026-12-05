from ilo import get, post
import requests

def check_before_post():
    system = get("/redfish/v1/Systems/1/")
    power_state = system.get("PowerState")
    reset_path = "/redfish/v1/Systems/1/Actions/ComputerSystem.Reset/" # path for sending the power On/Off
    if power_state != "On":
        post(reset_path, {"ResetType": "On"})
        print(f"{system.get('Model')} is powering on")
    else:
        print(f"{system.get('Model')} is already on")

try:
    check_before_post()

except requests.exceptions.ConnectionError as error:
    print("iLO can't be reached (wrong IP, cable unplugged)")
    print(f"Details: {error}")
    raise SystemExit(1)

except requests.exceptions.Timeout as error:
    print("iLO didn't answer in time")
    print(f"Details: {error}")
    raise SystemExit(1)

except requests.exceptions.HTTPError as error:
    print("iLO rejected the request. Check ILO_USER and ILO_PASS.")
    print(f"Details: {error}")
    raise SystemExit(1)