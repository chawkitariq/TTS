# AGENTS.md

Single source of instructions for any AI coding agent working on this repo.
`CLAUDE.md` only imports this file.
Human-facing docs are in [README.md](README.md).

## What this is

A single-file Windows app: **local push-to-talk dictation** with Google's **Gemma 3n**
(audio-capable multimodal LLM) via Hugging Face `transformers`, running on **CPU**.

Flow: hold **Ctrl + left Alt** → `sounddevice` records 16 kHz mono → release →
`Gemma3nForConditionalGeneration.generate()` with an audio + text chat prompt →
text pasted into the focused field (clipboard + `Ctrl+V`, previous clipboard restored).
A `tkinter` overlay (floating pill) shows *recording* / *transcribing* state.

## Files

| File | Role |
|---|---|
| `gemma_dictee.py` | The whole app: model load, audio capture, hotkey hook, overlay, transcription, paste |
| `installer.ps1` | Creates a Startup-folder shortcut that runs the script with `pythonw.exe` (no console) and (re)starts it |
| `scripts/check_setup.py` | Read-only diagnostics: Python, packages, mic, Hugging Face login and Gemma access |
| `requirements.txt` | Python dependencies |
| `.agents/skills/` | [Agent Skills](https://agentskills.io): `setup-tts` (install / configure), `troubleshoot-tts` (diagnose problems). `.claude/skills/` only holds links to them. If your agent doesn't load skills, read the `SKILL.md` directly |

## Setup (agent checklist)

1. `python --version` → 3.10+ required. `huggingface-cli` no longer exists in
   `huggingface_hub` 2.x (it is `hf`); if `hf` isn't on PATH yet, use `python -c …` / `python -m …`.
2. `python -m pip install -r requirements.txt huggingface_hub`
3. Run `python scripts/check_setup.py`. It reports exactly what is missing.
4. **Gemma is gated.** These steps need the human (never ask for, type or store their token):
   - accept the license at https://huggingface.co/google/gemma-3n-E2B-it (and `…-E4B-it` if used)
   - log in: `python -c "from huggingface_hub import login; login()"`
   - HTTP **401** = not logged in · HTTP **403** = logged in but license not accepted
   - then re-run `python scripts/check_setup.py`
5. First load downloads ~10 GB into the HF cache (`%USERPROFILE%\.cache\huggingface`);
   later loads take ~30 s. Run it in the background / with a long timeout, don't poll.
6. Console run: `python gemma_dictee.py` (waits for "Ready."). Background + autostart:
   `powershell -ExecutionPolicy Bypass -File .\installer.ps1`.

## Configuration

Environment variables read at startup: `GEMMA_MODEL` (default `google/gemma-3n-E2B-it`,
alt `google/gemma-3n-E4B-it`: more accurate, ~2× slower), `GEMMA_LANG` (empty = keep the
spoken language; e.g. `French` forces it). Constants in the script: `SR=16000`,
`MAX_SECONDS=30` (Gemma 3n audio window).

## Gotchas (learned the hard way)

- **GPU:** PyTorch on Windows only accelerates NVIDIA (CUDA). AMD/Intel GPUs → CPU.
  The code pins `device_map="cpu"`, `bfloat16`. If adding CUDA support, gate it on
  `torch.cuda.is_available()`.
- **pythonw:** `sys.stdout` is `None` without a console; the script redirects stdout/stderr
  to `gemma_dictee.log` (git-ignored). Keep that block **before** any import that prints.
- **Hotkey:** implemented with a raw `keyboard.hook`, not `add_hotkey`. Left Alt only
  (scan code 56); **AltGr** emits Ctrl+Alt on many European layouts and must not trigger.
  Any other key while held cancels (so Ctrl+Alt+Del, Ctrl+Alt+T… don't record).
- **Elevated windows:** a non-admin process can't see keys in admin windows (UIPI).
- **Overlay must never take focus**, or the paste lands in the wrong window: it uses
  `WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW | WS_EX_TRANSPARENT`. Tk is touched only from the
  main thread; other threads post states to `ui_q`.
- **Restarting the background instance:** re-run `installer.ps1` (it kills the
  `pythonw.exe` whose command line contains `gemma_dictee.py`). Don't kill other pythonw.
- **Testing without a mic/human:** you cannot press the hotkey. Validate the model path
  with a synthetic array (`np.random.randn(16000*2)*0.01`) through `transcribe()`-like
  code; expect empty or junk text on noise. Say so; real dictation needs the user.

## Conventions

- Code, comments, docs and logs in **English**.
- Keep it a single dependency-light script; no frameworks.
- Never commit tokens, `.log` files, or personal e-mails. Commit with the GitHub
  `noreply` address configured in the repo (`git config user.email`).
