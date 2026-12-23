// =====================================================
// IC GATE TESTER - ESP32
// Supports: 7400 NAND, 7408 AND, 7432 OR, 7486 XOR
// All four ICs use the same standard quad 2-input
// gate pin arrangement.
// =====================================================


// -------------------- GATE 1 --------------------
const int G1_A = 16;
const int G1_B = 17;
const int G1_Y = 18;

// -------------------- GATE 2 --------------------
const int G2_A = 19;
const int G2_B = 21;
const int G2_Y = 22;

// -------------------- GATE 3 --------------------
const int G3_A = 23;
const int G3_B = 25;
const int G3_Y = 26;

// -------------------- GATE 4 --------------------
const int G4_A = 27;
const int G4_B = 32;
const int G4_Y = 33;


// =====================================================
// GATE CONFIGURATION
// =====================================================

struct Gate {
  int A;
  int B;
  int Y;
};

Gate gates[4] = {
  {G1_A, G1_B, G1_Y},
  {G2_A, G2_B, G2_Y},
  {G3_A, G3_B, G3_Y},
  {G4_A, G4_B, G4_Y}
};


// =====================================================
// SUPPORTED IC CHECK
// =====================================================

bool isSupportedIC(String icNumber) {
  return (
    icNumber == "7400" ||
    icNumber == "7408" ||
    icNumber == "7432" ||
    icNumber == "7486"
  );
}


// =====================================================
// SETUP
// =====================================================

void setup() {
  Serial.begin(115200);
  Serial.setTimeout(1000);

  for (int i = 0; i < 4; i++) {
    pinMode(gates[i].A, OUTPUT);
    pinMode(gates[i].B, OUTPUT);
    pinMode(gates[i].Y, INPUT);

    digitalWrite(gates[i].A, LOW);
    digitalWrite(gates[i].B, LOW);
  }

  Serial.println("IC TESTER READY");
}


// =====================================================
// TEST ONE GATE
// =====================================================

void testGate(int gateNumber) {
  Gate current = gates[gateNumber];

  int combinations[4][2] = {
    {0, 0},
    {0, 1},
    {1, 0},
    {1, 1}
  };

  for (int i = 0; i < 4; i++) {
    int a = combinations[i][0];
    int b = combinations[i][1];

    // Apply input values to the selected IC gate.
    digitalWrite(current.A, a);
    digitalWrite(current.B, b);

    // Allow output to settle.
    delay(20);

    // Read the physical IC output.
    int actualOutput = digitalRead(current.Y);

    // Format:
    // RESULT,gateNumber,inputA,inputB,actualOutput
    Serial.print("RESULT,");
    Serial.print(gateNumber + 1);
    Serial.print(",");
    Serial.print(a);
    Serial.print(",");
    Serial.print(b);
    Serial.print(",");
    Serial.println(actualOutput);
  }
}


// =====================================================
// TEST ALL FOUR GATES
// =====================================================

void testAllGates(String icNumber) {
  Serial.print("TESTING,");
  Serial.println(icNumber);

  for (int i = 0; i < 4; i++) {
    testGate(i);
  }

  // Testing completed.
  Serial.println("DONE");
}


// =====================================================
// MAIN LOOP - RECEIVE COMMAND FROM PYTHON
// =====================================================

void loop() {
  if (Serial.available()) {
    String command = Serial.readStringUntil('\n');
    command.trim();

    // Expected command: TEST,7432
    if (command.startsWith("TEST,")) {
      String icNumber = command.substring(5);
      icNumber.trim();

      if (isSupportedIC(icNumber)) {
        testAllGates(icNumber);
      } else {
        Serial.print("ERROR,UNSUPPORTED_IC,");
        Serial.println(icNumber);
      }
    }
  }
}
