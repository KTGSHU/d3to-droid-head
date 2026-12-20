// Eye LEDs: three per eye, all on.
// Pins match D3TO_Head_Control.ino, so the servos keep pins 9-11.

// Left eye LEDs
const int LEFT_LED1 = 2;
const int LEFT_LED2 = 3;
const int LEFT_LED3 = 4;

// Right eye LEDs
const int RIGHT_LED1 = 5;
const int RIGHT_LED2 = 6;
const int RIGHT_LED3 = 7;

void setup() {
  // Set all LED pins as outputs
  pinMode(LEFT_LED1, OUTPUT);
  pinMode(LEFT_LED2, OUTPUT);
  pinMode(LEFT_LED3, OUTPUT);
  pinMode(RIGHT_LED1, OUTPUT);
  pinMode(RIGHT_LED2, OUTPUT);
  pinMode(RIGHT_LED3, OUTPUT);

  // Turn all LEDs on
  digitalWrite(LEFT_LED1, HIGH);
  digitalWrite(LEFT_LED2, HIGH);
  digitalWrite(LEFT_LED3, HIGH);
  digitalWrite(RIGHT_LED1, HIGH);
  digitalWrite(RIGHT_LED2, HIGH);
  digitalWrite(RIGHT_LED3, HIGH);
}

void loop() {
  // Empty loop since LEDs stay on continuously
}
