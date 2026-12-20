"""D3TO droid head: coordinates ElevenLabs speech with Arduino head movements.

Set your own key before running (never commit it):
    export ELEVENLABS_API_KEY=...
    export ELEVENLABS_VOICE_ID=...   # optional, any voice from your ElevenLabs library
"""
import os
import serial
import time
import threading
from queue import Queue

from elevenlabs import generate, play, Voice, VoiceSettings
from elevenlabs import set_api_key


class D3TOController:
    def __init__(self, com_port='COM3', baud_rate=9600):
        api_key = os.environ.get("ELEVENLABS_API_KEY")
        if not api_key:
            raise SystemExit("Set ELEVENLABS_API_KEY first.")
        set_api_key(api_key)

        self.voice = Voice(
            voice_id=os.environ.get("ELEVENLABS_VOICE_ID", "z4DxJkTSKE6EZ2uxB0lz"),
            settings=VoiceSettings(
                stability=0.85,
                similarity_boost=0.65,
                style=0.35,
                use_speaker_boost=True
            )
        )

        # Arduino serial link
        try:
            self.arduino = serial.Serial(com_port, baud_rate, timeout=1)
            time.sleep(2)  # wait for the Arduino to reset
            print("Arduino connection established")
        except Exception as e:
            print(f"Error connecting to Arduino: {str(e)}")
            self.arduino = None

        self.action_queue = Queue()
        self.running = True
        self.process_thread = threading.Thread(target=self._process_actions)
        self.process_thread.start()

    def _send_movement_command(self, command):
        if self.arduino:
            try:
                self.arduino.write(command.encode())
                time.sleep(0.1)
            except Exception as e:
                print(f"Error sending command to Arduino: {str(e)}")

    def _generate_and_play_speech(self, text):
        try:
            audio = generate(text=text, voice=self.voice, model="eleven_multilingual_v2")
            play(audio)
        except Exception as e:
            print(f"Error generating speech: {str(e)}")

    def _generate_speech(self, text):
        try:
            return generate(text=text, voice=self.voice, model="eleven_multilingual_v2")
        except Exception as e:
            print(f"Error generating speech: {str(e)}")
            return None

    def _process_actions(self):
        while self.running:
            if not self.action_queue.empty():
                action = self.action_queue.get()
                if action['type'] == 'speech':
                    self._generate_and_play_speech(action['text'])
                elif action['type'] == 'movement':
                    self._send_movement_command(action['command'])
                elif action['type'] == 'combined':
                    # Pre-generate speech so movement and audio start together
                    audio = self._generate_speech(action['text'])
                    if audio:
                        self._send_movement_command(action['command'])
                        play(audio)
            time.sleep(0.1)

    def speak_and_move(self, text, movement_type, movement_delay=0):
        movement_commands = {
            'dramatic_nod': '1',
            'emphatic_shake': '2',
            'curious_look': '3',
            'panic': '4',
            'protocol': '5',
            'indignant': '6',
            'nervous': '7',
            'contemplative': '8'
        }
        movement_timing = {
            'dramatic_nod': 0.2,
            'emphatic_shake': 0.1,
            'curious_look': 0.3,
            'panic': 0,
            'protocol': 0.4,
            'indignant': 0.1,
            'nervous': 0.2,
            'contemplative': 0.5
        }
        if movement_type in movement_commands:
            delay = movement_timing.get(movement_type, 0) + movement_delay
            self.action_queue.put({
                'type': 'combined',
                'text': text,
                'command': movement_commands[movement_type],
                'delay': delay
            })
        else:
            print(f"Unknown movement type: {movement_type}")

    def express_emotion(self, emotion, text):
        emotion_mappings = {
            'agreement': 'dramatic_nod',
            'disagreement': 'emphatic_shake',
            'curious': 'curious_look',
            'panic': 'panic',
            'formal': 'protocol',
            'offended': 'indignant',
            'nervous': 'nervous',
            'thinking': 'contemplative'
        }
        if emotion in emotion_mappings:
            self.speak_and_move(text, emotion_mappings[emotion])
        else:
            print(f"Unknown emotion: {emotion}")

    def cleanup(self):
        self.running = False
        if self.process_thread.is_alive():
            self.process_thread.join()
        if self.arduino:
            self.arduino.close()


if __name__ == "__main__":
    controller = D3TOController()  # change the COM port if needed
    try:
        test_phrases = [
            ('agreement', "Oh yes, I completely agree with that assessment!"),
            ('curious', "How fascinating! Please tell me more about that."),
            ('panic', "Oh my! This is catastrophic!"),
            ('formal', "Allow me to introduce myself properly."),
            ('offended', "I beg your pardon!"),
        ]
        for emotion, phrase in test_phrases:
            controller.express_emotion(emotion, phrase)
            time.sleep(3)
    finally:
        controller.cleanup()
