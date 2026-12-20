#include <Servo.h>

// Servo objects
Servo yawServo;   // Side to side
Servo pitchServo; // Up and down
Servo rollServo;  // Head tilt

// Pin definitions
// Servos
const int YAW_PIN = 9;
const int PITCH_PIN = 10;
const int ROLL_PIN = 11;

// LED pins for eyes (optional initial integration)
const int LEFT_EYES[] = {2, 3, 4};   // Left eye LEDs
const int RIGHT_EYES[] = {5, 6, 7};  // Right eye LEDs

// Calibration values
struct ServoLimits {
    int center;
    int min;
    int max;
    int currentPos;
};

ServoLimits yawLimits = {90, 60, 120, 90};    // Side to side limits
ServoLimits pitchLimits = {90, 70, 110, 90};  // Up down limits
ServoLimits rollLimits = {90, 75, 105, 90};   // Tilt limits

// Movement timing
const int FAST_DELAY = 10;    // For panic/quick movements
const int NORMAL_DELAY = 15;  // For regular movements
const int SLOW_DELAY = 25;    // For careful/protocol movements

void setup() {
    Serial.begin(9600);

    // Attach servos
    yawServo.attach(YAW_PIN);
    pitchServo.attach(PITCH_PIN);
    rollServo.attach(ROLL_PIN);

    // Setup eye LEDs
    for(int i = 0; i < 3; i++) {
        pinMode(LEFT_EYES[i], OUTPUT);
        pinMode(RIGHT_EYES[i], OUTPUT);
        digitalWrite(LEFT_EYES[i], HIGH);  // Turn on eyes
        digitalWrite(RIGHT_EYES[i], HIGH);
    }

    // Initialize position
    centerAll();

    // Print test menu
    printMenu();
}

void printMenu() {
    Serial.println("\n=== D-3TO Head Movement Calibration and Test ===");
    Serial.println("1: Run servo calibration sequence");
    Serial.println("2: Test individual servo");
    Serial.println("3: Test pre-programmed movements");
    Serial.println("4: Enter manual control mode");
    Serial.println("5: Run LED test");
    Serial.println("6: Demo mode (cycle through movements)");
    Serial.println("0: Center all servos");
    Serial.println("?: Print this menu");
    Serial.println("============================================");
}

void loop() {
    if (Serial.available() > 0) {
        char cmd = Serial.read();
        handleCommand(cmd);
    }
}

void handleCommand(char cmd) {
    switch(cmd) {
        case '1':
            runCalibrationSequence();
            break;
        case '2':
            testIndividualServo();
            break;
        case '3':
            testProgrammedMovements();
            break;
        case '4':
            enterManualMode();
            break;
        case '5':
            testLEDs();
            break;
        case '6':
            runDemoMode();
            break;
        case '0':
            centerAll();
            break;
        case '?':
            printMenu();
            break;
    }
}

void runCalibrationSequence() {
    Serial.println("Starting calibration sequence...");

    // Test each servo's full range slowly
    Serial.println("Testing YAW (side to side)...");
    moveServo(yawServo, yawLimits.currentPos, yawLimits.min, SLOW_DELAY);
    moveServo(yawServo, yawLimits.min, yawLimits.max, SLOW_DELAY);
    moveServo(yawServo, yawLimits.max, yawLimits.center, SLOW_DELAY);

    delay(1000);

    Serial.println("Testing PITCH (up down)...");
    moveServo(pitchServo, pitchLimits.currentPos, pitchLimits.min, SLOW_DELAY);
    moveServo(pitchServo, pitchLimits.min, pitchLimits.max, SLOW_DELAY);
    moveServo(pitchServo, pitchLimits.max, pitchLimits.center, SLOW_DELAY);

    delay(1000);

    Serial.println("Testing ROLL (tilt)...");
    moveServo(rollServo, rollLimits.currentPos, rollLimits.min, SLOW_DELAY);
    moveServo(rollServo, rollLimits.min, rollLimits.max, SLOW_DELAY);
    moveServo(rollServo, rollLimits.max, rollLimits.center, SLOW_DELAY);

    Serial.println("Calibration sequence complete.");
}

void testIndividualServo() {
    Serial.println("\nIndividual Servo Test");
    Serial.println("Enter servo (Y/P/R) followed by angle (60-120)");
    Serial.println("Example: Y90 for yaw to 90 degrees");
    Serial.println("X to exit");

    while(true) {
        if (Serial.available() >= 3) {
            char servo = Serial.read();
            if(servo == 'X') break;

            int angle = Serial.parseInt();

            switch(servo) {
                case 'Y':
                    if(angle >= yawLimits.min && angle <= yawLimits.max)
                        moveServo(yawServo, yawLimits.currentPos, angle, NORMAL_DELAY);
                    break;
                case 'P':
                    if(angle >= pitchLimits.min && angle <= pitchLimits.max)
                        moveServo(pitchServo, pitchLimits.currentPos, angle, NORMAL_DELAY);
                    break;
                case 'R':
                    if(angle >= rollLimits.min && angle <= rollLimits.max)
                        moveServo(rollServo, rollLimits.currentPos, angle, NORMAL_DELAY);
                    break;
            }
        }
    }
}

void testProgrammedMovements() {
    Serial.println("\nProgrammed Movement Test");
    Serial.println("1: Dramatic Nod");
    Serial.println("2: Emphatic Shake");
    Serial.println("3: Curious Look Around");
    Serial.println("4: Panic Mode");
    Serial.println("5: Protocol Mode");
    Serial.println("6: Indignant Response");
    Serial.println("7: Nervous Movement");
    Serial.println("8: Contemplative Look");
    Serial.println("0: Exit");

    while(true) {
        if (Serial.available() > 0) {
            char choice = Serial.read();
            if(choice == '0') break;

            switch(choice) {
                case '1': dramaticNod(); break;
                case '2': emphaticShake(); break;
                case '3': curiousLookAround(); break;
                case '4': panic(); break;
                case '5': protocolMode(); break;
                case '6': indignantResponse(); break;
                case '7': nervousMovement(); break;
                case '8': contemplativeLook(); break;
            }
            centerAll();
        }
    }
}

void enterManualMode() {
    Serial.println("\nManual Control Mode");
    Serial.println("Use Y/P/R + angle (e.g., Y90)");
    Serial.println("X to exit");

    while(true) {
        if (Serial.available() >= 3) {
            char control = Serial.read();
            if(control == 'X') break;

            int angle = Serial.parseInt();
            switch(control) {
                case 'Y':
                    moveServo(yawServo, yawLimits.currentPos, constrain(angle, yawLimits.min, yawLimits.max), NORMAL_DELAY);
                    yawLimits.currentPos = angle;
                    break;
                case 'P':
                    moveServo(pitchServo, pitchLimits.currentPos, constrain(angle, pitchLimits.min, pitchLimits.max), NORMAL_DELAY);
                    pitchLimits.currentPos = angle;
                    break;
                case 'R':
                    moveServo(rollServo, rollLimits.currentPos, constrain(angle, rollLimits.min, rollLimits.max), NORMAL_DELAY);
                    rollLimits.currentPos = angle;
                    break;
            }
        }
    }
}

// Movement patterns
void dramaticNod() {
    // A more emphatic double-nod with a slight tilt
    moveServo(pitchServo, pitchLimits.center, pitchLimits.min + 5, NORMAL_DELAY);  // Lower head further
    moveServo(rollServo, rollLimits.center, rollLimits.center + 5, NORMAL_DELAY);  // Slight tilt
    moveServo(pitchServo, pitchLimits.min + 5, pitchLimits.center - 5, FAST_DELAY);  // Quick up
    moveServo(pitchServo, pitchLimits.center - 5, pitchLimits.min + 8, NORMAL_DELAY);  // Down again
    moveServo(pitchServo, pitchLimits.min + 8, pitchLimits.center, NORMAL_DELAY);  // Back to center
    moveServo(rollServo, rollLimits.center + 5, rollLimits.center, SLOW_DELAY);  // Remove tilt
}

void emphaticShake() {
    // A more dramatic head shake with slight pitch variation
    moveServo(yawServo, yawLimits.center, yawLimits.min + 5, FAST_DELAY);  // Quick to one side
    moveServo(pitchServo, pitchLimits.center, pitchLimits.center + 5, FAST_DELAY);  // Slight up
    moveServo(yawServo, yawLimits.min + 5, yawLimits.max - 5, NORMAL_DELAY * 2);  // Slower, fuller shake
    moveServo(pitchServo, pitchLimits.center + 5, pitchLimits.center, NORMAL_DELAY);  // Return pitch
    moveServo(yawServo, yawLimits.max - 5, yawLimits.center, NORMAL_DELAY);  // Back to center
}

void curiousLookAround() {
    // More personality in the looking around motion
    moveServo(yawServo, yawLimits.center, yawLimits.min + 15, NORMAL_DELAY);
    moveServo(pitchServo, pitchLimits.center, pitchLimits.center - 10, NORMAL_DELAY);  // Look slightly up
    delay(300);  // Pause for effect
    moveServo(rollServo, rollLimits.center, rollLimits.center + 8, NORMAL_DELAY);  // Add slight tilt
    moveServo(yawServo, yawLimits.min + 15, yawLimits.max - 15, SLOW_DELAY * 2);  // Slower scan
    moveServo(pitchServo, pitchLimits.center - 10, pitchLimits.center + 5, SLOW_DELAY);  // Look down
    moveServo(rollServo, rollLimits.center + 8, rollLimits.center - 8, NORMAL_DELAY);  // Tilt other way
    delay(300);  // Another pause
    moveServo(yawServo, yawLimits.max - 15, yawLimits.center, NORMAL_DELAY);
    moveServo(pitchServo, pitchLimits.center + 5, pitchLimits.center, NORMAL_DELAY);
    moveServo(rollServo, rollLimits.center - 8, rollLimits.center, NORMAL_DELAY);
}

void panic() {
    // Erratic, dramatic panic movement
    for(int i = 0; i < 6; i++) {
        // Quick random movements
        moveServo(yawServo, yawLimits.currentPos, constrain(yawLimits.center + random(-25, 25), yawLimits.min, yawLimits.max), FAST_DELAY);
        moveServo(pitchServo, pitchLimits.currentPos, constrain(pitchLimits.center + random(-20, 20), pitchLimits.min, pitchLimits.max), FAST_DELAY);
        moveServo(rollServo, rollLimits.currentPos, constrain(rollLimits.center + random(-15, 15), rollLimits.min, rollLimits.max), FAST_DELAY);

        // Short random pause
        delay(random(50, 200));
    }
}

void protocolMode() {
    // Formal, precise movement
    moveServo(rollServo, rollLimits.center, rollLimits.center - 5, SLOW_DELAY);  // Slight formal tilt
    moveServo(pitchServo, pitchLimits.center, pitchLimits.center - 20, SLOW_DELAY * 2);  // Deeper bow
    delay(400);
    moveServo(yawServo, yawLimits.center, yawLimits.center + 15, SLOW_DELAY);  // Turn to address
    delay(600);
    moveServo(pitchServo, pitchLimits.center - 20, pitchLimits.center - 10, NORMAL_DELAY);  // Slight raise
    moveServo(rollServo, rollLimits.center - 5, rollLimits.center, SLOW_DELAY);  // Return tilt
}

void indignantResponse() {
    // Quick head raise with sharp movements
    moveServo(pitchServo, pitchLimits.center, pitchLimits.center - 15, FAST_DELAY);  // Quick raise
    moveServo(rollServo, rollLimits.center, rollLimits.center - 10, FAST_DELAY);  // Sharp tilt
    delay(300);
    moveServo(yawServo, yawLimits.center, yawLimits.center - 20, NORMAL_DELAY);  // Turn away
    delay(400);
    moveServo(yawServo, yawLimits.center - 20, yawLimits.center, SLOW_DELAY);  // Slowly turn back
    moveServo(rollServo, rollLimits.center - 10, rollLimits.center, NORMAL_DELAY);  // Return tilt
}

void nervousMovement() {
    // Small, fidgety movements
    for(int i = 0; i < 4; i++) {
        moveServo(yawServo, yawLimits.center, yawLimits.center + random(-8, 8), NORMAL_DELAY);
        moveServo(pitchServo, pitchLimits.center, pitchLimits.center + random(-5, 5), NORMAL_DELAY);
        moveServo(rollServo, rollLimits.center, rollLimits.center + random(-3, 3), NORMAL_DELAY);
        delay(random(200, 500));  // Random pauses
    }
}

void contemplativeLook() {
    // Thoughtful looking movement
    moveServo(pitchServo, pitchLimits.center, pitchLimits.center - 10, SLOW_DELAY);  // Look up slightly
    moveServo(rollServo, rollLimits.center, rollLimits.center + 8, SLOW_DELAY);  // Tilt head
    delay(700);  // Pause to "think"
    moveServo(yawServo, yawLimits.center, yawLimits.center - 15, SLOW_DELAY * 2);  // Slow look to side
    delay(500);
    moveServo(rollServo, rollLimits.center + 8, rollLimits.center - 5, NORMAL_DELAY);  // Change tilt
    moveServo(yawServo, yawLimits.center - 15, yawLimits.center + 10, SLOW_DELAY);  // Look other way
    delay(300);
    // Return to center
    moveServo(yawServo, yawLimits.center + 10, yawLimits.center, NORMAL_DELAY);
    moveServo(rollServo, rollLimits.center - 5, rollLimits.center, NORMAL_DELAY);
    moveServo(pitchServo, pitchLimits.center - 10, pitchLimits.center, NORMAL_DELAY);
}

// Utility functions
void moveServo(Servo &servo, int startPos, int endPos, int moveDelay) {
    if(startPos < endPos) {
        for(int pos = startPos; pos <= endPos; pos++) {
            servo.write(pos);
            delay(moveDelay);
        }
    } else {
        for(int pos = startPos; pos >= endPos; pos--) {
            servo.write(pos);
            delay(moveDelay);
        }
    }
}

void centerAll() {
    moveServo(yawServo, yawLimits.currentPos, yawLimits.center, NORMAL_DELAY);
    moveServo(pitchServo, pitchLimits.currentPos, pitchLimits.center, NORMAL_DELAY);
    moveServo(rollServo, rollLimits.currentPos, rollLimits.center, NORMAL_DELAY);
    yawLimits.currentPos = yawLimits.center;
    pitchLimits.currentPos = pitchLimits.center;
    rollLimits.currentPos = rollLimits.center;
}

void testLEDs() {
    Serial.println("Testing eye LEDs...");

    // Turn all off
    for(int i = 0; i < 3; i++) {
        digitalWrite(LEFT_EYES[i], LOW);
        digitalWrite(RIGHT_EYES[i], LOW);
    }

    // Test each LED individually
    for(int i = 0; i < 3; i++) {
        digitalWrite(LEFT_EYES[i], HIGH);
        delay(500);
        digitalWrite(LEFT_EYES[i], LOW);
        digitalWrite(RIGHT_EYES[i], HIGH);
        delay(500);
        digitalWrite(RIGHT_EYES[i], LOW);
    }

    // Turn all back on
    for(int i = 0; i < 3; i++) {
        digitalWrite(LEFT_EYES[i], HIGH);
        digitalWrite(RIGHT_EYES[i], HIGH);
    }
}

void runDemoMode() {
    Serial.println("Running demo mode (press any key to stop)...");
    while(!Serial.available()) {
        curiousLookAround();
        delay(1000);
        dramaticNod();
        delay(1000);
        emphaticShake();
        delay(1000);
        protocolMode();
        delay(1000);
        panic();
        delay(1000);
        centerAll();
        delay(2000);
    }
    Serial.read(); // Clear the stop character
}
