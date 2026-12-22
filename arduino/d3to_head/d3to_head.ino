/*
  D-3TO Head Controller  (Arduino Mega)
  Commands come over USB, one per line, 115200 baud.
  Type HELP in the Serial Monitor (or arduino-cli monitor) to see them.
*/

#include <Servo.h>

// Servo pins, in the order YAW, PITCH, ROLL
const byte SERVO_PINS[3] = {9, 10, 11};

// Angles in degrees:          YAW  PITCH  ROLL
const int CENTER_ANGLE[3]  = { 90,  100,  100 };
// Pitch/roll tightened 5 degrees on each side (was 65-115 / +-25) --
// tested comfortable range turned out to be a bit less than the safe max.
const int MIN_ANGLE[3]     = {  0,   75,   90 };
const int MAX_ANGLE[3]     = {180,  120,  125 };

// --- Feel of the movement -----------------------------------------------
// SPEED_SCALE: multiplies every gesture's timing. >1 = slower overall.
//   1.25 = 20% slower (time and speed are inverses: 1 / 0.8 = 1.25)
// DRAMA_SCALE: multiplies how far each gesture swings. >1 = bigger movement.
// The two are sized together on purpose: 1.3 amplitude over 1.25 time is
// only ~4% faster peak speed than before, so bigger doesn't mean whippier.
// If it still looks too snappy on hardware, bring DRAMA_SCALE down first.
const float SPEED_SCALE = 1.25;
const float DRAMA_SCALE = 1.3;

// Direction flips. If NOD looks wrong (up instead of down), flip these.
const int YAW_RIGHT  =  1;
const int PITCH_DOWN = -1;
const int ROLL_RIGHT =  1;

// Eye LED pins (not wired yet — safe to leave here for later)
const byte EYE_PINS[] = {2, 3, 4, 5, 6, 7};
const byte NUM_EYES = sizeof(EYE_PINS);

const long BAUD = 115200;

enum { YAW = 0, PITCH = 1, ROLL = 2 };

Servo servos[3];
float currentPos[3];
bool eyesOn = true;

const unsigned int STEP_MS = 15;

// Scale a movement's duration by SPEED_SCALE. Wrap every gesture's timing
// number (moveTo/pose/centerAll durations, and the delay()s between moves)
// in this so the whole gesture slows down together, not just parts of it.
unsigned int dur(unsigned int ms) {
  return (unsigned int)((float)ms * SPEED_SCALE + 0.5);
}

// Scale a movement's amplitude (the right/down/tilt degrees in pose(), or a
// random() range bound) by DRAMA_SCALE. The hard MIN_ANGLE/MAX_ANGLE clamp
// in moveTo() still applies after this, so a scaled-up move can't exceed
// the safe range -- it just gets capped there instead of erroring.
int amp(int deg) {
  float scaled = (float)deg * DRAMA_SCALE;
  return (int)(scaled >= 0 ? scaled + 0.5 : scaled - 0.5);
}

void setEyes(bool on) {
  eyesOn = on;
  for (byte i = 0; i < NUM_EYES; i++) {
    digitalWrite(EYE_PINS[i], on ? HIGH : LOW);
  }
}

void blinkEyes(int times, int offMs, int onMs) {
  bool wasOn = eyesOn;
  for (int i = 0; i < times; i++) {
    setEyes(false);
    delay(offMs);
    setEyes(true);
    delay(onMs);
  }
  setEyes(wasOn);
}

void moveTo(int yawDeg, int pitchDeg, int rollDeg, unsigned int ms) {
  int target[3] = {yawDeg, pitchDeg, rollDeg};
  float start[3];
  for (byte i = 0; i < 3; i++) {
    target[i] = constrain(target[i], MIN_ANGLE[i], MAX_ANGLE[i]);
    start[i] = currentPos[i];
  }
  ms = dur(ms);      // apply SPEED_SCALE to every move, whatever called us
  if (ms < STEP_MS) ms = STEP_MS;

  unsigned long t0 = millis();
  while (true) {
    unsigned long elapsed = millis() - t0;
    float f = (elapsed >= ms) ? 1.0 : (float)elapsed / (float)ms;
    float eased = 0.5 - 0.5 * cos(f * PI);
    for (byte i = 0; i < 3; i++) {
      currentPos[i] = start[i] + (target[i] - start[i]) * eased;
      servos[i].write((int)(currentPos[i] + 0.5));
    }
    if (f >= 1.0) break;
    delay(STEP_MS);
  }
}

void pose(int right, int down, int tilt, unsigned int ms) {
  // amp() applies DRAMA_SCALE here so every gesture's swing gets bigger
  // together. moveTo()'s own MIN_ANGLE/MAX_ANGLE clamp still protects the
  // servos even if a scaled-up value would otherwise overshoot the range.
  moveTo(CENTER_ANGLE[YAW]   + amp(right) * YAW_RIGHT,
         CENTER_ANGLE[PITCH] + amp(down)  * PITCH_DOWN,
         CENTER_ANGLE[ROLL]  + amp(tilt)  * ROLL_RIGHT,
         ms);
}

void centerAll(unsigned int ms) {
  pose(0, 0, 0, ms);
}

void gestureNod() {
  pose(0, 12, 0, 250);
  pose(0, -2, 0, 220);
  pose(0, 8, 0, 200);
  centerAll(300);
}

void gestureShake() {
  pose(-15, 0, 0, 220);
  pose(15, 0, 0, 300);
  pose(-10, 0, 0, 260);
  pose(6, 0, 0, 220);
  centerAll(250);
}

void gestureLook() {
  pose(0, 0, 10, 300);
  pose(18, 3, 10, 450);
  delay(dur(500));
  pose(-8, 0, 4, 500);
  centerAll(400);
}

void gesturePanic() {
  for (int i = 0; i < 6; i++) {
    pose(random(-22, 23), random(-12, 13), random(-10, 11), 110);
    if (i % 2 == 0) blinkEyes(1, 40, 20);
  }
  centerAll(300);
}

void gestureProtocol() {
  pose(0, 16, 0, 700);
  delay(dur(600));
  centerAll(700);
}

void gestureIndignant() {
  pose(-16, -10, -6, 180);
  delay(dur(800));
  centerAll(900);
}

void gestureNervous() {
  for (int i = 0; i < 5; i++) {
    pose(random(-6, 7), random(-3, 4), random(-4, 5), 120);
    delay(dur(60));
  }
  centerAll(250);
}

void gestureThink() {
  pose(6, -6, 12, 700);
  delay(dur(1200));
  centerAll(700);
}

void gestureTalk() {
  pose(random(-6, 7), random(-3, 5), random(-4, 5), 350);
}

void printHelp() {
  Serial.println(F("D-3TO commands (one per line):"));
  Serial.println(F("  NOD SHAKE LOOK PANIC PROTOCOL INDIGNANT NERVOUS THINK TALK"));
  Serial.println(F("  CENTER             look straight ahead"));
  Serial.println(F("  POS y p r          absolute angles, e.g. POS 90 90 90"));
  Serial.println(F("  EYES ON | EYES OFF | BLINK"));
  Serial.println(F("  PING               replies OK PING"));
}

void handleCommand(char *line) {
  for (char *c = line; *c; c++) *c = toupper(*c);

  if      (!strcmp(line, "NOD"))        gestureNod();
  else if (!strcmp(line, "SHAKE"))      gestureShake();
  else if (!strcmp(line, "LOOK"))       gestureLook();
  else if (!strcmp(line, "PANIC"))      gesturePanic();
  else if (!strcmp(line, "PROTOCOL"))   gestureProtocol();
  else if (!strcmp(line, "INDIGNANT"))  gestureIndignant();
  else if (!strcmp(line, "NERVOUS"))    gestureNervous();
  else if (!strcmp(line, "THINK"))      gestureThink();
  else if (!strcmp(line, "TALK"))       gestureTalk();
  else if (!strcmp(line, "CENTER"))     centerAll(500);
  else if (!strcmp(line, "EYES ON"))    setEyes(true);
  else if (!strcmp(line, "EYES OFF"))   setEyes(false);
  else if (!strcmp(line, "BLINK"))      blinkEyes(1, 120, 0);
  else if (!strcmp(line, "PING"))       { /* nothing to do */ }
  else if (!strcmp(line, "HELP") || !strcmp(line, "?")) printHelp();
  else if (!strncmp(line, "POS ", 4)) {
    int y, p, r;
    if (sscanf(line + 4, "%d %d %d", &y, &p, &r) == 3) {
      moveTo(y, p, r, 500);
    } else {
      Serial.println(F("ERR POS needs three numbers, like: POS 90 90 90"));
      return;
    }
  }
  else {
    Serial.print(F("ERR unknown command: "));
    Serial.println(line);
    return;
  }

  Serial.print(F("OK "));
  Serial.println(line);
}

char lineBuf[40];
byte lineLen = 0;

void readSerial() {
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == '\r') continue;
    if (c == '\n') {
      lineBuf[lineLen] = '\0';
      if (lineLen > 0) handleCommand(lineBuf);
      lineLen = 0;
    } else if (lineLen < sizeof(lineBuf) - 1) {
      lineBuf[lineLen++] = c;
    }
  }
}

void setup() {
  Serial.begin(BAUD);
  randomSeed(analogRead(A0));

  for (byte i = 0; i < NUM_EYES; i++) pinMode(EYE_PINS[i], OUTPUT);
  setEyes(true);

  for (byte i = 0; i < 3; i++) {
    currentPos[i] = CENTER_ANGLE[i];
    servos[i].write(CENTER_ANGLE[i]);
    servos[i].attach(SERVO_PINS[i]);
  }

  Serial.println(F("READY D-3TO"));
}

void loop() {
  readSerial();
}
