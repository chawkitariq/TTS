@AGENTS.md

## Claude Code specifics

- Project skills: `/setup-tts` to install and configure, `/troubleshoot-tts` to diagnose.
- Long steps (model download, first load ~30 s) → run in the background, don't poll.
- Hugging Face login and license acceptance are the user's to do; give them the command
  and the link, then re-run `python scripts/check_setup.py`.
