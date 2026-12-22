"""
Push-to-talk D-3TO: talk to it with your voice.

    cd brain
    source ../.venv/bin/activate
    python talk.py --no-head      (no Arduino needed)
    python talk.py                (with the head moving)

Press Enter to start recording, talk, press Enter again to stop.
You can also just type a message instead and press Enter.
Type  quit  to exit.
"""
import argparse
import os
import re
import signal
import subprocess

import config
from brain import Brain
from head import Head
from voice import Voice
from main import Mouth, respond

# Built-in laptop microphone (card 0, device 4 from `arecord -l`)
MIC_DEVICE = "plughw:0,4"

WHISPER_CLI = str(config.PROJECT_DIR / "whisper.cpp" / "build" / "bin" / "whisper-cli")
# English-only by default (config.ENABLE_MULTILINGUAL = False). Flip that
# switch in config.py once you've downloaded the multilingual model and a
# Korean voice -- see the comment above ENABLE_MULTILINGUAL there.
_WHISPER_MODEL_NAME = (config.WHISPER_MODEL_NAME_MULTI if config.ENABLE_MULTILINGUAL
                        else config.WHISPER_MODEL_NAME_EN)
WHISPER_MODEL = str(config.PROJECT_DIR / "whisper.cpp" / "models" / f"ggml-{_WHISPER_MODEL_NAME}.bin")
WAV_PATH = str(config.PROJECT_DIR / "last_heard.wav")

# whisper.cpp prints a line like "auto-detected language: ko (p = 0.98)" to
# stderr when you don't pin it to one language with -l.
LANG_RE = re.compile(r"auto-detected language:\s*([a-z]{2})")


def record():
    """Record from the mic until Enter is pressed. Returns True if we got audio."""
    if os.path.exists(WAV_PATH):
        os.remove(WAV_PATH)
    proc = subprocess.Popen(
        ["arecord", "-q", "-D", MIC_DEVICE, "-f", "S16_LE", "-r", "16000", "-c", "1", WAV_PATH])
    try:
        input("  (listening... press Enter when you're done talking) ")
    finally:
        proc.send_signal(signal.SIGINT)   # lets arecord finish the file properly
        proc.wait()
    return os.path.exists(WAV_PATH) and os.path.getsize(WAV_PATH) > 4000


def transcribe():
    """Turn the recording into text with whisper.cpp. Returns (text, lang_code),
    e.g. ("Hello there", "en") or, once ENABLE_MULTILINGUAL is on, ("안녕하세요", "ko").
    lang_code is "en" if it couldn't be detected (or nothing came out), and is
    always "en" while ENABLE_MULTILINGUAL is off."""
    whisper_lang = "auto" if config.ENABLE_MULTILINGUAL else "en"
    result = subprocess.run(
        [WHISPER_CLI, "-m", WHISPER_MODEL, "-f", WAV_PATH, "-l", whisper_lang, "-nt", "-np", "-t", "8"],
        capture_output=True, text=True)
    if result.returncode != 0:
        print("[ears] whisper had a problem:")
        print(result.stderr[-500:])
        return "", "en"
    text = re.sub(r"\[[^\]]*\]|\([^)]*\)", " ", result.stdout)   # drop [BLANK_AUDIO] etc.
    text = re.sub(r"\s+", " ", text).strip()
    if not config.ENABLE_MULTILINGUAL:
        return text, "en"
    m = LANG_RE.search(result.stderr)
    lang = m.group(1) if m else "en"
    return text, lang


def main():
    parser = argparse.ArgumentParser(description="Talk to D-3TO")
    parser.add_argument("--no-head", action="store_true", help="don't use the Arduino")
    parser.add_argument("--no-voice", action="store_true", help="don't speak out loud")
    args = parser.parse_args()

    for path in (WHISPER_CLI, WHISPER_MODEL):
        if not os.path.exists(path):
            print(f"[ears] Can't find {path}")
            return

    print("Starting D-3TO...")
    brain = Brain()
    problem = brain.check()
    if problem:
        print("[brain] " + problem)
        return

    head = Head(enabled=not args.no_head)
    voice = Voice(enabled=not args.no_voice)
    mouth = Mouth(voice, head)

    print("\nD-3TO is ready.")
    print("Press Enter to talk, or type a message. Type 'quit' to exit.\n")
    head.send("BLINK")
    mouth.say("D-3TO, online and listening.")
    mouth.end_of_reply()
    mouth.wait()

    try:
        while True:
            try:
                typed = input("> ").strip()
            except EOFError:
                break
            if typed.lower() in ("quit", "exit", "bye"):
                break
            if typed:
                text, lang = typed, "en"       # typed input is assumed English
            else:
                if not record():
                    print("  (I didn't get any audio. Is the mic right in talk.py?)")
                    continue
                text, lang = transcribe()
                if not text:
                    print("  (I didn't catch that. Try again a little louder.)")
                    continue
            lang_info = config.LANGUAGES.get(lang, config.LANGUAGES["en"])
            if not typed:
                if config.ENABLE_MULTILINGUAL:
                    print(f"You said ({lang_info['name']}): {text}")
                else:
                    print(f"You said: {text}")
            voice.set_language(lang)
            respond(brain, head, mouth, text, language_name=lang_info["name"])
    except KeyboardInterrupt:
        print()
    finally:
        mouth.say("Goodbye. Do try to stay out of trouble.")
        mouth.end_of_reply()
        mouth.wait()
        head.close()


if __name__ == "__main__":
    main()
