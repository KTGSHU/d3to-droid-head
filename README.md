# D-3TO droid head

An animatronic droid head that nods, shakes, looks around and talks. An Arduino drives three servos (yaw, pitch, roll) and LED eyes, and a Python script on a computer plays synthesized speech and sends movement commands over USB serial.

## Status

Prototype from late 2024. Head movements and eye LEDs work over serial. Syncing speech with movement was still being tuned, and the project has since moved to fully offline speech, which isn't in this repo yet.

## What's here

| File | What it does |
|---|---|
| `D3TO_Head_Control/D3TO_Head_Control.ino` | Servo calibration, manual control, 8 expressive movements (nod, shake, curious, panic, formal bow, indignant, nervous, thinking), LED eye test and a demo loop |
| `eye_leds/eye_leds.ino` | Minimal sketch that just lights the six eye LEDs |
| `d3to_controller.py` | Python: generates speech with ElevenLabs and sends a movement code to the Arduino at the same time |
| `voice_simulator.html` | Open in a browser: tune a fussy-robot voice with the browser's built-in speech (pitch, rate, stutter, dramatic level) |

## Wiring (Arduino Uno or similar)

- Servos: yaw on pin 9, pitch on 10, roll on 11. Power servos from a separate 5-6 V supply with a shared ground.
- Eye LEDs: left eye on pins 2, 3, 4; right eye on 5, 6, 7 (each with a resistor).

## Running the voice controller

```bash
pip install pyserial elevenlabs
export ELEVENLABS_API_KEY=your_key_here
python3 d3to_controller.py
```

Change `com_port` in the script to your Arduino's port (for example `/dev/ttyACM0` on Linux). Keep the Arduino Serial Monitor closed while the script runs.

The script uses the older `elevenlabs` Python API (`generate`, `set_api_key`). Newer versions of that package changed the API, so pin an older version or update the calls.

## Known issues

- The Python script sends movement codes `1` to `8`, but the sketch's top-level menu treats `1` to `6` as test-menu items. Send `3` first to enter the movement menu (where `1` to `8` are the expressions), or change `handleCommand` to call the movements directly.
- The demo loop called movement functions that no longer existed. That's fixed here and the sketch passes a syntax check, but it hasn't been flashed to a board since.

## License

MIT. The 3D-printed head and gimbal used here are other makers' models and aren't included.
