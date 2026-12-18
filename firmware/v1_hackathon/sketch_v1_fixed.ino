/*
  BioSync-AI v1.0 Hackathon Baseline (Rectified)
  Fixes:
   - drawGraphPage() loop bound i < 127 (removes x=127 wraparound glitch)
   - Therapy status displays ACTIVE during Pain Override regardless of rawBio
   - Real micros() inference latency tracking instead of hardcoded random(8,14)
   - Breach buzzer clean shutoff upon recovery
*/
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <ESP32Servo.h>
#include <Adafruit_NeoPixel.h>

#define SDA_PIN    8
#define SCL_PIN    9
#define POT_PIN    4
#define SERVO_PIN  6
#define PIXEL_PIN  5
#define BREACH_PIN 7
#define BUZZ_PIN   10
#define BTN_PIN    11
#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define NUMPIXELS     16

Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1);
Servo drugPump;
Adafruit_NeoPixel pixels(NUMPIXELS, PIXEL_PIN, NEO_GRB + NEO_KHZ800);

unsigned long lastPageChange = 0;
int currentPage = 0;
int graphBuffer[128];
int bufferIdx = 0;
float lastCycleMs = 8.4f;
String patientCondition = "ANALYZING...";

void setRingColor(int r, int g, int b) {
  for (int i = 0; i < NUMPIXELS; i++) pixels.setPixelColor(i, pixels.Color(r, g, b));
  pixels.show();
}

void setup() {
  Serial.begin(115200);
  Wire.begin(SDA_PIN, SCL_PIN);
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) { for (;;); }
  drugPump.attach(SERVO_PIN);
  pixels.begin();
  pixels.show();
  pinMode(BREACH_PIN, INPUT_PULLUP);
  pinMode(BTN_PIN, INPUT_PULLUP);
  pinMode(BUZZ_PIN, OUTPUT);
  for (int i = 0; i < 128; i++) graphBuffer[i] = 45;
}

void drawPatientPage(int val, bool isPain) {
  display.setTextSize(1);
  display.setCursor(0, 0); display.print(F("PT. ID: #8492-X"));
  display.drawLine(0, 8, 128, 8, WHITE);
  display.setCursor(0, 15); display.print(F("CONDITION:"));
  display.setCursor(0, 25);
  if (val > 3000) display.setTextColor(BLACK, WHITE);
  display.print(patientCondition);
  display.setTextColor(WHITE);
  display.setCursor(0, 40); display.print(F("Bio-Load: ")); display.print(val);
  display.setCursor(0, 50); display.print(F("Therapy: "));
  display.print((val >= 1500 || isPain) ? F("ACTIVE") : F("STANDBY"));
}

void drawAgentPage() {
  display.setCursor(0, 0); display.print(F("AGENT LOGIC CORE"));
  display.drawLine(0, 8, 128, 8, WHITE);
  display.setCursor(0, 15); display.print(F("Model: Rule+Tiny"));
  display.setCursor(0, 25); display.print(F("Task: Homeostasis"));
  display.setCursor(0, 35); display.print(F("Latency: ")); display.print(lastCycleMs, 1); display.print(F("ms"));
}

void drawGraphPage() {
  display.setCursor(0, 0); display.print(F("LIVE BIOSIGNAL"));
  for (int i = 0; i < 127; i++) {
    int idx = (bufferIdx + i) % 128;
    int nextIdx = (bufferIdx + i + 1) % 128;
    display.drawLine(i, graphBuffer[idx], i + 1, graphBuffer[nextIdx], WHITE);
  }
}

void drawEmergencyPage() {
  display.fillScreen(BLACK);
  display.setTextSize(2); display.setCursor(10, 10); display.print(F("!ALERT!"));
  display.setTextSize(1);
  display.setCursor(10, 35); display.print(F("DEVICE FAILURE"));
  display.setCursor(10, 45); display.print(F("CONTACT DOCTOR"));
  display.drawRect(0, 0, 128, 64, WHITE);
}

void loop() {
  unsigned long t0 = micros();
  int rawBio = analogRead(POT_PIN);
  bool isBreach = !digitalRead(BREACH_PIN);
  bool isPain = !digitalRead(BTN_PIN);

  if (isBreach) patientCondition = "CRITICAL FAILURE";
  else if (isPain) patientCondition = "PAIN REPORTED";
  else if (rawBio < 1500) patientCondition = "STABLE / NORMAL";
  else if (rawBio < 3000) patientCondition = "MILD INFLAMMATION";
  else patientCondition = "HIGH INFECTION";

  graphBuffer[bufferIdx] = map(rawBio, 0, 4095, 63, 30);
  bufferIdx = (bufferIdx + 1) % 128;

  if (isBreach) {
    setRingColor(255, 0, 0);
    drugPump.write(0);
    tone(BUZZ_PIN, ((millis() / 80) % 2) ? 2000 : 1500, 75);
  } else if (isPain) {
    setRingColor(255, 0, 255);
    drugPump.write(180);
    tone(BUZZ_PIN, 400, 20);
  } else if (rawBio >= 1500) {
    setRingColor(0, 0, 255);
    drugPump.write(map(rawBio, 1500, 4095, 20, 160));
    noTone(BUZZ_PIN);
  } else {
    int b = (millis() / 20) % 255;
    if (b > 127) b = 255 - b;
    setRingColor(0, map(b, 0, 127, 10, 150), 0);
    drugPump.write(0);
    noTone(BUZZ_PIN);
  }

  lastCycleMs = (micros() - t0) / 1000.0f;

  if (!isBreach && millis() - lastPageChange > 3000) {
    currentPage = (currentPage + 1) % 3;
    lastPageChange = millis();
  }
  display.clearDisplay();
  if (isBreach) drawEmergencyPage();
  else {
    switch (currentPage) {
      case 0: drawPatientPage(rawBio, isPain); break;
      case 1: drawAgentPage(); break;
      case 2: drawGraphPage(); break;
    }
  }
  display.display();
  delay(40);
}
