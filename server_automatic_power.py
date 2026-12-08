from server_power import power_setting
from time import sleep
from ilo import get_server_model, get_power_state
import sys
import requests

def auto_server(duration):

    duration = int(duration)
    duration_in_seconds = duration * 60
    power_state = get_power_state()
    server = get_server_model()


    if power_state == "On":

        print(f"!! {server} is already on !!")

        y_or_n = input(f"Shut off {server} in {duration} minute/s? (y/n): ").lower()

        if y_or_n == "y":
            print(f"{server} will power off in {duration} minute/s")
            sleep(duration_in_seconds)
            power_setting("Off")
        else:
            print("!! Canceling action !!")

    else:
        power_setting("On")

        print(f"{server} will power off in {duration} minute/s")
        sleep(duration_in_seconds)

        power_setting("Off")

if __name__ == "__main__":
    try:
        if len(sys.argv) > 1 and sys.argv[1].isdigit() and int(sys.argv[1]) >=1:
            auto_server(sys.argv[1])
        else:
            print("Usage: server_automatic_power.py <minutes>")
            print("<minutes> must be 1 or greater")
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
