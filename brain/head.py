"""
Talks to the Arduino Mega over USB.

If the Mega isn't plugged in, D-3TO keeps working without movement
(it just prints what it *would* have done), so you can test the brain
and voice on their own.
"""
import threading
import time

import serial
from serial.tools import list_ports

import config


def find_port():
    """Look for something that looks like an Arduino (Elegoo Megas use a CH340 chip)."""
    candidates = []
    for p in list_ports.comports():
        text = f"{p.device} {p.description} {p.manufacturer or ''}".lower()
        if any(k in text for k in ("arduino", "ch340", "ch341", "wch", "mega")):
            candidates.insert(0, p.device)            # best guesses first
        elif "ttyusb" in text or "ttyacm" in text:
            candidates.append(p.device)
    return candidates[0] if candidates else None


class Head:
    def __init__(self, port=None, baud=None, enabled=True):
        self.ser = None
        self._pending = 0                 # commands sent but not finished yet
        self._lock = threading.Lock()
        self._ready = threading.Event()
        if not enabled:
            print("[head] movement turned off (--no-head)")
            return

        port = port or config.SERIAL_PORT or find_port()
        if not port:
            print("[head] No Arduino found. Carrying on without movement.")
            print("       (Plugged in? Did you remove brltty and join the dialout group?)")
            return
        try:
            self.ser = serial.Serial(port, baud or config.BAUD_RATE, timeout=0.2)
        except serial.SerialException as e:
            print(f"[head] Couldn't open {port}: {e}")
            if "Permission denied" in str(e):
                print("       Fix: sudo usermod -aG dialout $USER   then log out and back in.")
            self.ser = None
            return

        threading.Thread(target=self._reader, daemon=True).start()
        # Opening the port restarts the Mega; wait for it to say READY.
        # If we missed READY (some boards don't restart), ask with PING instead.
        if not self._ready.wait(timeout=3):
            self.send("PING")
        if self._ready.wait(timeout=3):
            print(f"[head] Connected on {port}")
        else:
            print(f"[head] Opened {port} but never heard READY. Is d3to_head.ino uploaded?")

    @property
    def connected(self):
        return self.ser is not None

    @property
    def busy(self):
        return self._pending > 0

    def _reader(self):
        """Background thread: reads replies from the Mega."""
        while True:
            ser = self.ser
            if ser is None:          # close() was called
                break
            try:
                raw = ser.readline()
            except (serial.SerialException, OSError, TypeError, AttributeError):
                if self.ser is not None:          # not a normal close = cable pulled
                    print("[head] Lost connection to the Arduino.")
                    self.ser = None
                break
            line = raw.decode(errors="replace").strip()
            if not line:
                continue
            if line.startswith("READY"):
                self._ready.set()
            elif line.startswith("OK") or line.startswith("ERR"):
                self._ready.set()            # any answer means it's alive
                with self._lock:
                    self._pending = max(0, self._pending - 1)
                if line.startswith("ERR"):
                    print(f"[head] {line}")

    def send(self, command, only_if_idle=False):
        """Send a command like "NOD". Returns right away; the head moves on its own.
        only_if_idle=True skips it if the head is still doing something else."""
        command = command.strip().upper()
        if not self.ser:
            print(f"[head] (would do: {command})")
            return False
        if only_if_idle and self.busy:
            return False
        try:
            with self._lock:
                self._pending += 1
            self.ser.write((command + "\n").encode())
            return True
        except (serial.SerialException, OSError) as e:
            print(f"[head] Send failed: {e}")
            return False

    def wait_until_idle(self, timeout=10):
        end = time.time() + timeout
        while self.busy and self.ser and time.time() < end:
            time.sleep(0.05)

    def close(self):
        if self.ser:
            self.send("CENTER")
            self.wait_until_idle(3)
            ser, self.ser = self.ser, None
            ser.close()
