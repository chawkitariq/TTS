---
name: troubleshoot-tts
description: Diagnose and fix TTS dictation problems such as hotkey not reacting, nothing pasted, wrong language or translation, slow transcription, overlay missing, crash at startup, or Hugging Face 401/403 errors. Use when the user reports the dictation isn't working as expected.
---

# Troubleshoot TTS

Start with evidence, not guesses:

1. `python scripts/check_setup.py --json`. If something fails, do its `next_step` first (only the user
   can when `human` is true).
2. Read the last lines of `gemma_dictee.log` (repo root, background instance only; a console run prints
   the same lines). It contains dictated text, so keep it private. Each dictation logs `Recording...`,
   then `OK (<seconds>s) <text>`, `(too short)`, `(cancelled: another key was pressed)` or `Error: ...`.
3. Match the symptom:

| Symptom | Likely cause | Fix |
|---|---|---|
| No `Ready.` in log / no process | crash at load: missing package, gated model | read the traceback in the log, then follow step 1 |
| HTTP 401 | not logged in to Hugging Face | `hf-login` step of `check_setup.py` (user) |
| HTTP 403 | logged in, license not accepted for that model | `model-access` step of `check_setup.py` (user) |
| `huggingface-cli` not recognized | renamed to `hf` in huggingface_hub 2.x | `hf auth login` (user), or the `python -c` / `python -m` forms |
| Hotkey does nothing in one app | that app runs as admin (UIPI) | run the script elevated, or use a non-admin app |
| Log shows `cancelled` | another key pressed while holding, or AltGr used | use **left** Alt, press nothing else |
| Recording logs but nothing pasted | focus changed / app blocks Ctrl+V | click the field first; check the text in the log |
| Output translated or in the wrong language | model guessed the language | set `GEMMA_LANG` (`setup-tts` → Change model or language) |
| Very slow | E4B model, or CPU busy | use E2B; close heavy apps; short sentences (<30 s) |
| Two pills / double paste | two instances running (`background-instances` in step 1, or a console run) | stop the console run; re-run `installer.ps1` (kills and restarts the background one) |

After any code change, restart the background instance with `installer.ps1`, then ask the user to
retry with their voice.
