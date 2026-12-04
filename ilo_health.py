import os
import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Required: set ILO_HOST, ILO_USER and ILO_PASS as environment variables (see README)ok now
ILO_HOST = os.environ["ILO_HOST"]
ILO_USER = os.environ["ILO_USER"]
ILO_PASS = os.environ["ILO_PASS"]
BASE_URL = f"https://{ILO_HOST}"

problems = []   # every unhealthy part gets added to this list
report = {}


def get(path):
    """Ask iLO for one Redfish page and return it as a dictionary."""
    response = requests.get(BASE_URL + path, auth=(ILO_USER, ILO_PASS),
                            verify=False, timeout=10)
    response.raise_for_status()
    return response.json()


def health_of(item):
    """Return the part's health: 'OK', 'Warning', 'Critical', or None."""
    return item.get("Status", {}).get("Health")


def is_present(item):
    """False for empty slots (no fan or power supply installed)."""
    return item.get("Status", {}).get("State") != "Absent"


def check(name, health):
    """Record a problem if the health is anything other than OK."""
    if health not in ("OK", None):
        problems.append(f"{name}: {health}")


def show_system():
    system = get("/redfish/v1/Systems/1/")
    print("=== SYSTEM ===")
    print("Model:       ", system.get("Model"))
    print("Serial:      ", system.get("SerialNumber"))
    print("Power state: ", system.get("PowerState"))
    print("Health:      ", health_of(system))
    print("Memory (GB): ", system.get("MemorySummary", {}).get("TotalSystemMemoryGiB"))
    check("Overall system", health_of(system))

    report["system"] = {"Model: ": system.get("Model"),
           "Serial": system.get("SerialNumber"),
           "Health": health_of(system),
           "Memory(GB)": system.get("MemorySummary", {}).get("TotalSystemMemoryGiB"),
           "Power": system.get("PowerState")}

def show_thermal():
    thermal = get("/redfish/v1/Chassis/1/Thermal/")

    print("\n=== FANS ===")
    for fan in thermal.get("Fans", []):
        if not is_present(fan):
            continue
        # iLO 4 uses older field names, so try both
        name = fan.get("Name") or fan.get("FanName") or "Unknown fan"
        speed = fan.get("Reading", fan.get("CurrentReading"))
        units = fan.get("ReadingUnits") or fan.get("Units") or ""
        health = health_of(fan)
        print(f"{name:<15} {speed} {units:<10} {health}")
        check(name, health)

    print("\n=== TEMPERATURES ===")
    for temp in thermal.get("Temperatures", []):
        if not is_present(temp):
            continue
        name = temp.get("Name") or "Unknown sensor"
        reading = temp.get("ReadingCelsius")
        limit = temp.get("UpperThresholdCritical")
        health = health_of(temp)

        limit_text = "(limit not set)" if not limit else f"(critical at {limit}°C)"

        print(f"{name:<30} {reading}°C  {limit_text}  {health}")
        check(name, health)


def show_power():
    power = get("/redfish/v1/Chassis/1/Power/")

    print("\n=== POWER ===")
    for control in power.get("PowerControl", []):
        print(f"Current power draw: {control.get('PowerConsumedWatts')} W")

    for number, psu in enumerate(power.get("PowerSupplies", []), start=1):
        if not is_present(psu):
            continue
        model = psu.get("Model") or "Unknown model"
        capacity = psu.get("PowerCapacityWatts")
        health = health_of(psu)
        print(f"Power supply {number}: {model}, {capacity} W  {health}")
        check(f"Power supply {number}", health)


def show_ilo():
    managers = get("/redfish/v1/Managers/1/")
    print("\n=== iLO ===")
    print(f"Firmware Version: {managers.get('FirmwareVersion')}")
try:
    show_system()
    show_thermal()
    show_power()
    show_ilo()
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

print("\n=== SUMMARY ===")
if problems:
    print(f"{len(problems)} problem(s) found:")
    for problem in problems:
        print(" -", problem)
else:
    print("All checks passed. Server is healthy.")