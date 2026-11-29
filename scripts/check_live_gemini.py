"""Verify Gemini through the running Flask app, including the provider mode."""
import argparse
import json
import sys
from urllib.error import URLError
from urllib.request import Request, urlopen


def check(base_url):
    def call(route, body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = Request(base_url.rstrip("/") + route, data=data,
                      headers={"Content-Type": "application/json"})
        with urlopen(req, timeout=45) as response:
            return json.load(response)

    if not call("/api/health").get("gemini_configured"):
        raise RuntimeError("The running backend has no Gemini key configured.")
    answer = call("/api/chat", {"message": "How do I select a fictional applicant?"})
    briefing = call("/api/insights", {"days": 7})
    for label, result, field in [("Assistant", answer, "reply"), ("Analytics", briefing, "insights")]:
        if result.get("mode") != "gemini" or not result.get(field):
            raise RuntimeError(f"{label} returned fallback output. Check model access, quota and connectivity.")
        print(f"{label}: live Gemini response received.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base_url", help="Backend origin, for example http://127.0.0.1:5000")
    args = parser.parse_args()
    try:
        check(args.base_url)
    except (RuntimeError, URLError, ValueError) as error:
        sys.exit(str(error))
