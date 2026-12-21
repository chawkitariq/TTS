"""Read-only setup diagnostics for TTS (Gemma 3n dictation).

Usage: python scripts/check_setup.py [--model google/gemma-3n-E2B-it]
Exit code 0 if everything needed is OK, 1 otherwise. Never prints secrets.
"""
import argparse
import importlib
import os
import subprocess
import sys

ok_all = True


def report(ok: bool, label: str, hint: str = ""):
    global ok_all
    ok_all &= ok
    print(f"[{'OK ' if ok else 'FAIL'}] {label}" + (f"\n       -> {hint}" if hint and not ok else ""))


p = argparse.ArgumentParser()
p.add_argument("--model", default=os.environ.get("GEMMA_MODEL", "google/gemma-3n-E2B-it"))
args = p.parse_args()

report(sys.version_info >= (3, 10), f"Python {sys.version.split()[0]}", "Install Python 3.10+")
report(sys.platform == "win32", f"Platform {sys.platform}", "Hotkey, overlay and installer are Windows-only")

for mod in ["torch", "transformers", "timm", "librosa", "sounddevice", "keyboard", "pyperclip", "numpy", "huggingface_hub"]:
    try:
        m = importlib.import_module(mod)
        report(True, f"{mod} {getattr(m, '__version__', '')}")
    except Exception as e:
        report(False, f"{mod} missing ({e.__class__.__name__})",
               "python -m pip install -r requirements.txt huggingface_hub")

try:
    import transformers
    from transformers import Gemma3nForConditionalGeneration  # noqa: F401
    report(True, "transformers has Gemma3n")
except Exception:
    report(False, "transformers lacks Gemma3n", "python -m pip install -U \"transformers>=4.53\"")

try:
    import torch
    print(f"[INFO] torch device: {'cuda' if torch.cuda.is_available() else 'cpu'} "
          f"(script uses CPU), threads={os.cpu_count()}")
except Exception:
    pass

try:
    import sounddevice as sd
    dev = sd.query_devices(kind="input")
    report(True, f"Microphone: {dev['name']}")
except Exception as e:
    report(False, "No default input device", f"Plug in / enable a microphone ({e})")

try:
    from huggingface_hub import HfApi, get_token, hf_hub_download
    if not get_token():
        report(False, "Hugging Face login",
               'User must run: python -c "from huggingface_hub import login; login()"')
    else:
        report(True, f"Hugging Face login ({HfApi().whoami()['name']})")
        try:
            hf_hub_download(args.model, "config.json")
            report(True, f"Access to {args.model}")
        except Exception as e:
            code = getattr(getattr(e, "response", None), "status_code", "?")
            report(False, f"Access to {args.model} (HTTP {code})",
                   f"User must accept the license at https://huggingface.co/{args.model}")
except Exception as e:
    report(False, "huggingface_hub check failed", str(e))

running = subprocess.run(
    ["powershell", "-NoProfile", "-Command",
     "Get-CimInstance Win32_Process -Filter \"Name='pythonw.exe'\" | "
     "Where-Object { $_.CommandLine -like '*gemma_dictee.py*' } | Measure-Object | % Count"],
    capture_output=True, text=True).stdout.strip() if sys.platform == "win32" else "0"
print(f"[INFO] Background instances running: {running or 0}")
startup = os.path.join(os.environ.get("APPDATA", ""), r"Microsoft\Windows\Start Menu\Programs\Startup\Gemma Dictee.lnk")
print(f"[INFO] Autostart shortcut: {'present' if os.path.exists(startup) else 'absent'}")

print("\nAll required checks passed." if ok_all else "\nSome checks failed (see -> hints).")
sys.exit(0 if ok_all else 1)
