#!/bin/bash
cd /root/FreePBXtoDolibarr
python3.6 get-pip.py --no-warn-script-location 2>&1 | tail -20
python3.6 -m pip install requests 2>&1
