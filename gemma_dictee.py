"""Dictée vocale locale avec Gemma 3n (façon Whisper).

Maintenir le raccourci (par défaut Ctrl+Alt+Espace) : enregistre.
Relâcher : transcrit avec Gemma 3n et colle le texte dans le champ actif.
Ctrl+C dans la console pour quitter.
"""
import os
import sys
import threading
import time

# Sans console (pythonw) : journaliser dans un fichier à côté du script
if sys.stdout is None or sys.executable.lower().endswith("pythonw.exe"):
    _log = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gemma_dictee.log"),
                "a", encoding="utf-8", buffering=1)
    sys.stdout = sys.stderr = _log

import keyboard
import numpy as np
import pyperclip
import sounddevice as sd
import torch
from transformers import AutoProcessor, Gemma3nForConditionalGeneration

MODEL_ID = os.environ.get("GEMMA_MODEL", "google/gemma-3n-E2B-it")  # ou google/gemma-3n-E4B-it
HOTKEY = os.environ.get("GEMMA_HOTKEY", "ctrl+alt+space")
LANG = os.environ.get("GEMMA_LANG", "français")
SR = 16000
MAX_SECONDS = 30  # l'encodeur audio de Gemma 3n gère ~30 s par requête

PROMPT = (
    f"Transcris exactement cet audio en {LANG}, avec la ponctuation. "
    "Réponds uniquement avec la transcription, sans commentaire."
)

print(f"Chargement de {MODEL_ID} sur CPU (premier lancement : téléchargement)…")
torch.set_num_threads(os.cpu_count() or 8)
processor = AutoProcessor.from_pretrained(MODEL_ID)
model = Gemma3nForConditionalGeneration.from_pretrained(
    MODEL_ID, torch_dtype=torch.bfloat16, device_map="cpu"
).eval()

frames: list[np.ndarray] = []
recording = threading.Event()
busy = threading.Lock()


level = [0.0]


def _callback(indata, _frames, _time, status):
    if recording.is_set():
        frames.append(indata[:, 0].copy())
        level[0] = float(np.sqrt(np.mean(indata[:, 0] ** 2)))


# ---------- Overlay visuel (pastille flottante en bas de l'écran) ----------
import queue
import tkinter as tk

ui_q: "queue.Queue[str]" = queue.Queue()
W, H = 220, 44
BG, KEY = "#1e1e22", "#010101"

root = tk.Tk()
root.overrideredirect(True)
root.attributes("-topmost", True)
root.attributes("-transparentcolor", KEY)
root.attributes("-alpha", 0.95)
root.configure(bg=KEY)
sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
root.geometry(f"{W}x{H}+{(sw - W) // 2}+{sh - H - 90}")
cv = tk.Canvas(root, width=W, height=H, bg=KEY, highlightthickness=0)
cv.pack()

# Ne jamais voler le focus du champ actif + traversable par la souris
import ctypes
root.update_idletasks()
_hwnd = ctypes.windll.user32.GetParent(root.winfo_id())
_ex = ctypes.windll.user32.GetWindowLongW(_hwnd, -20)
ctypes.windll.user32.SetWindowLongW(_hwnd, -20, _ex | 0x08000000 | 0x00000080 | 0x00000020)


def _pill():
    r = H // 2
    cv.create_oval(0, 0, H, H, fill=BG, outline=BG)
    cv.create_oval(W - H, 0, W, H, fill=BG, outline=BG)
    cv.create_rectangle(r, 0, W - r, H, fill=BG, outline=BG)


state = {"mode": "hidden", "t": 0, "bars": [0.0] * 14}
root.withdraw()


def _draw():
    cv.delete("all")
    _pill()
    m = state["mode"]
    if m == "rec":
        blink = "#ff4d4d" if (state["t"] // 8) % 2 == 0 else "#a83232"
        cv.create_oval(16, 16, 28, 28, fill=blink, outline="")
        bars = state["bars"]
        bars.pop(0)
        bars.append(min(1.0, level[0] * 12))
        for i, v in enumerate(bars):
            x = 42 + i * 8
            h = 4 + v * 26
            cv.create_rectangle(x, H / 2 - h / 2, x + 4, H / 2 + h / 2, fill="#e8e8ee", outline="")
        cv.create_text(W - 18, H / 2, text="REC", fill="#ff4d4d", anchor="e",
                       font=("Segoe UI", 9, "bold"))
    elif m == "busy":
        for i in range(3):
            phase = (state["t"] // 5 - i) % 3 == 0
            c = "#8ab4ff" if phase else "#4a5a7a"
            cv.create_oval(22 + i * 14, 17, 32 + i * 14, 27, fill=c, outline="")
        cv.create_text(76, H / 2, text="Transcription…", fill="#e8e8ee", anchor="w",
                       font=("Segoe UI", 10))


def _tick():
    try:
        while True:
            m = ui_q.get_nowait()
            state["mode"] = m
            if m == "hidden":
                root.withdraw()
            else:
                state["bars"] = [0.0] * 14
                root.deiconify()
                root.attributes("-topmost", True)
    except queue.Empty:
        pass
    if state["mode"] != "hidden":
        state["t"] += 1
        _draw()
    root.after(33, _tick)


stream = sd.InputStream(samplerate=SR, channels=1, dtype="float32", callback=_callback)
stream.start()


def transcribe(audio: np.ndarray) -> str:
    messages = [{
        "role": "user",
        "content": [
            {"type": "audio", "audio": audio},
            {"type": "text", "text": PROMPT},
        ],
    }]
    inputs = processor.apply_chat_template(
        messages, add_generation_prompt=True, tokenize=True,
        return_dict=True, return_tensors="pt",
    ).to(model.device, dtype=model.dtype)
    n = inputs["input_ids"].shape[-1]
    with torch.inference_mode():
        out = model.generate(**inputs, max_new_tokens=256, do_sample=False)
    return processor.decode(out[0][n:], skip_special_tokens=True).strip()


def paste(text: str):
    old = pyperclip.paste()
    pyperclip.copy(text)
    time.sleep(0.05)
    keyboard.send("ctrl+v")
    time.sleep(0.2)
    pyperclip.copy(old)


def start():
    if busy.locked() or recording.is_set():
        return
    frames.clear()
    recording.set()
    ui_q.put("rec")
    print("🎙  Enregistrement…", flush=True)


def stop():
    if not recording.is_set():
        return
    recording.clear()
    audio = np.concatenate(frames) if frames else np.zeros(0, np.float32)
    if len(audio) < SR * 0.3:
        ui_q.put("hidden")
        print("(trop court)")
        return
    audio = audio[: SR * MAX_SECONDS]
    ui_q.put("busy")

    def job():
        with busy:
            try:
                t = time.time()
                text = transcribe(audio)
                print(f"✔ ({time.time() - t:.1f}s) {text}")
            except Exception as e:
                print("Erreur :", e)
                text = ""
            ui_q.put("hidden")
            if text:
                paste(text + " ")

    threading.Thread(target=job, daemon=True).start()


def cancel():
    if recording.is_set():
        recording.clear()
        frames.clear()
        ui_q.put("hidden")
        print("(annulé : autre touche)")


# Maintenir Ctrl gauche/droit + Alt GAUCHE (AltGr est ignoré : il simule Ctrl+Alt
# sur un clavier français). Une autre touche pendant l'appui annule (raccourcis type Ctrl+Alt+Suppr).
CTRL = {"ctrl", "left ctrl", "right ctrl"}
pressed: set[str] = set()
combo_dirty = [False]


def _on_key(e: keyboard.KeyboardEvent):
    name = (e.name or "").lower()
    is_ctrl = name in CTRL
    is_lalt = name == "alt" and not getattr(e, "is_keypad", False) and e.scan_code == 56 and name != "alt gr"
    if e.event_type == keyboard.KEY_DOWN:
        if name in ("alt gr", "right alt"):
            combo_dirty[0] = True
        if is_ctrl or is_lalt:
            pressed.add("ctrl" if is_ctrl else "alt")
            if pressed == {"ctrl", "alt"} and not combo_dirty[0]:
                start()
        else:
            if name != "alt":
                combo_dirty[0] = True
                cancel()
    else:  # KEY_UP
        if is_ctrl or name == "alt":
            pressed.discard("ctrl" if is_ctrl else "alt")
            if recording.is_set():
                stop()
        if not pressed:
            combo_dirty[0] = False


keyboard.hook(_on_key)
HOTKEY = "Ctrl+Alt (gauche)"

print(f"Prêt. Maintiens {HOTKEY} pour dicter. Ctrl+C pour quitter.")
root.after(33, _tick)
try:
    root.mainloop()
except KeyboardInterrupt:
    pass
stream.stop()
