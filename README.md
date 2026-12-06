# ilo-health
 
A Python tool that checks the health of an HPE ProLiant server through the iLO Redfish API and reports anything that isn't healthy.
 
## Features
 
- Reports system information: model, power state, overall health, and installed memory
- Checks every installed fan (speed and health)
- Checks every temperature sensor (CPU, DIMMs, chipset, battery, system board, PCIe, exhaust) against its critical limit
- Checks power supplies and current power draw
- Shows the iLO firmware version
- Ends with a summary that lists any part whose health is not OK
- Handles connection, timeout, and login failures with a clear message and exits with code 1
## Requirements
 
- Python 3.12 or newer
- The `requests` package
- An HPE server with iLO 4 or newer (Redfish API)
- An iLO account (a read-only account is recommended)
Tested on a ProLiant DL160 Gen9 with iLO 4 v2.82.
 
## Setup
 
```bash
git clone https://github.com/<OmarXXIV>/ilo-health.git
cd ilo-health
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```
 
## Usage
 
Set your iLO details as environment variables so no passwords are stored in the code:
 
```bash
export ILO_HOST=192.168.1.x
export ILO_USER=your-ilo-username
read -s -p "iLO password: " ILO_PASS; export ILO_PASS
```
 
Then run:
 
```bash
python3 ilo_health.py
```
 
The script exits with code 0 when it runs successfully and code 1 if it cannot reach or log in to iLO.
 
## Example output
 
```
=== SYSTEM ===
Model:        ProLiant DL160 Gen9
Serial:       **********
Power state:  Off
Health:       OK
Memory (GB):  16
 
=== FANS ===
Fan 4           21 Percent    OK
Fan 6           21 Percent    OK
Fan 7           21 Percent    OK
 
=== TEMPERATURES ===
01-Inlet Ambient               18°C  (critical at 42°C)  OK
02-CPU 1                       40°C  (critical at 70°C)  OK
04-P1 DIMM 1-4                 20°C  (critical at 89°C)  OK
11-PS 1 Zone                   20°C  (limit not set)  OK
...
 
=== POWER ===
Current power draw: 0 W
Power supply 1: Unknown model, 0 W  OK
 
=== iLO ===
Firmware Version: iLO 4 v2.82
 
=== SUMMARY ===
All checks passed. Server is healthy.
```


 
## What I learned
 
- How to find any Redfish endpoint by starting at `/redfish/v1/` and following the `@odata.id` links
- Older iLO 4 firmware uses different field names than newer Redfish versions, so the script checks both
- iLO reports a critical limit of 0 when a sensor has no threshold, so the script shows "limit not set" instead of a misleading number
- How to handle network and login errors cleanly instead of crashing with a traceback
 