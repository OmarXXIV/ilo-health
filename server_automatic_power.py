from ilo import get, post
from server_power import power_setting
import time

def auto_server(duration):
    # path for sending the power On/Off/ForceOff/Restart
    reset_path = "/redfish/v1/Systems/1/Actions/ComputerSystem.Reset/"

    # acceptable cmds
    reset_type_names = {"on": "On", "off": "PushPowerButton", "forceoff": "ForceOff", "restart": "ForceRestart"}

    # automatically power on/off the server
    server_on = post(reset_path, {"ResetType": reset_type_names["on"]})
    server_graceful_off = post(reset_path, {"ResetType": reset_type_names["off"]})

    #duration for power on
    duration_in_seconds = duration * 60


