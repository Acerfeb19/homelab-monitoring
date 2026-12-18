"""Track check results and notify Discord on failure/recovery transitions."""
import json
import os
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

service = sys.argv[1]
result = os.environ["SERVICE_RESULT"]
os.umask(0o077)
state_dir = Path.home() / ".local/state/homelab-monitor"
state_dir.mkdir(parents=True, exist_ok=True)
state_file = state_dir / service
previous = int(state_file.read_text()) if state_file.exists() else 0
current = 0 if result == "success" else min(previous + 1, 2)

message = None
if previous == 1 and current == 2:
    message = f"{service} DOWN: two consecutive checks failed."
elif previous == 2 and current == 0:
    message = f"{service} RECOVERED: the check is responding again."

if message:
    try:
        webhook = Path.home() / ".config/homelab-monitor/discord-webhook"
        request = Request(
            webhook.read_text().strip() + "?wait=true",
            data=json.dumps({"content": message}).encode(),
            headers={"Content-Type": "application/json",
                     "User-Agent": "OptiPlex-Monitor/1.0"},
            method="POST",
        )
        with urlopen(request, timeout=10):
            pass
    except HTTPError as error:
        raise SystemExit(f"Discord delivery failed: HTTP {error.code}.")
    except (OSError, URLError):
        raise SystemExit("Discord delivery failed. Check the webhook file and network.")
    print(f"Discord delivered: {message}")

if current != previous:
    temporary = state_file.with_suffix(".tmp")
    temporary.write_text(str(current))
    temporary.replace(state_file)
