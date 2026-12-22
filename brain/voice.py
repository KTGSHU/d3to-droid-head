"""
D-3TO's voice: Piper text-to-speech, fully offline.
Audio is played with `aplay` (comes with Ubuntu's alsa-utils package).

Piper can only change SPEED, not pitch. To get a higher, lighter voice we
run Piper's audio through a pitch-shift afterward (see config.PITCH_SEMITONES).
"""
import re
import shutil
import subprocess

import numpy as np

import config


def fix_pronunciation(text):
    for word, spoken in config.PRONUNCIATIONS.items():
        text = re.sub(re.escape(word), spoken, text, flags=re.IGNORECASE)
    return text


def shift_pitch(samples, sample_rate, semitones):
    """Raise (positive) or lower (negative) the pitch without changing speed."""
    if not semitones:
        return samples
    import librosa   # imported here: it's slow to import, only needed if used
    floats = samples.astype(np.float32) / 32768.0
    shifted = librosa.effects.pitch_shift(floats, sr=sample_rate, n_steps=semitones)
    return (np.clip(shifted, -1.0, 1.0) * 32767).astype(np.int16)


class Voice:
    """Wraps one or more Piper voices. Loads config.DEFAULT_LANGUAGE's voice at
    startup; call set_language("ko") to switch -- the first switch to a new
    language loads it (a brief pause), every switch after that is instant
    because it stays cached."""

    def __init__(self, enabled=True, language=None):
        self.enabled = enabled
        self.voice = None
        self.syn_config = None
        self.language = language or config.DEFAULT_LANGUAGE
        self._voices = {}          # language code -> loaded PiperVoice
        self._syn_configs = {}     # language code -> SynthesisConfig
        self._warmed_up = set()    # language codes that already paid the pitch-shift startup cost
        if not enabled:
            print("[voice] speech turned off (--no-voice)")
            return

        self.can_play = shutil.which("aplay") is not None
        if not self.can_play:
            print("[voice] 'aplay' is missing (speech can still be saved to a file).")
            print("        Fix: sudo apt install alsa-utils")

        self._load(self.language)

    def _load(self, lang):
        """Load (or reuse from cache) the Piper voice for a language code.
        Returns True if a voice is now ready to use."""
        if lang in self._voices:
            self.voice = self._voices[lang]
            self.syn_config = self._syn_configs[lang]
            self.language = lang
            return True

        info = config.LANGUAGES.get(lang)
        if not info:
            print(f"[voice] No voice configured for language '{lang}' in config.LANGUAGES; "
                  f"staying on {config.LANGUAGES[self.language]['name']}.")
            return False

        model = info["voice_model"]
        if not model.exists():
            print(f"[voice] {info['name']} voice file not found: {model}")
            print("        Download it with:")
            print(f"        python3 -m piper.download_voices {model.stem} --data-dir {model.parent}")
            return False

        from piper import PiperVoice, SynthesisConfig   # imported here so a missing
        voice = PiperVoice.load(str(model))                # voice doesn't crash startup
        syn_config = SynthesisConfig(length_scale=config.VOICE_SPEED,
                                     volume=config.VOICE_VOLUME)
        self._voices[lang] = voice
        self._syn_configs[lang] = syn_config
        self.voice = voice
        self.syn_config = syn_config
        self.language = lang
        print(f"[voice] Loaded {info['name']} voice: {model.name}")

        if config.PITCH_SEMITONES and lang not in self._warmed_up:
            # First-ever pitch shift is slow to start up (~2s); do it now on
            # throwaway silence so that cost doesn't land on the first sentence.
            import warnings
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                shift_pitch(np.zeros(22050, dtype=np.int16), 22050, config.PITCH_SEMITONES)
            self._warmed_up.add(lang)

        return True

    def set_language(self, lang):
        """Switch which voice speak() uses next. Call this before speaking a
        reply in a different language than last time. Silently keeps the
        current voice if `lang` isn't configured or its model file is missing."""
        if not self.enabled:
            return
        self._load(lang)

    @property
    def ready(self):
        return self.voice is not None

    def _render(self, text):
        """Turn text into (samples, sample_rate), pitch-shifted if configured."""
        chunks = list(self.voice.synthesize(text, syn_config=self.syn_config))
        if not chunks:
            return None, None
        rate = chunks[0].sample_rate
        samples = np.concatenate([c.audio_int16_array for c in chunks])
        samples = shift_pitch(samples, rate, config.PITCH_SEMITONES)
        return samples, rate

    def speak(self, text):
        """Say `text` out loud. Waits until it's finished talking."""
        text = text.strip()
        if not text:
            return
        if not self.voice:
            print(f"[voice] (would say: {text})")
            return
        if not self.can_play:
            print(f"[voice] Can't play audio ('aplay' missing) — would say: {text}")
            return
        text = fix_pronunciation(text)

        try:
            samples, rate = self._render(text)
        except Exception as e:
            print(f"[voice] Couldn't generate speech: {e}")
            return
        if samples is None:
            return

        try:
            player = subprocess.Popen(
                ["aplay", "-q", "-t", "raw", "-f", "S16_LE", "-r", str(rate), "-c", "1"],
                stdin=subprocess.PIPE)
            player.stdin.write(samples.tobytes())
            player.stdin.close()
            player.wait()
        except BrokenPipeError:
            print("[voice] The audio player closed early — check your speakers/sound settings.")

    def save_wav(self, text, path):
        """Write speech to a .wav file instead of playing it (handy for testing)."""
        import wave
        samples, rate = self._render(fix_pronunciation(text))
        with wave.open(str(path), "wb") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(rate)
            wav_file.writeframes(samples.tobytes())
