/*
  BioSync-AI v1.5 Tank/Recovery Dashboard (Rectified)
  Fixes:
   - Replaced unsafe ESP32-S3 SPI-flash pins {35,36,37,38,39} with safe GPIOs {15,16,17,18,21}
   - Removed silent auto-refill bug on empty reservoir; enters TANK_EMPTY safety lock
*/
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <Adafruit_NeoPixel.h>
#include <LiquidCrystal_I2C.h>

#define POT_PIN      4
#define BREACH_PIN   7
#define RELAY_PIN    13
#define BUZZ_PIN     10
#define PIXEL_PIN    5
const int barGraphPins[] = {15, 16, 17, 18, 21};

#define OLED_ADDR    0x3C
#define LCD_ADDR     0x27
#define NUMPIXELS    16
#define SAMPLE_RATE  100

float simulatedGlucose = 100.0;
unsigned long lastSampleTime = 0;
int medicineTank = 200;
int patientIntake = 0;
int completedDoses = 0;
int graphBuffer[128];
int bufferIdx = 0;
bool tankEmpty = false;

const long DOSE_DURATION = 3000;
const long RECOVERY_TIME = 10000;
unsigned long doseStartTime = 0;
bool isDosing = false;
bool isRecovering = false;
int activeBars = 0;
int snapshotBars = 0;

Adafruit_SSD1306 oled(128, 64, &Wire, -1);
LiquidCrystal_I2C lcd(LCD_ADDR, 16, 2);
Adafruit_NeoPixel pixels(NUMPIXELS, PIXEL_PIN, NEO_GRB + NEO_KHZ800);

void updateLCD() {
  lcd.clear();
  lcd.setCursor(0, 0);
  if (tankEmpty) { lcd.print("TANK EMPTY!"); }
  else { lcd.print("Tank: "); lcd.print(medicineTank); lcd.print("ml"); }
  lcd.setCursor(0, 1);
  lcd.print("Dose: "); lcd.print(patientIntake); lcd.print("/50ml");
}

void setup() {
  Wire.begin(8, 9);
  oled.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR);
  oled.clearDisplay();
  lcd.init();
  lcd.backlight();
  for (int i = 0; i < 5; i++) pinMode(barGraphPins[i], OUTPUT);
  pinMode(RELAY_PIN, OUTPUT);
  pinMode(BREACH_PIN, INPUT_PULLUP);
  pinMode(BUZZ_PIN, OUTPUT);
  pixels.begin();
  pixels.show();
  for (int i = 0; i < 128; i++) graphBuffer[i] = 45;
  updateLCD();
}

void loop() {
  unsigned long currentMillis = millis();
  if (currentMillis - lastSampleTime >= SAMPLE_RATE) {
    lastSampleTime = currentMillis;
    int rawPot = analogRead(POT_PIN);
    simulatedGlucose = map(rawPot, 0, 4095, 70, 400);
    if (simulatedGlucose < 120) activeBars = 0;
    else if (simulatedGlucose < 140) activeBars = 1;
    else if (simulatedGlucose < 160) activeBars = 2;
    else if (simulatedGlucose < 190) activeBars = 3;
    else if (simulatedGlucose < 230) activeBars = 4;
    else activeBars = 5;
    graphBuffer[bufferIdx] = map((int)simulatedGlucose, 70, 400, 60, 20);
    bufferIdx = (bufferIdx + 1) % 128;
  }

  bool isBreach = !digitalRead(BREACH_PIN);
  if (isBreach || tankEmpty) {
    isDosing = false;
    digitalWrite(RELAY_PIN, LOW);
  } else if (!isDosing && !isRecovering && activeBars > 0) {
    int doseAmount = activeBars * 10;
    if (medicineTank < doseAmount) {
      tankEmpty = true;
      updateLCD();
    } else {
      isDosing = true;
      doseStartTime = currentMillis;
      snapshotBars = activeBars;
      digitalWrite(RELAY_PIN, HIGH);
      if (patientIntake + doseAmount >= 50) {
        int needed = 50 - patientIntake;
        medicineTank -= needed;
        patientIntake = 0;
        completedDoses++;
        tone(BUZZ_PIN, 2000, 500);
      } else {
        patientIntake += doseAmount;
        medicineTank -= doseAmount;
        tone(BUZZ_PIN, 1200, 100);
      }
      if (medicineTank <= 0) { medicineTank = 0; tankEmpty = true; }
      updateLCD();
    }
  }
  if (isDosing && (currentMillis - doseStartTime > DOSE_DURATION)) {
    isDosing = false;
    isRecovering = true;
    digitalWrite(RELAY_PIN, LOW);
  }
  if (isRecovering && (currentMillis - doseStartTime > (DOSE_DURATION + RECOVERY_TIME))) {
    isRecovering = false;
  }

  uint32_t ringColor = (isBreach || tankEmpty) ? pixels.Color(255, 0, 0) :
                       isDosing ? ((snapshotBars <= 3) ? pixels.Color(0, 150, 255) : pixels.Color(255, 100, 0)) :
                       isRecovering ? pixels.Color(0, 120, 200) : pixels.Color(0, 100, 0);
  for (int i = 0; i < NUMPIXELS; i++) pixels.setPixelColor(i, ringColor);
  pixels.show();
  int displayBars = isDosing ? snapshotBars : activeBars;
  for (int i = 0; i < 5; i++) digitalWrite(barGraphPins[i], (isDosing && i < displayBars) ? HIGH : LOW);

  oled.clearDisplay();
  oled.setTextColor(WHITE);
  if (isBreach) {
    oled.drawRect(0, 0, 128, 64, WHITE);
    oled.setCursor(35, 25); oled.print("BREACH!");
  } else if (tankEmpty) {
    oled.drawRect(0, 0, 128, 64, WHITE);
    oled.setCursor(20, 25); oled.print("TANK EMPTY!");
  } else {
    for (int i = 0; i < 127; i++) {
      oled.drawLine(i, graphBuffer[(bufferIdx + i) % 128], i + 1, graphBuffer[(bufferIdx + i + 1) % 128], WHITE);
    }
    oled.drawFastHLine(0, 48, 128, WHITE);
    oled.setCursor(0, 52); oled.print((int)simulatedGlucose); oled.print(" mg/dL");
    oled.setCursor(70, 52); oled.print("D-COMP:"); oled.print(completedDoses);
  }
  oled.display();
}
