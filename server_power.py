import sys
from ilo import get, post
import requests

# acceptable cmds
reset_type_names = {"on": "On", "off": "PushPowerButton", "forceoff": "ForceOff","restart": "ForceRestart"}

def power_setting(user_input):
    user_input = user_input.lower()
    # pulls server information
    system = get("/redfish/v1/Systems/1/")
    server_model = system.get("Model")
    # gets the power state of the server
    power_state = system.get("PowerState")
    # path for sending the power On/Off/ForceOff/Restart
    reset_path = "/redfish/v1/Systems/1/Actions/ComputerSystem.Reset/"
    # power state after the cmd
    new_power_state = f"{server_model} is now: {"restarting" if user_input == "restart" else user_input}"


    # compares input to power state before issuing On/Off/ForceOff/Restart to the server
    if user_input in ("off","forceoff") and power_state == "Off":
        print(f"!! {server_model} is already {power_state} !!")
    # checks if the server is on before pressing power on again
    elif user_input == "on" and power_state == "On":
        print(f"!! {server_model} is already {power_state} !!")
    # checked if the server is off so it does not allow restart
    elif user_input == "restart" and power_state == "Off":
        print(f"!! {server_model} is off, cannot restart !!")
    elif user_input == "forceoff":
        post(reset_path, {"ResetType": reset_type_names[user_input]})
        print(f"!! {server_model} is being forced off !!")
    else:
        post(reset_path, {"ResetType": reset_type_names[user_input]})
        print(new_power_state)

# checks if the file is being run directly or from another file after being imported
# only run the code when the file is run directly
if __name__ == "__main__":
    try:
        if len(sys.argv) > 1 and sys.argv[1].lower() in reset_type_names:
            power_setting(sys.argv[1])
        else:
            print("Usage: server_power.py on|off|forceoff|restart")
            raise SystemExit(1)

    except requests.exceptions.ConnectionError as error:
        print("iLO can't be reached (wrong IP, cable unplugged)")
        print(f"Details: {error}")
        raise SystemExit(1)

    except requests.exceptions.Timeout as error:
        print("iLO didn't answer in time")
        print(f"Details: {error}")
        raise SystemExit(1)

    except requests.exceptions.HTTPError as error:
        print("iLO rejected the request.")
        print(f"Details: {error}")
        raise SystemExit(1)