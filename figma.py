#!/usr/bin/env python3
"""Figma REST API CLI — zero external dependencies.

Usage:
    figma.py <command> '{"file_key":"ABC", ...}'
    figma.py --help
"""
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

BASE = "https://api.figma.com"


def get_token():
    # 1. Try macOS Keychain
    if sys.platform == "darwin":
        try:
            r = subprocess.run(
                ["security", "find-generic-password", "-s", "figma-api-token", "-w"],
                capture_output=True, text=True, timeout=5,
            )
            if r.returncode == 0 and r.stdout.strip():
                return r.stdout.strip()
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

    # 2. Fall back to environment variable
    token = os.environ.get("FIGMA_API_TOKEN")
    if token:
        return token

    fail(
        "Figma token not found. Set it up:\n"
        "  macOS:   security add-generic-password -a \"$USER\" -s \"figma-api-token\" -w \"YOUR_TOKEN\"\n"
        "  Win/Lin: export FIGMA_API_TOKEN=\"YOUR_TOKEN\""
    )


def api(method, path, body=None):
    url = f"{BASE}{path}"
    data = json.dumps(body).encode() if body else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("X-Figma-Token", get_token())
    if body:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        err_body = e.read().decode() if e.fp else ""
        fail(f"HTTP {e.code}: {err_body[:500]}")


def fail(msg):
    print(json.dumps({"error": msg}))
    sys.exit(1)


def ok(data):
    print(json.dumps(data, indent=2, ensure_ascii=False))


# ── Commands ──────────────────────────────────────────────────────────

def file_info(args):
    fk = args["file_key"]
    data = api("GET", f"/v1/files/{fk}?depth=1")
    pages = [{"id": c["id"], "name": c["name"]} for c in data.get("document", {}).get("children", [])]
    ok({"name": data.get("name"), "lastModified": data.get("lastModified"), "version": data.get("version"), "pages": pages})


def get_node(args):
    fk, nid = args["file_key"], args["node_id"]
    data = api("GET", f"/v1/files/{fk}/nodes?ids={nid}")
    ok(data)


def export_image(args):
    fk = args["file_key"]
    nids = args["node_ids"]
    fmt = args.get("format", "png")
    scale = args.get("scale", 2)
    data = api("GET", f"/v1/images/{fk}?ids={nids}&format={fmt}&scale={scale}")
    images = data.get("images", {})
    downloaded = []
    for node_id, url in images.items():
        if url:
            safe_id = node_id.replace(":", "-")
            path = f"/tmp/figma_{safe_id}.{fmt}"
            urllib.request.urlretrieve(url, path)
            downloaded.append({"node_id": node_id, "path": path, "url": url})
    ok({"downloaded": downloaded})


def list_comments(args):
    fk = args["file_key"]
    data = api("GET", f"/v1/files/{fk}/comments")
    comments = []
    for c in data.get("comments", []):
        comments.append({
            "id": c.get("id"),
            "message": c.get("message"),
            "user": c.get("user", {}).get("handle"),
            "created_at": c.get("created_at"),
            "resolved_at": c.get("resolved_at"),
            "client_meta": c.get("client_meta"),
        })
    ok({"comments": comments})


def add_comment(args):
    fk = args["file_key"]
    body = {"message": args["message"]}
    if "node_id" in args and args["node_id"]:
        body["client_meta"] = {"node_id": args["node_id"], "node_offset": {"x": 0, "y": 0}}
    data = api("POST", f"/v1/files/{fk}/comments", body)
    ok({"id": data.get("id"), "message": data.get("message"), "created_at": data.get("created_at")})


TOOLS = {
    "file_info": file_info,
    "get_node": get_node,
    "export_image": export_image,
    "list_comments": list_comments,
    "add_comment": add_comment,
}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print("Commands:", ", ".join(TOOLS))
        print("Usage: figma.py <command> '{\"file_key\":\"KEY\"}'")
        sys.exit(0)

    cmd = sys.argv[1]
    if cmd not in TOOLS:
        fail(f"Unknown command: {cmd}. Available: {', '.join(TOOLS)}")

    raw = sys.argv[2] if len(sys.argv) > 2 else "{}"
    if raw == "-":
        raw = sys.stdin.read()
    try:
        args = json.loads(raw)
    except json.JSONDecodeError as e:
        fail(f"Invalid JSON: {e}")

    TOOLS[cmd](args)
