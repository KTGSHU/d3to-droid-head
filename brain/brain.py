"""
D-3TO's brain: a local language model running in Ollama.

reply() streams the answer back piece by piece so D-3TO can start
talking after the first sentence instead of waiting for the whole reply.
It yields:
    ("emotion", "PANIC")          once, at the start
    ("sentence", "Hello there.")  one per sentence, as they arrive
"""
import re

import ollama

import config

EMOTIONS = set(config.EMOTION_TO_GESTURE)

TAG_RE = re.compile(r"\[\s*([A-Za-z]+)\s*\]")        # [PANIC]
ACTION_RE = re.compile(r"\*[^*]*\*")                  # *adjusts posture*
SENTENCE_END_RE = re.compile(r"(?<=[.!?])[\"')\]]*\s+")  # end of a sentence + space

# Emoji ranges only -- NOT a blanket "keep ASCII only" filter. The old
# version of this used text.encode("ascii", "ignore"), which silently threw
# away every non-English character. That's invisible in English (no emoji
# in droid replies anyway) but would have deleted an entire Korean reply
# down to nothing. Caught while wiring up Korean support.
EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001FAFF"   # symbols, pictographs, emoticons, supplemental
    "\U00002600-\U000027BF"   # misc symbols & dingbats
    "\U0001F1E6-\U0001F1FF"   # regional indicators (flag emoji)
    "]+",
    flags=re.UNICODE,
)


def clean_for_speech(text):
    """Remove emotion tags, *actions*, markdown and emoji so only words get spoken.
    Works on any language/script -- it only strips known emoji ranges, not
    anything outside plain ASCII."""
    text = ACTION_RE.sub(" ", text)
    text = TAG_RE.sub(" ", text)
    text = re.sub(r"[*_#`~>|]", " ", text)
    text = EMOJI_RE.sub(" ", text)
    return re.sub(r"\s+", " ", text).strip()


class Brain:
    def __init__(self, model=None):
        self.model = model or config.OLLAMA_MODEL
        self.client = ollama.Client(host=config.OLLAMA_HOST)
        self.history = []

    def check(self):
        """Make sure Ollama is running and the model is downloaded.
        Returns None if all good, otherwise a message explaining what to do."""
        try:
            installed = [m.model for m in self.client.list().models]
        except Exception:
            return ("Can't reach Ollama. Is it running? Try:  systemctl status ollama\n"
                    "(If it isn't installed yet, see README.md, step 4.)")
        wanted = self.model if ":" in self.model else self.model + ":latest"
        if wanted not in installed:
            return (f"The model '{self.model}' isn't downloaded yet. Run:\n"
                    f"    ollama pull {self.model}")
        return None

    def reset(self):
        self.history = []

    def _messages(self, user_text, language_name="English"):
        recent = self.history[-config.HISTORY_TURNS * 2:]
        system = config.PERSONALITY
        if language_name != "English":
            system += (f"\n\nThe person just spoke to you in {language_name}. "
                       f"Reply only in {language_name} -- same emotion tag format, "
                       f"same personality, just in {language_name} instead of English.")
        return ([{"role": "system", "content": system}]
                + recent + [{"role": "user", "content": user_text}])

    def reply(self, user_text, language_name="English"):
        stream = self.client.chat(
            model=self.model,
            messages=self._messages(user_text, language_name),
            stream=True,
            keep_alive="30m",         # keep the model loaded between questions
            options={"num_predict": config.MAX_REPLY_TOKENS,
                     "temperature": config.TEMPERATURE},
        )
        pieces = (chunk.message.content or "" for chunk in stream)

        full = []

        def remember(pieces):
            for p in pieces:
                full.append(p)
                yield p

        yield from parse_stream(remember(pieces))

        # Save this exchange so D-3TO remembers the conversation
        self.history.append({"role": "user", "content": user_text})
        self.history.append({"role": "assistant", "content": "".join(full).strip()})


def parse_stream(pieces):
    """Turn a stream of text bits into one ("emotion", X) then ("sentence", s) events.
    Kept separate from Brain so it can be tested without Ollama."""
    buf = ""
    emotion = None

    for piece in pieces:
        buf += piece

        if emotion is None:
            stripped = buf.lstrip()
            # Skip over any *action* the model put before the tag
            while stripped.startswith("*"):
                end = stripped.find("*", 1)
                if end == -1:
                    break
                stripped = stripped[end + 1:].lstrip()
            if stripped.startswith("*") and len(stripped) < 60:
                continue                    # an *action* is still arriving
            m = TAG_RE.match(stripped)
            if m:
                tag = m.group(1).upper()
                emotion = tag if tag in EMOTIONS else "NORMAL"
                buf = stripped[m.end():]
                yield ("emotion", emotion)
            elif (stripped and not stripped.startswith("[")) or len(stripped) > 20:
                emotion = "NORMAL"          # the model forgot the tag; that's OK
                yield ("emotion", emotion)
            else:
                continue                    # still waiting to see if a tag is coming

        # Hand out every complete sentence we have so far
        while True:
            m = SENTENCE_END_RE.search(buf)
            if not m:
                break
            sentence, buf = buf[:m.end()], buf[m.end():]
            sentence = clean_for_speech(sentence)
            if sentence:
                yield ("sentence", sentence)

    if emotion is None:
        yield ("emotion", "NORMAL")
    last = clean_for_speech(buf)
    if last:
        yield ("sentence", last)
