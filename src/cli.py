"""Command-line client for the local Academic Assistant API."""
import argparse
import os
from pathlib import Path
import requests


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("health")
    commands.add_parser("upload").add_argument("file", type=Path)
    commands.add_parser("ask").add_argument("question")
    args = parser.parse_args()
    base = os.getenv("ACADEMIC_API_URL", "http://127.0.0.1:8000")
    if args.command == "upload":
        with args.file.open("rb") as f:
            r = requests.post(base+"/upload", files={"file": (args.file.name, f)}, timeout=300)
    elif args.command == "ask":
        r = requests.post(base+"/query", json={"question":args.question}, timeout=600)
    else:
        r = requests.get(base+"/health", timeout=10)
    if not r.ok:
        parser.exit(1, f"HTTP {r.status_code}: {r.text}\n")
    result = r.json()
    if "answer" not in result:
        print(result)
    else:
        print(result["answer"])
        for i,c in enumerate(result["citations"],1):
            print(f"[{i}] {c['source']}, page/slide {c['page']}")

if __name__ == "__main__":
    main()

