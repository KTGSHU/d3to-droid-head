# D-3TO droid head

A 3D-printed protocol droid head that listens, thinks, talks back and moves, all offline on one laptop. No cloud services and no internet connection once it's set up.

```
Microphone -> whisper.cpp -> Ollama (LLM) -> Piper (TTS) -> Speakers
                                 |
                                 v
                    Arduino Mega -> servos + eye LEDs
```

## Status (October 2026)

- **Working end to end:** push-to-talk voice in, local LLM reply, spoken answer, and a matching head gesture.
- **In tuning:** a slower, more dramatic gesture firmware (global speed and drama dials, pitch and roll range narrowed to 70-110 degrees) is written but not yet compiled and uploaded.
- **Not done yet:** wake word (push-to-talk for now; openWakeWord is the plan), voice cloning, a body.
- **Optional:** hearing other languages with a multilingual Whisper model while always answering in English. Wired in but switched off and untested.

**The code for this offline version isn't in this repo yet.** It lives on the build laptop and will be added here. The `v1-2024/` folder holds the first, cloud-voice version, kept for reference.

## Hardware

- **Brain:** a Linux laptop (CPU only, no discrete GPU)
- **Movement:** Arduino Mega 2560 and three MG996R servos (yaw, pitch, roll) on a 3-axis neck
- **Eyes:** 6 LEDs, 3 per eye, with 220 ohm resistors
- **Servo power:** separate 5-6 V supply with its ground tied to the Arduino. Never power the servos from the Arduino's 5 V pin or USB: the board browns out and resets.
- **Mic and speaker:** the laptop's own

| Signal | Mega pin |
|---|---|
| Yaw servo | 9 |
| Pitch servo | 10 |
| Roll servo | 11 |
| Left eye LEDs | 2, 3, 4 |
| Right eye LEDs | 5, 6, 7 |

Tested safe limits: yaw 0-180 degrees, pitch and roll 70-110 degrees, all centered at 90.

## Software

| Piece | Tool |
|---|---|
| Speech to text | whisper.cpp (`base.en`) |
| Brain | Ollama with `llama3.1:8b` (`llama3.2:3b` is a faster fallback) |
| Text to speech | Piper, `en_GB-alan-medium` at speed 0.8 |
| Laptop to Arduino | Python with pyserial, 115200 baud |

The LLM starts every reply with an emotion tag, and each tag maps to a gesture, so the head reacts to what it's saying.

## Arduino commands

Over serial at 115200 baud:

```
NOD  SHAKE  LOOK  PANIC  PROTOCOL  INDIGNANT  NERVOUS  THINK  TALK
CENTER              look straight ahead
POS y p r           absolute angles, e.g. POS 90 90 90
EYES ON | EYES OFF | BLINK
HELP                list commands
```

Two dials at the top of the sketch tune the feel without rewriting gestures: `SPEED_SCALE` (higher is slower) and `DRAMA_SCALE` (bigger movements).

## Lessons learned

- Give servos their own power supply and tie the grounds together.
- Close the Arduino Serial Monitor before Python connects; only one program can hold the port.
- On Ubuntu, remove `brltty` if it grabs the Arduino's USB port, and add yourself to the `dialout` group.
- SAPI5 and eSpeak sounded choppy; Piper was the keeper.
- Tune movement by watching the real hardware, then adjust the two dials.

## v1 (2024, retired)

The `v1-2024/` folder is the first version: an Arduino sketch with 8 gestures, a Python script that used a cloud text-to-speech service, and a browser voice simulator. It's kept for reference and isn't maintained. See `v1-2024/README.md`.

## License

MIT. The printed head and neck brackets are other makers' models and aren't included.
