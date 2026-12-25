"""Respond using the Worker protocol with optional controlled delay."""

import json
import os
import sys
import time

print(json.dumps({"startup": {"executable": sys.executable}}), flush=True)
for line in sys.stdin:
    request = json.loads(line)
    time.sleep(request.get("duration", 0))
    print(json.dumps({"id": request["id"], "items": [os.getpid(), request.get("name")]}), flush=True)
