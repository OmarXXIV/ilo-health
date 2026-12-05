import sys
from ilo import get, post
import requests
def power_setting():
    # pulls server information
    system = get("/redfish/v1/Systems/1/")

    server_model = system.get("Model")
    # gets the power state of the server
    power_state = system.get("PowerState")
    # path for sending the power On/Off/Restart
    reset_path = "/redfish/v1/Systems/1/Actions/ComputerSystem.Reset/"
    # takes user input
    user_cmd = sys.argv[1]

    # compares input to power state before issuing On/Off/Restart to the server
    if user_cmd == power_state:
        print(f"!! {server_model} is already {power_state} !!")
    elif user_cmd == "On":
        post(reset_path, {"ResetType": "On"})
        print(f"!! {server_model} is powering On !!")
    elif user_cmd == "GracefulShutdown":
        post(reset_path, {"ResetType": "Off"})
        print(f"!! {server_model} is powering Off !!")
    elif user_cmd == "GracefulRestart":
        post(reset_path, {"ResetType": "Restart"})
        print(f"!! {server_model} is powering Restarting !!")


try:
    power_setting()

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