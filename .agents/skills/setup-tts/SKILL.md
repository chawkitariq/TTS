---
name: setup-tts
description: Install, configure and start the TTS project (local push-to-talk dictation with Gemma 3n on Windows). Use when the user asks to install, set up, run, enable autostart, switch model (E2B/E4B) or change the dictation language.
---

# Set up TTS

Read `AGENTS.md` first for architecture and gotchas.

## Steps

1. **Diagnose:** `python scripts/check_setup.py`. Fix only what it reports as FAIL.
2. **Dependencies** (if any package FAILs):
   `python -m pip install -r requirements.txt huggingface_hub`
3. **Hugging Face access** (if login or model access FAILs). These are the user's actions.
   Never ask for, type, or store their token.
   - Login FAIL → ask them to run in their terminal:
     `python -c "from huggingface_hub import login; login()"` with a *read* token from
     https://huggingface.co/settings/tokens
   - Access FAIL (HTTP 403) → ask them to accept the license on
     `https://huggingface.co/<model>`.
   - Re-run step 1 after they confirm.
4. **Warm the cache** (first time only, ~10 GB, run in background with a long timeout):
   `python -c "from transformers import AutoProcessor, Gemma3nForConditionalGeneration as G; m='google/gemma-3n-E2B-it'; AutoProcessor.from_pretrained(m); G.from_pretrained(m)"`
5. **Start:**
   - Try it in a console: `python gemma_dictee.py` → wait for `Ready.`
   - Or background + autostart at sign-in: `powershell -ExecutionPolicy Bypass -File .\installer.ps1`,
     then wait ~30 s and check the end of `gemma_dictee.log` for `Ready.`
6. Tell the user: hold **Ctrl + left Alt**, speak, release. The pill shows REC, then "Transcribing…".
   You can't test the hotkey or the microphone yourself, so say that the real test is theirs.

## Options

- Better accuracy: set `GEMMA_MODEL=google/gemma-3n-E4B-it` (license must be accepted on that page too; ~2× slower).
- Force the output language: `GEMMA_LANG=French` (empty means the language spoken).
- For the background instance, set the variable persistently for the user
  (`[Environment]::SetEnvironmentVariable('GEMMA_LANG','French','User')` in the
  user's own terminal) and re-run `installer.ps1`.

## Uninstall

Delete `Gemma Dictee.lnk` from `shell:startup`, then stop the `pythonw.exe` whose command line
contains `gemma_dictee.py`.
