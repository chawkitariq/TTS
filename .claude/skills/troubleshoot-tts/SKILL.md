---
name: troubleshoot-tts
description: Diagnose and fix TTS dictation problems such as hotkey not reacting, nothing pasted, wrong language or translation, slow transcription, overlay missing, crash at startup, or Hugging Face 401/403 errors. Use when the user reports the dictation isn't working as expected.
---

# Troubleshoot TTS

Start with evidence, not guesses:

1. `python scripts/check_setup.py`
2. Last lines of the log for the background instance: `gemma_dictee.log` (next to the script).
   Each dictation logs `Recording...`, then `OK (<seconds>s) <text>`, `(too short)`,
   `(cancelled: another key was pressed)` or `Error: ...`.

| Symptom | Likely cause | Fix |
|---|---|---|
| No `Ready.` in log / no process | crash at load: missing package, gated model | Read the traceback in the log; follow `check_setup.py` hints |
| HTTP 401 | not logged in to Hugging Face | user runs `python -c "from huggingface_hub import login; login()"` |
| HTTP 403 | license not accepted for that model | user accepts it on the model page |
| `huggingface-cli` not recognized | renamed to `hf` in huggingface_hub 2.x | use `hf auth login`, or `python -c` / `python -m` forms |
| Hotkey does nothing in one app | that app runs as admin (UIPI) | run the script elevated, or use a non-admin app |
| Log shows `cancelled` | another key pressed while holding, or AltGr used | use **left** Alt, press nothing else |
| Recording logs but nothing pasted | focus changed / app blocks Ctrl+V | click the field first; check text in log |
| Output translated or in the wrong language | model guessed the language | set `GEMMA_LANG` (e.g. `French`) and restart |
| Very slow | E4B model, or CPU busy | use E2B; close heavy apps; short sentences (<30 s) |
| Two pills / double paste | two instances running | re-run `installer.ps1` (kills and restarts the one instance) |

After any code change, restart the background instance with `installer.ps1`. Ask the user
to retry with their voice, since you can't press the hotkey yourself.
