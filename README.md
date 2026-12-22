# TTS — local push-to-talk dictation with Gemma 3n

Whisper-style voice dictation for Windows that runs **100% locally**, powered by
Google's **Gemma 3n** multimodal model (`google/gemma-3n-E2B-it`) on the CPU.
No cloud, no API key.

- **Hold Ctrl + left Alt** → records (floating pill with a red dot and live mic level)
- **Release** → transcribes ("Transcribing…"), then pastes the text into the focused field
- AltGr is ignored, and pressing any other key while holding cancels the recording

## Requirements

- Windows 10/11
- Python 3.10+ (tested with 3.12)
- ~16 GB RAM recommended for E2B; a recent multi-core CPU (≈1–3 s per short sentence on a Ryzen 7 7700X)
- A free Hugging Face account (Gemma is a gated model)

## Setup

1. Install the dependencies:
   ```powershell
   pip install -r requirements.txt huggingface_hub
   ```
2. Accept the Gemma license on https://huggingface.co/google/gemma-3n-E2B-it, then log in
   with a read token (stored in your user profile, never in this repo):
   ```powershell
   python -c "from huggingface_hub import login; login()"
   ```
3. Try it in a console:
   ```powershell
   python gemma_dictee.py
   ```
4. Optional — run it in the background at every Windows sign-in (and start it now):
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\installer.ps1
   ```

The first run downloads the model (~10 GB) into the Hugging Face cache.

## Configuration (environment variables)

| Variable | Default | Purpose |
|---|---|---|
| `GEMMA_MODEL` | `google/gemma-3n-E2B-it` | Use `google/gemma-3n-E4B-it` for better accuracy (~2× slower) |
| `GEMMA_LANG` | *(empty: language spoken)* | Force an output language, e.g. `French` |

## Notes

- Background runs log to `gemma_dictee.log` next to the script.
- To disable autostart, delete the `Gemma Dictee` shortcut in `shell:startup` and end `pythonw.exe` in Task Manager.
- If the hotkey does nothing inside an elevated (admin) window, run the script elevated too.
- Each recording is capped at 30 s (Gemma 3n audio limit).

## For AI agents

Works with any AI coding agent: instructions live in [AGENTS.md](AGENTS.md) and skills in
`.agents/skills/`. `CLAUDE.md` and `.claude/skills/` only point to them, for Claude Code. Run `python scripts/check_setup.py` to diagnose a setup.

## License

Code under the [MIT License](LICENSE). The Gemma model weights are subject to the
[Gemma Terms of Use](https://ai.google.dev/gemma/terms).
