# TTS: local push-to-talk dictation with Gemma 3n

Voice dictation for Windows that runs **100% locally**, powered by Google's **Gemma 3n**
multimodal model (`google/gemma-3n-E2B-it`) on the CPU. No cloud, no API key.

- **Hold Ctrl + left Alt** to record (floating pill with a red dot and live mic level).
- **Release** to transcribe ("Transcribing…") and paste the text into the focused field.
- AltGr is ignored, and pressing any other key while holding cancels the recording.
- Each recording is capped at 30 s (Gemma 3n audio limit).

## Requirements

- Windows 10/11
- Python 3.10+ (tested with 3.12)
- ~16 GB RAM recommended for E2B; a recent multi-core CPU (≈1–3 s per short sentence on a Ryzen 7 7700X)
- A free Hugging Face account (Gemma is a gated model)

## Quick start

Accept the Gemma license on https://huggingface.co/google/gemma-3n-E2B-it, then:

```powershell
python -m pip install -r requirements.txt huggingface_hub
python -c "from huggingface_hub import login; login()"   # read token, stored in your user profile
python scripts/check_setup.py                            # says what is missing, if anything
python gemma_dictee.py                                   # first run downloads ~10 GB; wait for "Ready."
```

- [Run at sign-in, change model or language, uninstall](.agents/skills/setup-tts/SKILL.md)
- [Troubleshooting](.agents/skills/troubleshoot-tts/SKILL.md)
- [Configuration variables](AGENTS.md#configuration)

## AI agents

Start at [AGENTS.md](AGENTS.md).

## License

Code under the [MIT License](LICENSE). The Gemma model weights are subject to the
[Gemma Terms of Use](https://ai.google.dev/gemma/terms).
