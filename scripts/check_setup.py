"""Read-only setup diagnostics for TTS (Gemma 3n dictation).

Run from the repo root:
  python scripts/check_setup.py [--json] [--model google/gemma-3n-E2B-it]

Installs, changes and starts nothing, and never prints a token. Needs network
access for the Hugging Face checks.

Exit codes:
  0  every required check passed
  1  at least one check has status "fail"
  2  invalid command-line arguments

Statuses: ok, fail, skip (a check it depends on failed), info (never affects the
exit code). Each "fail" has a next step; "human" is true when only the user can do it.

--json prints one object on stdout:
  {"ok": bool, "model": str,
   "checks": [{"id": str, "status": str, "detail": str, "next_step": str|null, "human": bool}]}
"""
import argparse
import ast
import contextlib
import importlib
import json
import os
import re
import subprocess
import sys
from importlib import metadata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACKAGES = ["torch", "transformers", "timm", "accelerate", "librosa", "sounddevice",
            "keyboard", "pyperclip", "numpy", "huggingface_hub"]
PIP_FIX = "Run: python -m pip install -r requirements.txt huggingface_hub"
LOGIN_FIX = ('Ask the user to run in their own terminal: '
             'python -c "from huggingface_hub import login; login()"')
NETWORK_FIX = "Check the network connection to https://huggingface.co, then re-run this script"

checks: list[dict] = []


def redact(text) -> str:
    return re.sub(r"hf_\w+", "hf_[redacted]", str(text))


def add(id_: str, status: str, detail: str, next_step: str | None = None, human: bool = False):
    checks.append({"id": id_, "status": status, "detail": redact(detail),
                   "next_step": next_step, "human": human})


def is_ok(id_: str) -> bool:
    return any(c["id"] == id_ and c["status"] == "ok" for c in checks)


def http_status(e: Exception):
    return getattr(getattr(e, "response", None), "status_code", None)


def check_base():
    add("python", *(("ok", sys.version.split()[0]) if sys.version_info >= (3, 10) else
                    ("fail", sys.version.split()[0], "Install Python 3.10+ and re-run with it")))
    if sys.platform == "win32":
        add("platform", "ok", sys.platform)
    else:
        add("platform", "fail", sys.platform,
            "Use a Windows 10/11 machine: hotkey, overlay and installer are Windows-only", True)
    try:
        with open(os.path.join(ROOT, "gemma_dictee.py"), encoding="utf-8") as f:
            ast.parse(f.read())
        add("app-syntax", "ok", "gemma_dictee.py parses")
    except (OSError, SyntaxError) as e:
        add("app-syntax", "fail", f"gemma_dictee.py: {e}", "Fix gemma_dictee.py at the reported line")


def check_packages():
    for mod in PACKAGES:
        try:
            importlib.import_module(mod)
        except Exception as e:
            add(f"package:{mod}", "fail", f"import failed ({e.__class__.__name__}: {e})", PIP_FIX)
            continue
        try:
            version = metadata.version(mod)
        except metadata.PackageNotFoundError:
            version = "version unknown"
        add(f"package:{mod}", "ok", version)

    if not (is_ok("package:transformers") and is_ok("package:torch")):
        add("gemma3n-support", "skip", "needs torch and transformers")
    else:
        try:
            from transformers import Gemma3nForConditionalGeneration  # noqa: F401
            add("gemma3n-support", "ok", "transformers has Gemma3n")
        except Exception as e:
            add("gemma3n-support", "fail", f"transformers lacks Gemma3n ({e.__class__.__name__})",
                'Run: python -m pip install -U "transformers>=4.53"')

    if is_ok("package:torch"):
        import torch
        device = "cuda" if torch.cuda.is_available() else "cpu"
        add("torch-device", "info", f"{device} available (the app uses CPU), threads={os.cpu_count()}")


def check_microphone():
    if not is_ok("package:sounddevice"):
        add("microphone", "skip", "needs sounddevice")
        return
    try:
        import sounddevice as sd
        add("microphone", "ok", sd.query_devices(kind="input")["name"])
    except Exception as e:
        add("microphone", "fail", f"no default input device ({e})",
            "Ask the user to plug in or enable a microphone and set it as the default input", True)


def check_hugging_face(model: str):
    if not is_ok("package:huggingface_hub"):
        add("hf-login", "skip", "needs huggingface_hub")
        add("model-access", "skip", "needs hf-login")
        return
    from huggingface_hub import HfApi, get_token
    try:
        if not get_token():
            add("hf-login", "fail", "not logged in", LOGIN_FIX, True)
        else:
            add("hf-login", "ok", f"logged in as {HfApi().whoami()['name']}")
    except Exception as e:
        if http_status(e) == 401:
            add("hf-login", "fail", "token rejected (HTTP 401)", LOGIN_FIX, True)
        else:
            add("hf-login", "fail", f"{e.__class__.__name__} (HTTP {http_status(e)})", NETWORK_FIX)
    if not is_ok("hf-login"):
        add("model-access", "skip", "needs hf-login")
        return
    try:
        HfApi().auth_check(model)
        add("model-access", "ok", model)
    except Exception as e:
        code = http_status(e)
        detail = f"{model}: {e.__class__.__name__} (HTTP {code})"
        if code in (401, 403) and e.__class__.__name__ == "GatedRepoError":
            add("model-access", "fail", detail,
                f"Ask the user to accept the license at https://huggingface.co/{model}", True)
        elif code in (401, 404) or isinstance(e, ValueError):
            add("model-access", "fail", detail, "Fix the model id in GEMMA_MODEL or --model")
        else:
            add("model-access", "fail", detail, NETWORK_FIX)


def check_background():
    if sys.platform != "win32":
        return
    try:
        count = subprocess.run(
            ["powershell", "-NoProfile", "-NonInteractive", "-Command",
             "Get-CimInstance Win32_Process -Filter \"Name='pythonw.exe'\" | "
             "Where-Object { $_.CommandLine -like '*gemma_dictee.py*' } | Measure-Object | % Count"],
            capture_output=True, text=True, timeout=30).stdout.strip() or "unknown"
    except (OSError, subprocess.TimeoutExpired):
        count = "unknown"
    add("background-instances", "info", count)
    startup = os.path.join(os.environ.get("APPDATA", ""),
                           r"Microsoft\Windows\Start Menu\Programs\Startup\Gemma Dictee.lnk")
    add("autostart-shortcut", "info", "present" if os.path.exists(startup) else "absent")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--json", action="store_true", help="print the result as one JSON object")
    p.add_argument("--model", default=os.environ.get("GEMMA_MODEL", "google/gemma-3n-E2B-it"),
                   help="model whose access is checked (default: GEMMA_MODEL, else google/gemma-3n-E2B-it)")
    args = p.parse_args()

    # Keep stdout clean: anything a library prints goes to stderr
    with contextlib.redirect_stdout(sys.stderr):
        check_base()
        check_packages()
        check_microphone()
        check_hugging_face(args.model)
        check_background()

    failed = [c for c in checks if c["status"] == "fail"]
    if args.json:
        print(json.dumps({"ok": not failed, "model": args.model, "checks": checks}, indent=2))
        return 1 if failed else 0

    sys.stdout.reconfigure(errors="backslashreplace")
    for c in checks:
        print(f"[{c['status'].upper():<4}] {c['id']}: {c['detail']}")
        if c["next_step"]:
            print(f"       -> {'HUMAN' if c['human'] else 'AGENT'}: {c['next_step']}")
    print(f"\n{len(failed)} check(s) failed: do each -> step, then re-run." if failed
          else "\nAll required checks passed.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
