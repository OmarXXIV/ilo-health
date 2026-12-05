import sys
from ilo import get, post
import requests
def power_setting(user_input):
    user_input = user_input.lower()
    # pulls server information
    system = get("/redfish/v1/Systems/1/")
    server_model = system.get("Model")
    # gets the power state of the server
    power_state = system.get("PowerState")
    # path for sending the power On/Off/Restart
    reset_path = "/redfish/v1/Systems/1/Actions/ComputerSystem.Reset/"
    reset_type_names = {"on": "On", "off": "PushPowerButton", "restart": "ForceRestart"}
    new_power_state = f"{server_model} is now: {"restarting" if user_input == "restart" else user_input}"


    # compares input to power state before issuing On/Off/Restart to the server
    if user_input == "off" and power_state == "Off":
        print(f"!! {server_model} is already {power_state} !!")
    # checks if the server is on before pressing power on again
    elif user_input == "on" and power_state == "On":
        print(f"!! {server_model} is already {power_state} !!")
    # checked if the server is off so it does not allow restart
    elif user_input == "restart" and power_state == "Off":
        print(f"!! {server_model} is is off, cannot restart !!")

    else:
        post(reset_path, {"ResetType": reset_type_names[user_input]})
        print(new_power_state)


try:
    if len(sys.argv) > 1:
        power_setting(sys.argv[1])
    else:
        print("no proper cmd given")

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
except KeyError as error:
    print("Usage: server_power.py on|off|restart")
    raise SystemExit(1)