---
name: setup-tts
description: Install, configure, start or uninstall the TTS project (local push-to-talk dictation with Gemma 3n on Windows). Use when the user asks to install, set up, run, enable autostart, switch model (E2B/E4B), change the dictation language or remove it.
---

# Set up TTS

Run everything from the repo root. Rules and configuration values: `AGENTS.md`.

## Install and start

1. **Diagnose:** `python scripts/check_setup.py --json`. Exit 0 → go to step 3.
2. **Fix only the `fail` entries**, then repeat step 1. Do each `next_step` yourself when `human` is
   false; pass it to the user and wait when `human` is true. For the login they need a *read* token from
   https://huggingface.co/settings/tokens, typed in their own terminal, never given to you.
3. **Warm the cache** (first time only, ~10 GB, in the background with a long timeout):
   `python -c "from transformers import AutoProcessor, Gemma3nForConditionalGeneration as G; m='google/gemma-3n-E2B-it'; AutoProcessor.from_pretrained(m); G.from_pretrained(m)"`
   (replace the id if `GEMMA_MODEL` is set). Success: exit 0.
4. **Start**, one of:
   - In a console: `python gemma_dictee.py`, wait for `Ready.`
   - In the background, now and at every sign-in:
     `powershell -ExecutionPolicy Bypass -File .\installer.ps1`, wait ~30 s, then check that
     `gemma_dictee.log` ends with `Ready.`
5. **Hand over:** tell the user to hold **Ctrl + left Alt**, speak, release. The pill shows REC, then
   "Transcribing…". The real test is theirs.

## Change model or language

1. Pick the value of `GEMMA_MODEL` or `GEMMA_LANG` in `AGENTS.md` → Configuration.
2. For a new model, run `python scripts/check_setup.py --json --model <model>`, then step 3 above with its id.
3. Set the variable:
   - Console run: in that shell, e.g. `$env:GEMMA_LANG = 'French'`.
   - Background instance: persistently, in the user's own terminal, e.g.
     `[Environment]::SetEnvironmentVariable('GEMMA_LANG','French','User')`.
4. Restart: rerun the console command, or `installer.ps1` from a terminal opened after the change (a
   process inherits the variables of the terminal that starts it).

## Uninstall

1. Delete `Gemma Dictee.lnk` from the `shell:startup` folder.
2. Stop the `pythonw.exe` whose command line contains `gemma_dictee.py`, and no other.
