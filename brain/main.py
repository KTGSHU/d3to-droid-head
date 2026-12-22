"""
D-3TO — fully local version.
Type to D-3TO; it thinks (Ollama), talks (Piper), and moves (Arduino).

Run it from the brain folder:
    cd brain
    source ../.venv/bin/activate
    python main.py

Options:
    python main.py --no-head     test without the Arduino plugged in
    python main.py --no-voice    text only, no speaking

While chatting:
    /move NOD     send any head command straight to the Arduino
    /say hello    make D-3TO say exactly what you type
    /reset        forget the conversation so far
    quit          exit
"""
import argparse
import queue
import threading

import config
from brain import Brain
from head import Head
from voice import Voice


class Mouth:
    """Speaks sentences one after another in the background, so D-3TO can keep
    thinking up sentence #2 while it's still saying sentence #1."""

    def __init__(self, voice, head):
        self.voice = voice
        self.head = head
        self.q = queue.Queue()
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        first = True
        while True:
            sentence = self.q.get()
            try:
                if sentence is None:        # marks the end of one reply
                    first = True
                    continue
                if not first:
                    # a small "talking" head move between sentences, if the head is free
                    self.head.send("TALK", only_if_idle=True)
                first = False
                self.voice.speak(sentence)
            except Exception as e:
                print(f"[voice] Problem speaking: {e}")
            finally:
                self.q.task_done()

    def say(self, sentence):
        self.q.put(sentence)

    def end_of_reply(self):
        self.q.put(None)

    def wait(self):
        self.q.join()


def respond(brain, head, mouth, user_text, language_name="English"):
    print("D-3TO: ", end="", flush=True)
    try:
        for kind, value in brain.reply(user_text, language_name):
            if kind == "emotion":
                head.send(config.EMOTION_TO_GESTURE.get(value, "TALK"))
                print(f"({value.lower()}) ", end="", flush=True)
            else:
                print(value + " ", end="", flush=True)
                mouth.say(value)
    except Exception as e:
        print(f"\n[brain] Something went wrong talking to Ollama: {e}")
        mouth.say("Oh dear. I seem to be having a malfunction.")
    print()
    mouth.end_of_reply()
    mouth.wait()               # finish talking before asking for the next question


def main():
    parser = argparse.ArgumentParser(description="Run D-3TO locally")
    parser.add_argument("--no-head", action="store_true", help="don't use the Arduino")
    parser.add_argument("--no-voice", action="store_true", help="don't speak out loud")
    args = parser.parse_args()

    print("Starting D-3TO...")
    brain = Brain()
    problem = brain.check()
    if problem:
        print("[brain] " + problem)
        return

    head = Head(enabled=not args.no_head)
    voice = Voice(enabled=not args.no_voice)
    mouth = Mouth(voice, head)

    print(f"[brain] Using {brain.model}")
    print("\nD-3TO is ready. Type a message (or 'quit').\n")
    head.send("BLINK")
    mouth.say("D-3TO, online and at your service.")
    mouth.end_of_reply()
    mouth.wait()

    try:
        while True:
            try:
                text = input("You: ").strip()
            except EOFError:
                break
            if not text:
                continue
            low = text.lower()
            if low in ("quit", "exit", "bye"):
                break
            if low == "/reset":
                brain.reset()
                print("(conversation forgotten)")
                continue
            if low.startswith("/move "):
                if head.send(text[6:]):
                    print(f"(sent {text[6:].strip().upper()})")
                continue
            if low.startswith("/say "):
                mouth.say(text[5:])
                mouth.end_of_reply()
                mouth.wait()
                continue
            respond(brain, head, mouth, text)
    except KeyboardInterrupt:
        print()
    finally:
        mouth.say("Goodbye. Do try to stay out of trouble.")
        mouth.end_of_reply()
        mouth.wait()
        head.close()


if __name__ == "__main__":
    main()
