"""Find or create a personal Cursor environment for one GitHub repository."""

import argparse
import json
import os
import re
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

API = "https://api.cursor.com/v1/environments"
CONFIG = ".cursor/environment.json"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def request(query="", payload=None):
    key = os.environ.get("GROK_BUILD_API_KEY")
    if not key:
        raise SystemExit("Authorize GROK_BUILD_API_KEY in the launcher vault.")
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    data = json.dumps(payload).encode() if payload else None
    req = Request(API + query, data=data, headers=headers)
    try:
        with build_opener(NoRedirect).open(req, timeout=30) as response:
            return json.load(response)
    except HTTPError as exc:
        raise SystemExit(f"Environment API HTTP {exc.code}. Check access and list again.") from None
    except (OSError, ValueError):
        raise SystemExit("Unconfirmed API result. List again before retrying.") from None


def matches(item, url):
    repos = item["repos"]
    source = item.get("repoFile") or {}
    return (item["owner"] == "personal" and len(repos) == 1
            and repos[0]["url"].lower() == url.lower()
            and source.get("url", "").lower() == url.lower()
            and source.get("path", CONFIG) == CONFIG)


def ensure(repo, create, request=request):
    url = f"https://github.com/{repo}"
    params = {"owner": "personal", "repo": f"github.com/{repo}", "limit": 100}
    found = {}
    while True:
        page = request("?" + urlencode(params))
        for item in page["items"]:
            if item["owner"] == "personal" and len(item["repos"]) == 1:
                found[item["id"]] = item
        if not page.get("nextCursor"):
            break
        params["cursor"] = page["nextCursor"]
    if found:
        item = next(iter(found.values()))
        if len(found) != 1 or not matches(item, url):
            raise SystemExit("Ambiguous or incompatible personal environment. No changes.")
        return "reused", item["id"]
    if not create:
        return "absent", None
    item = request(payload={"owner": "personal", "name": repo.split("/")[1],
                            "repos": [{"url": url}], "repoFile": {"url": url}})
    if not matches(item, url):
        raise SystemExit("Unexpected environment configuration. Inspect before retrying.")
    return "created", item["id"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", help="GitHub OWNER/REPO")
    parser.add_argument("--create", action="store_true", help="create if absent")
    args = parser.parse_args()
    if not re.fullmatch(r"[\w-]+/[\w.-]+", args.repo, re.ASCII) or args.repo.split("/")[1] in (".", ".."):
        parser.error("Expected OWNER/REPO")
    if args.create and args.repo.lower() == "anitaguptaoffice/rust-lab":
        parser.error("Choose a generated project, not the source template.")
    status, env_id = ensure(args.repo, args.create)
    print(json.dumps({"status": status, "environmentId": env_id}))
