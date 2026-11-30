"""Refresh Google Scholar metrics through SerpAPI; leave existing data intact on failure."""
import json
import os
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlencode
from urllib.request import urlopen

root = Path(__file__).resolve().parents[1]
path = root / "metrics/scholar-metrics.json"
old = json.loads(path.read_text())
key = os.environ.get("SERPAPI_API_KEY")
if not key:
    print("No API key configured; retaining existing snapshot.")
    raise SystemExit(0)
params = urlencode({"engine":"google_scholar_author","author_id":"MZuNEEoAAAAJ","hl":"en","api_key":key})
try:
    with urlopen("https://serpapi.com/search.json?"+params, timeout=30) as response:
        result = json.load(response)
    cited = result["cited_by"]
    table = {}
    for row in cited["table"]:
        for metric, values in row.items():
            table[metric] = values
    names = {"citations":"citations","h_index":"h_index","i10_index":"i10_index"}
    metrics = {}
    for target, source in names.items():
        values = table[source]
        recent = next((v for k,v in values.items() if k.startswith("since_")), None)
        metrics[target] = {"all":int(values["all"]),"recent":int(recent)}
    annual = sorted([{"year":int(row["year"]),"citations":int(row["citations"])} for row in cited["graph"]],key=lambda x:x["year"])
    assert annual and len({x["year"] for x in annual}) == len(annual)
    assert all(x["citations"]>=0 for x in annual)
    assert all(v["all"]>=v["recent"]>=0 for v in metrics.values())
    new = {**old,"as_of":datetime.now(timezone.utc).date().isoformat(),"annual_status":"verified","metrics":metrics,"annual":annual}
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(new,indent=2)+"\n")
    tmp.replace(path)
except Exception as e:
    # Do not print a request URL or secret.
    print("Scholar refresh failed; previous snapshot retained:",type(e).__name__)
    raise SystemExit(1)
