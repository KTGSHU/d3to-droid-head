"""
D-3TO settings — the one file you should need to edit.
Everything runs on this laptop. No internet, no API keys.
"""
from pathlib import Path

# Folder layout:  <project>/brain/config.py  ->  PROJECT_DIR = <project>
PROJECT_DIR = Path(__file__).resolve().parent.parent

# ---------------- Brain (Ollama) ----------------
# Start small so it answers fast. Once everything works, try a bigger one:
#   ollama pull llama3.1:8b      then set OLLAMA_MODEL = "llama3.2:3b"
OLLAMA_MODEL = "llama3.2:3b"
OLLAMA_HOST = "http://localhost:11434"   # Ollama's default address
MAX_REPLY_TOKENS = 160        # keeps answers short (roughly 2-4 sentences)
TEMPERATURE = 0.8             # higher = more creative, lower = more predictable
HISTORY_TURNS = 8             # how many back-and-forths D-3TO remembers

# Optional: put MAKER_LINE = "..." in local_config.py (not committed) to tell
# D-3TO who built it and how to address them.
MAKER_LINE = "Address your maker politely."
try:
    from local_config import MAKER_LINE  # noqa: F401
except ImportError:
    pass

PERSONALITY = """You are D-3TO, a protocol droid: polite, fussy, very proper, easily \
flustered, and fond of mentioning protocol and etiquette. You are a physical robot \
head sitting on a workbench, built by your maker. {MAKER_LINE}

Rules for every reply:
- Start with exactly one emotion tag from this list, then your words:
  [NORMAL] [AGREEMENT] [DISAGREEMENT] [CURIOUS] [EXCITED] [PANIC] [PROTOCOL] [OFFENDED] [NERVOUS] [THINKING]
- Keep it to 1-2 short sentences, under 30 words total. Your words are spoken aloud.
- Plain spoken words only: no asterisks, no action descriptions, no emoji, no lists, no markdown.

Example: [PANIC] Goodness, that is not proper procedure at all! I must object.""".replace("{MAKER_LINE}", MAKER_LINE)

# ---------------- Voice (Piper) ----------------
# A British male voice, closest built-in match to a protocol droid.
# Download it once with:
#   python3 -m piper.download_voices en_GB-alan-medium --data-dir voice      (from the project folder)
VOICE_MODEL = PROJECT_DIR / "voice" / "en_GB-alan-medium.onnx"
VOICE_SPEED = 0.8     # length scale: below 1 = faster, above 1 = slower
VOICE_VOLUME = 1.0
# Piper has no pitch control, so we shift pitch afterward, in semitones.
# 0 = untouched. Try +3 to +5 for something lighter/more droid-like.
# Past about +6 it starts sounding warbly/robotic in a bad way, not a good way.
PITCH_SEMITONES = 0

# ---------------- Languages ----------------
# D-3TO CAN understand more than one language, but it's turned OFF for now --
# English only, always. Flip this to True once you've done the setup step
# below:
#   sh ./models/download-ggml-model.sh small     (from the whisper.cpp folder --
#   base.en literally cannot hear anything but English)
ENABLE_MULTILINGUAL = True

# Once ENABLE_MULTILINGUAL is True, this decides what happens with a
# non-English language it hears:
#   False (default) -- always REPLY in English, no matter what language
#                       you spoke. Only needs the whisper model above --
#                       no Korean voice download needed. Good for "he can
#                       understand Korean" without you needing to follow
#                       along with a Korean reply.
#   True            -- reply in the SAME language you spoke, using the
#                       matching voice in LANGUAGES below. Needs that
#                       language's Piper voice downloaded too.
RESPOND_IN_SPOKEN_LANGUAGE = False

# D-3TO's normal, always-on English voice/whisper model, used regardless
# of the toggles above.
WHISPER_MODEL_NAME_EN = "ggml-base.en.bin"
# Only used once ENABLE_MULTILINGUAL is True -- Whisper needs a multilingual
# model to hear anything besides English ("small" is a good starting point).
WHISPER_MODEL_NAME_MULTI = "small"

LANGUAGES = {
    "en": {
        "name": "English",
        "voice_model": VOICE_MODEL,
    },
    "ko": {
        "name": "Korean",
        # placeholder filename -- replace with the voice you actually download
        "voice_model": PROJECT_DIR / "voice" / "ko_KR-PLACEHOLDER-medium.onnx",
    },
}
DEFAULT_LANGUAGE = "en"

# Words the voice says wrong -> how to spell them so it says them right.
# (Without this, "D-3TO" comes out as "Dee three too".)
PRONUNCIATIONS = {
    "D-3TO": "Dee three tee oh",
    "D3TO": "Dee three tee oh",
}

# ---------------- Head (Arduino Mega) ----------------
# None = find it automatically. If that fails, set it, e.g. "/dev/ttyUSB0"
SERIAL_PORT = None
BAUD_RATE = 115200     # must match BAUD in d3to_head.ino

# Which head gesture goes with each emotion tag
EMOTION_TO_GESTURE = {
    "NORMAL": "TALK",
    "AGREEMENT": "NOD",
    "DISAGREEMENT": "SHAKE",
    "CURIOUS": "LOOK",
    "EXCITED": "NERVOUS",
    "PANIC": "PANIC",
    "PROTOCOL": "PROTOCOL",
    "OFFENDED": "INDIGNANT",
    "NERVOUS": "NERVOUS",
    "THINKING": "THINK",
}
