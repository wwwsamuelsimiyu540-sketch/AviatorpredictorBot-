import os
import json
from urllib.request import Request, urlopen

def request(path, payload=None):
    url = os.environ["SUPABASE_URL"].rstrip("/") + "/rest/v1/" + path
    key = os.environ["SUPABASE_SERVICE_ROLE_KEY"]
    headers = {"apikey": key, "Authorization": "Bearer " + key, "Content-Type": "application/json", "Prefer": "return=representation"}
    req = Request(url, data=None if payload is None else json.dumps(payload).encode(), headers=headers)
    with urlopen(req, timeout=15) as response:
        return json.load(response)
