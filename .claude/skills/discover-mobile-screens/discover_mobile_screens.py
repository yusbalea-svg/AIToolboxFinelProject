"""
Discover the screens of the Android app that is open on a device / emulator by tapping through
it (over ADB), using ATID Studio. Each new screen is saved as a context file.

Usage:
  python discover_mobile_screens.py --max-screens 10
  python discover_mobile_screens.py --status      # keep waiting for / report the running crawl
  python discover_mobile_screens.py --stop        # stop the running crawl

The crawl runs inside ATID Studio. This script waits up to --wait seconds (default 90), then
returns; run it again with --status to keep waiting. The default "rules" mode uses no LLM.
"""
import argparse

# ---------------------------------------------------------------------------
# ATID Studio client - shared by the ATID extraction skills.
# Talks to the ATID Studio app running on this computer. No token is needed:
# ATID Studio accepts these calls only from this computer, and only while a
# student is logged in to it. Standard library only (any Python 3.8+).
# ---------------------------------------------------------------------------
import json
import os
import socket
import sys
import time
import urllib.error
import urllib.request

AGENT_HEADERS = {"X-ATID-Agent": "1", "Accept": "application/json"}
NOT_RUNNING = (
    "ATID Studio is not running on this computer.\n"
    'Tell the student: "Please open ATID Studio (double-click run_studio.bat), log in, then ask me again."'
)
TIMED_OUT = "ATID Studio did not answer in time. It may still be working; check its log, then try again."


class StudioError(Exception):
    """A problem the agent should explain to the student in plain words (no stack trace)."""

    def __init__(self, message, exit_code=1):
        super().__init__(message)
        self.exit_code = exit_code


def load_dotenv():
    """Loads KEY=VALUE lines from the project's .env (current folder or a parent, up to the
    repository root) without overriding variables that are already set."""
    folder = os.path.abspath(os.getcwd())
    while True:
        path = os.path.join(folder, ".env")
        if os.path.isfile(path):
            with open(path, "r", encoding="utf-8-sig") as fh:
                for line in fh:
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    key, value = line.split("=", 1)
                    key = key.strip()
                    if key.startswith("export "):
                        key = key[7:].strip()
                    value = value.strip()
                    if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
                        value = value[1:-1]
                    os.environ.setdefault(key, value)
            return path
        parent = os.path.dirname(folder)
        if parent == folder or os.path.isdir(os.path.join(folder, ".git")):
            return None
        folder = parent


def studio_url():
    return os.environ.get("ATID_STUDIO_URL", "http://127.0.0.1:9000").rstrip("/")


def call_studio(method, path, body=None, timeout=120):
    """Sends one request to ATID Studio and returns the JSON reply."""
    data = None
    headers = dict(AGENT_HEADERS)
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(studio_url() + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as res:
            return json.loads(res.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as e:
        try:
            detail = json.loads(e.read().decode("utf-8")).get("detail")
        except Exception:
            detail = None
        if e.code == 401:
            raise StudioError(
                (detail or "ATID Studio refused the request.") + "\n"
                'Tell the student: "Please log in to ATID Studio in the browser, then ask me again."',
                3,
            )
        raise StudioError(detail or f"ATID Studio returned HTTP {e.code}.", 1 if e.code >= 500 else 4)
    except (socket.timeout, TimeoutError):
        raise StudioError(TIMED_OUT, 1)
    except urllib.error.URLError as e:
        if isinstance(e.reason, (socket.timeout, TimeoutError)):
            raise StudioError(TIMED_OUT, 1)
        raise StudioError(NOT_RUNNING, 2)
    except ConnectionError:
        raise StudioError(NOT_RUNNING, 2)


def check_studio():
    """Fails with a plain-language message unless ATID Studio is running and logged in."""
    try:
        info = call_studio("GET", "/api/system/agent-access", timeout=10)
    except StudioError as e:
        if "HTTP 404" in str(e):
            raise StudioError(
                "This ATID Studio version is too old for agent skills.\n"
                'Tell the student: "Please update ATID Studio (git pull), restart it, and ask me again."',
                4,
            )
        raise
    if not info.get("allowed"):
        raise StudioError(
            (info.get("message") or "ATID Studio refused the request.") + "\n"
            'Tell the student: "Please open ATID Studio, log in, then ask me again."',
            3,
        )


def output_dir(path):
    """Absolute output folder. The server adds the web/ mobile/ database/ api/ subfolder."""
    return os.path.abspath(path or "context")


def show_path(path):
    """A saved file path, relative to the current folder when it is inside it."""
    if not path:
        return "(not saved)"
    try:
        rel = os.path.relpath(path)
        return path if rel.startswith("..") else rel.replace(os.sep, "/")
    except ValueError:
        return path


def llm_settings(provider=None, model=None):
    """AI mode only: the provider, model and API key, read from the environment / .env."""
    env_keys = {"openai": ["OPENAI_API_KEY"], "anthropic": ["ANTHROPIC_API_KEY"],
                "gemini": ["GEMINI_API_KEY", "GOOGLE_API_KEY"]}
    provider = (provider or os.environ.get("ATID_LLM_PROVIDER") or "").strip().lower()
    if not provider:
        provider = next((p for p, names in env_keys.items() if any(os.environ.get(n) for n in names)), "")
    if provider not in env_keys:
        raise StudioError(
            "AI mode needs an LLM provider (openai, anthropic or gemini). Set ATID_LLM_PROVIDER in the "
            "project's .env, or use the default rules mode (no LLM needed).", 4)
    key = os.environ.get("ATID_LLM_API_KEY") or next(
        (os.environ[n] for n in env_keys[provider] if os.environ.get(n)), "")
    if not key:
        raise StudioError(
            f"AI mode needs an API key. Add ATID_LLM_API_KEY (or {env_keys[provider][0]}) to the project's "
            ".env file (never to a skill or test file), or use the default rules mode.", 4)
    return {"llm_provider": provider, "llm_model": model or os.environ.get("ATID_LLM_MODEL") or None,
            "llm_api_key": key}


def wait_for_crawl(kind, wait_seconds, rerun_hint):
    """Polls /api/context/<kind>/crawl/status, printing progress, until the crawl ends or
    `wait_seconds` pass. Returns the last status."""
    deadline = time.monotonic() + max(0, wait_seconds)
    last_line = ""
    while True:
        st = call_studio("GET", f"/api/context/{kind}/crawl/status", timeout=15).get("crawl") or {}
        state = st.get("state", "idle")
        line = f"  [{state}] {st.get('screensFound', 0)}/{st.get('maxScreens', '?')} screens"
        if st.get("currentAction"):
            line += f" - {st['currentAction']}"
        if line != last_line:
            print(line, flush=True)
            last_line = line
        if state not in ("pending", "running"):
            return st
        if time.monotonic() >= deadline:
            print(f"\nThe crawl is still running in ATID Studio. To keep waiting, run:\n  {rerun_hint}")
            return st
        time.sleep(3)


def report_crawl(st):
    state = st.get("state", "idle")
    if state == "idle":
        print("No crawl has run since ATID Studio started.")
        return
    screens = st.get("screens") or []
    if state == "error":
        print(f"\nThe crawl failed: {st.get('error') or 'unknown error'}")
    elif state in ("completed", "stopped"):
        print(f"\nCrawl {state}: {len(screens)} screen(s) found.")
    for s in screens:
        where = s.get("url") or s.get("activity") or ""
        print(f"  {s.get('index', '?')}. {s.get('title', '?')}  ({where})  ->  {show_path(s.get('savedPath'))}")
    if screens and state != "running":
        print("\nRead the saved files above; they are the source of truth for locators and screen names.")


def run(main):
    """Runs a skill's main() and turns every failure into a short message and an exit code."""
    try:
        load_dotenv()
        main()
    except StudioError as e:
        print(f"ERROR: {e}")
        sys.exit(e.exit_code)
    except KeyboardInterrupt:
        print("Cancelled.")
        sys.exit(130)
    except Exception as e:
        print(f"ERROR: unexpected {type(e).__name__}: {e}")
        sys.exit(1)
# ---------------------------------------------------------------------------
# End of ATID Studio client
# ---------------------------------------------------------------------------

MAX_SCREENS_CAP = 25


def main():
    ap = argparse.ArgumentParser(description="Crawl the open Android app and save each screen via ATID Studio.")
    ap.add_argument("--device", help="ADB device id (default: the only connected device)")
    ap.add_argument("--max-screens", type=int, default=10, help=f"Stop after this many screens (1-{MAX_SCREENS_CAP}, default 10)")
    ap.add_argument("--settle", type=float, default=1.5, help="Seconds to let the screen settle after each tap (default 1.5)")
    ap.add_argument("--mode", choices=["rules", "ai"], default="rules",
                    help="rules = no LLM (default); ai = LLM helps with unclear steps (key from .env)")
    ap.add_argument("--llm-provider", choices=["openai", "anthropic", "gemini"], help="AI mode only")
    ap.add_argument("--llm-model", help="AI mode only (default: the provider's default model)")
    ap.add_argument("--output-dir", default="context", help="Context folder (default: context); files go to <folder>/mobile/")
    ap.add_argument("--format", choices=["yaml", "json"], default="yaml")
    ap.add_argument("--wait", type=int, default=90, help="Seconds to wait before returning (default 90)")
    ap.add_argument("--status", action="store_true", help="Report / keep waiting for the running crawl")
    ap.add_argument("--stop", action="store_true", help="Stop the running crawl")
    args = ap.parse_args()

    check_studio()
    rerun = f'python "{show_path(__file__)}" --status'

    if args.stop:
        res = call_studio("POST", "/api/context/mobile/crawl/stop")
        print("Stopping the crawl after its current step." if res.get("stopping") else "No crawl is running.")
        report_crawl(wait_for_crawl("mobile", 20, rerun))
        return

    if not args.status:
        if not call_studio("GET", "/api/context/devices", timeout=30).get("devices"):
            raise StudioError(
                "No Android device or emulator is connected.\n"
                'Tell the student: "Please start the emulator (or connect the phone with USB debugging on), '
                'open the app on its first screen, then ask me again."', 4)
        max_screens = max(1, min(args.max_screens, MAX_SCREENS_CAP))
        body = {
            "device_id": args.device,
            "engine_mode": args.mode,
            "max_screens": max_screens,
            "settle_seconds": min(10.0, max(0.3, args.settle)),
            "format": args.format,
            "save_to_disk": True,
            "output_directory": output_dir(args.output_dir),
        }
        if args.mode == "ai":
            body.update(llm_settings(args.llm_provider, args.llm_model))
        try:
            call_studio("POST", "/api/context/mobile/crawl/start", body, timeout=30)
        except StudioError as e:
            if "already running" in str(e):
                raise StudioError(f"A mobile crawl is already running in ATID Studio. Wait for it with:\n  {rerun}\n"
                                  "or stop it with --stop.", 4)
            raise
        print(f"Mobile crawl started (up to {max_screens} screens, {args.mode} mode)", flush=True)

    report_crawl(wait_for_crawl("mobile", args.wait, rerun))


if __name__ == "__main__":
    run(main)
