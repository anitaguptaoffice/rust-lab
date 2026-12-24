"""Sample recent upstream discussion titles for roadmap leads."""
import json
import re
import subprocess
import time
from probe import CACHE, TARGETS

extra = {"ansible-lint": "ansible/ansible-lint", "gradle": "gradle/gradle",
         "openapi-generator": "OpenAPITools/openapi-generator"}
for f in json.loads((CACHE / "formula.json").read_text()):
    name = f["name"]
    if name not in TARGETS:
        continue
    match = re.search(r"github.com/([\w.-]+/[\w.-]+)",
                      f["urls"]["stable"]["url"] + " " + f["homepage"])
    repo = match[1].removesuffix(".git") if match else extra.get(name)
    path = CACHE / f"up-{name}.json"
    if not repo or path.exists():
        continue
    try:
        data = json.loads(subprocess.check_output(["gh", "api", f"repos/{repo}/issues?state=all&per_page=50"]))
        path.write_text(json.dumps([{"url": x["html_url"], "title": x["title"]} for x in data]))
    except subprocess.CalledProcessError:
        print("Missing", name)
    time.sleep(0.45)
