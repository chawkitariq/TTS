# AGENTS.md

Single-file Windows app for local push-to-talk dictation: Google's Gemma 3n (audio-capable
multimodal LLM) through Hugging Face `transformers`, on CPU.

## Map

| Path | What | Read when |
|---|---|---|
| `gemma_dictee.py` | The whole app: model load, audio capture, hotkey hook, overlay, transcription, paste | Changing behavior |
| `scripts/check_setup.py` | Read-only diagnostics, human or JSON output | Reading a check's exact meaning |
| `installer.ps1` | Creates the Startup-folder shortcut (`pythonw.exe`, no console) and (re)starts the app | Changing autostart |
| `requirements.txt` | Python dependencies | Changing dependencies |
| `.agents/skills/setup-tts/SKILL.md` | Procedure: install, start, autostart, change model or language, uninstall | The user wants it installed, configured or removed |
| `.agents/skills/troubleshoot-tts/SKILL.md` | Procedure: symptom → cause → fix | Dictation misbehaves |
| `README.md` | Human overview, hardware requirements, licenses | Checking requirements |

If your agent doesn't load skills, read the `SKILL.md` files directly. `.claude/skills/` only links to them.

## Commands

Run from the repo root.

| Goal | Command | Success signal |
|---|---|---|
| Verify the setup | `python scripts/check_setup.py --json` | exit 0 and `"ok": true` |
| Syntax-check after an edit | `python -m py_compile gemma_dictee.py scripts/check_setup.py` | exit 0, no output |
| Run in a console (blocks until Ctrl+C) | `python gemma_dictee.py` | prints `Ready.` |
| Enable autostart and (re)start in the background | `powershell -ExecutionPolicy Bypass -File .\installer.ps1` | new `Ready.` line at the end of `gemma_dictee.log` |

`check_setup.py` exits 0 (all required checks pass), 1 (something failed) or 2 (bad arguments).
Each failed check has a `next_step`, and `human: true` when only the user can do it. Fields: `--help`.

The first model load downloads ~10 GB into `%USERPROFILE%\.cache\huggingface`; later loads take
~30 s. Run it in the background with a long timeout, don't poll.

## Architecture

Hold Ctrl + left Alt → `sounddevice` records 16 kHz mono → release →
`Gemma3nForConditionalGeneration.generate()` with an audio + text chat prompt → text pasted into
the focused field (clipboard + `Ctrl+V`, then the previous clipboard text is restored). A `tkinter`
overlay (floating pill) shows the *recording* / *transcribing* state.

## Configuration

Environment variables, read once at startup (restart the app after a change):

| Variable | Default | Effect |
|---|---|---|
| `GEMMA_MODEL` | `google/gemma-3n-E2B-it` | `google/gemma-3n-E4B-it` is more accurate, ~2× slower, and has its own license page to accept |
| `GEMMA_LANG` | empty: keep the spoken language | Forces the output language, e.g. `French` |

Constants in `gemma_dictee.py`: `SR=16000`, `MAX_SECONDS=30` (Gemma 3n audio window).

## Rules

**Always**
- Write code, comments, docs and logs in English.
- Keep the app a single dependency-light script, no frameworks.
- Commit with the GitHub `noreply` address configured in the repo (`git config user.email`).
- Tell the user that the real dictation test is theirs: an agent can't press the hotkey or speak.

**Human only**
- Accepting the Gemma license and logging in to Hugging Face.

**Never**
- Ask for, type or store the user's Hugging Face token.
- Commit tokens, `.log` files or personal e-mails.
- Kill a `pythonw.exe` whose command line doesn't contain `gemma_dictee.py`.

## Invariants when editing `gemma_dictee.py`

- **Log redirect first:** under `pythonw`, `sys.stdout` is `None`; the script redirects stdout/stderr
  to `gemma_dictee.log` (git-ignored). Keep that block before any import that prints.
- **Hotkey:** raw `keyboard.hook`, not `add_hotkey`. Left Alt only (scan code 56): AltGr emits
  Ctrl+Alt on many European layouts and must not trigger. Any other key while held cancels, so
  Ctrl+Alt+Del or Ctrl+Alt+T don't record.
- **Overlay never takes focus**, or the paste lands in the wrong window: keep
  `WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW | WS_EX_TRANSPARENT`.
- **Tk only from the main thread:** other threads post states to `ui_q`.
- **CPU pinned:** `device_map="cpu"`, `bfloat16`. PyTorch on Windows only accelerates NVIDIA (CUDA);
  AMD/Intel GPUs fall back to CPU. Gate any CUDA support on `torch.cuda.is_available()`.

## Traps

- Importing `gemma_dictee.py` loads the model, opens the microphone and hooks the keyboard. To test the
  model path without a mic, run `transcribe()`-like code on a synthetic array
  (`np.random.randn(16000*2)*0.01`); expect empty or junk text on noise, and say so.
- `gemma_dictee.log` contains the text of every background dictation: treat it as private.
- A non-admin process can't see keys typed in admin windows (UIPI).
- `huggingface-cli` no longer exists in `huggingface_hub` 2.x: it is `hf`. If `hf` isn't on PATH, use
  the `python -c` / `python -m` forms.

## Done when

1. `python -m py_compile gemma_dictee.py scripts/check_setup.py` exits 0.
2. `python scripts/check_setup.py --json` exits 0, or every remaining failure is reported to the user
   with its `next_step`.
3. After a change to the app, the background instance (if used) was restarted with `installer.ps1`
   and the user was asked to test with their voice.
