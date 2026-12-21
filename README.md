# TTS — dictée vocale locale avec Gemma 3n

Dictée façon Whisper, 100 % locale, propulsée par **Gemma 3n** (`google/gemma-3n-E2B-it`) sur CPU.

- **Maintenir Ctrl + Alt (gauche)** → enregistre (pastille rouge avec niveau du micro)
- **Relâcher** → transcription (« Transcription… »), puis le texte est collé dans le champ actif
- AltGr est ignoré ; une autre touche pendant l'appui annule l'enregistrement

## Installation

1. Python 3.12 et les dépendances :
   ```powershell
   pip install -r requirements.txt huggingface_hub
   ```
2. Accepter la licence sur https://huggingface.co/google/gemma-3n-E2B-it puis se connecter :
   ```powershell
   python -c "from huggingface_hub import login; login()"
   ```
3. Lancer au démarrage de Windows (et tout de suite) :
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\installer.ps1
   ```

## Réglages (variables d'environnement)

| Variable | Défaut | Rôle |
|---|---|---|
| `GEMMA_MODEL` | `google/gemma-3n-E2B-it` | `google/gemma-3n-E4B-it` = plus précis, ~2× plus lent |
| `GEMMA_LANG` | `français` | Langue de transcription |

Journal : `gemma_dictee.log`. Pour désactiver le démarrage auto, supprimer `Gemma Dictee` dans `shell:startup`.
