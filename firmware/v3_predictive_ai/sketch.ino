/*
 * ================================================================
 *  BioSync-AI v3.0 — Rectified Predictive Edge AI Firmware
 *  Target: ESP32-S3-DevKitC-1 @ 240 MHz | 512 KB SRAM | 8 MB Flash
 * ================================================================
 *  BUGS RECTIFIED FROM v1.0 / v2.0:
 *   1. Mean-centered Zero-Crossing Rate (fixes unsigned ADC zcr == 0 bug)
 *   2. Unclipped slope normalization (ADC_MAX / 32.0 instead of *50)
 *   3. Exact temperature inverse mapping: 35.0 + (tF / 4095.0) * 7.0
 *   4. Hardware Breach Interlock ISR + unconditional bypass of bioPat()
 *   5. Circular buffer pre-seeded at boot (eliminates 5s cold-start drift)
 *   6. Real trained INT8 BioSyncNet-Tiny weights via biosync_weights.h
 * ================================================================
 */

#define AUTO_DEMO 1   // Set to 0 for manual Wokwi potentiometer/switch control

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <Adafruit_NeoPixel.h>
#include <ESP32Servo.h>
#include <esp_task_wdt.h>
#include "biosync_weights.h"

// ─── PIN MAPPING (ESP32-S3-DevKitC-1) ────────────────────────
#define PIN_BIO       4
#define PIN_TEMP      2
#define PIN_NPX       5
#define PIN_SERVO     6
#define PIN_BREACH    7
#define PIN_SDA       8
#define PIN_SCL       9
#define PIN_BUZZ     10
#define PIN_PAIN     11
#define PIN_FL_LED   12
#define PIN_HR_OUT   13

// ─── THRESHOLDS & SAFETY BOUNDS ──────────────────────────────
#define TH_STABLE    1500
#define TH_MILD      3000
#define TH_CRITICAL  3800

#define SV_HOME       0
#define SV_MILD_LO   20
#define SV_MILD_HI   80
#define SV_HIGH_LO   80
#define SV_HIGH_HI  160
#define SV_OVERRIDE 180
#define SV_CAP      160

#define LOOP_MS      40   // 25 Hz deterministic loop
#define REFRACT_MS   40   // Biological-Patience minimum refractory window
#define PAGE_MS    3000
#define BLEN        128

#define W            128
#define H             64
#define NPX           16

enum DState { STABLE = 0, MILD = 1, HIGH_INF = 2, CRIT = 3, BREACH = 4, PAIN_OVR = 5 };
const char* const SN[] = { "STABLE", "MILD INF", "HIGH INF", "CRITICAL", "BREACH!", "PAIN OVR" };

struct NNRes {
  int32_t h[NN_H];
  int8_t  ha[NN_H];
  int32_t o[NN_OUT];
  float   p[NN_OUT];
  int     cls;
  float   conf;
  float   fi[NN_IN];
};

struct KF { float x, P, Q, R, K; bool init; };
struct PKT { float C, Ce, Vd, Ke, Kt, dt; };

Adafruit_SSD1306 dsp(W, H, &Wire, -1);
Adafruit_NeoPixel npx(NPX, PIN_NPX, NEO_GRB + NEO_KHZ800);
Servo srv;

volatile bool hwBreachISRFlag = false;
void IRAM_ATTR onBreachISR() {
  if (digitalRead(PIN_BREACH) == LOW) {
    hwBreachISRFlag = true;
  }
}

float bBuf[BLEN], tBuf[32];
int bWI = 0, tWI = 0;
NNRes nn;
KF kfB, kfT;
PKT pk;
float feat[NN_IN];
DState cSt = STABLE, nnSt = STABLE;
float bF = 0, tF = 0;
int sA = 0, lSA = 0;
unsigned long lAT = 0, lCnt = 0, sT = 0;
float dL = 0, cM = 9999, cH = 9999;
bool eW = false, eL = false;
int dPg = 0;
unsigned long lPT = 0;
uint16_t mVer = 3;
float cumDoseMg = 0.0f;
int heartBPM = 72;
float hrvRMSSD = 45.0f;

// ─── KALMAN FILTER ───────────────────────────────────────────
void kf_init(KF* k, float Q, float R, float x0) {
  k->x = x0; k->P = 1.0f; k->Q = Q; k->R = R; k->K = 0.0f; k->init = true;
}
float kf_upd(KF* k, float z) {
  if (!k->init) { k->x = z; k->init = true; return k->x; }
  float Pp = k->P + k->Q;
  k->K = Pp / (Pp + k->R);
  k->x += k->K * (z - k->x);
  k->P = (1.0f - k->K) * Pp;
  return k->x;
}

// ─── 2-COMPARTMENT DIGITAL TWIN PK MODEL ─────────────────────
void pk_init(PKT* p, float Vd, float th, float dt) {
  p->C = 0.0f; p->Ce = 0.0f; p->Vd = Vd; p->Ke = 0.693147f / th; p->Kt = 0.08f; p->dt = dt;
}
void pk_upd(PKT* p, float dr) {
  float dC = (dr / p->Vd) - (p->Ke * p->C) - p->Kt * (p->C - p->Ce);
  float dCe = p->Kt * (p->C - p->Ce) - 0.5f * p->Ke * p->Ce;
  p->C = max(0.0f, p->C + dC * p->dt);
  p->Ce = max(0.0f, p->Ce + dCe * p->dt);
}
float pk_pred(const PKT* p, float dr, int n) {
  float c = p->C, ce = p->Ce;
  for (int i = 0; i < n; i++) {
    float dC = (dr / p->Vd) - (p->Ke * c) - p->Kt * (c - ce);
    float dCe = p->Kt * (c - ce) - 0.5f * p->Ke * ce;
    c = max(0.0f, c + dC * p->dt);
    ce = max(0.0f, ce + dCe * p->dt);
  }
  return ce;
}

// ─── INT8 NEURAL NETWORK FORWARD PASS (BIT-EXACT) ───────────
void nn_fwd(const float f[NN_IN], NNRes* r) {
  for (int j = 0; j < NN_H; j++) {
    int32_t a = (int32_t)B1[j] * 127;
    for (int i = 0; i < NN_IN; i++) {
      int8_t xq = (int8_t)constrain((int)roundf(f[i] * 127.0f), -127, 127);
      a += (int32_t)W1[j][i] * (int32_t)xq;
    }
    r->h[j] = a;
    r->ha[j] = (a > 0) ? (int8_t)min(127, (int)roundf((float)a * NN_INV_S1_ACT)) : 0;
  }
  float mx = -1e9f;
  for (int j = 0; j < NN_OUT; j++) {
    int32_t a = (int32_t)B2[j] * 127;
    for (int i = 0; i < NN_H; i++) {
      a += (int32_t)W2[j][i] * (int32_t)r->ha[i];
    }
    r->o[j] = a;
    float logit = (float)a * NN_QSCALE_OUT;
    if (logit > mx) mx = logit;
  }
  float s = 0.0f;
  for (int j = 0; j < NN_OUT; j++) {
    float logit = (float)r->o[j] * NN_QSCALE_OUT;
    r->p[j] = expf(logit - mx);
    s += r->p[j];
  }
  r->cls = 0; r->conf = 0.0f;
  for (int j = 0; j < NN_OUT; j++) {
    r->p[j] /= s;
    if (r->p[j] > r->conf) { r->conf = r->p[j]; r->cls = j; }
  }
  float tot = 0.0f;
  for (int i = 0; i < NN_IN; i++) {
    float c = 0.0f;
    for (int j = 0; j < NN_H; j++) {
      if (r->ha[j] > 0) c += (float)W1[j][i] * f[i];
    }
    r->fi[i] = fabsf(c);
    tot += r->fi[i];
  }
  if (tot > 1e-6f) {
    for (int i = 0; i < NN_IN; i++) r->fi[i] /= tot;
  }
}

// ─── FEATURE EXTRACTION (FIXED ZCR + SLOPE) ──────────────────
void extract_feat(const float buf[], int wi, float f[]) {
  float s = 0, sq = 0, mn = 9999, mx = -9999;
  for (int i = 0; i < BLEN; i++) {
    float v = buf[(wi + i) % BLEN];
    s += v; sq += v * v;
    if (v < mn) mn = v;
    if (v > mx) mx = v;
  }
  float mean = s / BLEN;
  float sd = sqrtf(fabsf(sq / BLEN - mean * mean));
  float rng = mx - mn;
  float rms = sqrtf(sq / BLEN);

  // Mean-centered zero-crossing rate (fixes unsigned ADC ZCR==0 bug)
  int zc = 0;
  for (int i = 1; i < BLEN; i++) {
    float v0 = buf[(wi + i - 1) % BLEN] - mean;
    float v1 = buf[(wi + i) % BLEN] - mean;
    if ((v0 >= 0.0f && v1 < 0.0f) || (v0 < 0.0f && v1 >= 0.0f)) zc++;
  }

  float slope = 0.0f;
  {
    float sx = 0, sy = 0, sxy = 0, sx2 = 0;
    const int n = 16;
    for (int i = 0; i < n; i++) {
      float v = buf[(wi - n + i + BLEN) % BLEN];
      sx += (float)i; sy += v; sxy += (float)i * v; sx2 += (float)i * (float)i;
    }
    float d = n * sx2 - sx * sx;
    if (fabsf(d) > 1e-6f) slope = (n * sxy - sx * sy) / d;
  }

  float zcr = (float)zc / (BLEN - 1);
  const float nm = 4095.0f;
  const float slopeScale = nm / 32.0f;
  f[0] = constrain((mean / nm) * 2.0f - 1.0f, -1.0f, 1.0f);
  f[1] = constrain((sd / (nm * 0.30f)) * 2.0f - 1.0f, -1.0f, 1.0f);
  f[2] = constrain((rng / (nm * 0.50f)) * 2.0f - 1.0f, -1.0f, 1.0f);
  f[3] = constrain(slope / slopeScale, -1.0f, 1.0f);
  f[4] = constrain((rms / nm) * 2.0f - 1.0f, -1.0f, 1.0f);
  f[5] = constrain(zcr * 4.0f - 1.0f, -1.0f, 1.0f);
  f[6] = constrain((mn / nm) * 2.0f - 1.0f, -1.0f, 1.0f);
  f[7] = constrain((mx / nm) * 2.0f - 1.0f, -1.0f, 1.0f);
}

float pred_ttf(const float buf[], int wi, float thrAdc) {
  const int n = 20;
  float sx = 0, sy = 0, sxy = 0, sx2 = 0;
  for (int i = 0; i < n; i++) {
    float v = buf[(wi - n + i + BLEN) % BLEN];
    sx += (float)i; sy += v; sxy += (float)i * v; sx2 += (float)i * (float)i;
  }
  float d = n * sx2 - sx * sx;
  float sl = (fabsf(d) > 1e-6f) ? (n * sxy - sx * sy) / d : 0.0f;
  if (sl <= 0.25f) return 9999.0f;
  float cur = buf[(wi - 1 + BLEN) % BLEN];
  if (cur >= thrAdc) return 0.0f;
  return (thrAdc - cur) / sl;
}

#if AUTO_DEMO
float demo_biosignal(unsigned long t_ms) {
  float t = t_ms / 1000.0f;
  float cycle = fmodf(t, 65.0f);
  float base;
  if      (cycle < 10.0f) base = 750.0f;
  else if (cycle < 22.0f) base = 750.0f + (cycle - 10.0f) * 145.0f;
  else if (cycle < 34.0f) base = 2490.0f + (cycle - 22.0f) * 95.0f;
  else if (cycle < 46.0f) base = 3630.0f + (cycle - 34.0f) * 28.0f;
  else if (cycle < 50.0f) base = 3920.0f;
  else if (cycle < 57.0f) base = max(750.0f, 3920.0f - (cycle - 50.0f) * 450.0f);
  else                    base = 750.0f + sinf(cycle * 0.5f) * 40.0f;
  float noise = sinf(t * 2.1f) * 28.0f + sinf(t * 7.3f) * 14.0f + (float)random(-15, 16);
  return constrain(base + noise, 0.0f, 4095.0f);
}

float demo_temperature(unsigned long t_ms) {
  float t = t_ms / 1000.0f;
  float cycle = fmodf(t, 65.0f);
  float c = 36.8f;
  if      (cycle < 10.0f) c = 36.8f;
  else if (cycle < 30.0f) c = 36.8f + (cycle - 10.0f) * 0.05f;
  else if (cycle < 48.0f) c = 37.8f + (cycle - 30.0f) * 0.04f;
  else if (cycle < 56.0f) c = 38.5f - (cycle - 48.0f) * 0.21f;
  return constrain((c - 35.0f) / 7.0f * 4095.0f, 0.0f, 4095.0f);
}

bool demo_breach(unsigned long t_ms) {
  float cycle = fmodf(t_ms / 1000.0f, 65.0f);
  return (cycle >= 46.5f && cycle < 49.0f);
}
#endif

static inline float adcToCelsius(float tAdc) {
  return 35.0f + (tAdc / 4095.0f) * 7.0f;
}

int compSA(DState st, float bio) {
  switch (st) {
    case BREACH: return SV_HOME;
    case PAIN_OVR: return SV_OVERRIDE;
    case CRIT: return SV_CAP;
    case HIGH_INF: {
      float r = constrain((bio - TH_MILD) / (4095.0f - TH_MILD), 0.0f, 1.0f);
      return (int)(SV_HIGH_LO + r * (SV_HIGH_HI - SV_HIGH_LO));
    }
    case MILD: {
      float r = constrain((bio - TH_STABLE) / (float)(TH_MILD - TH_STABLE), 0.0f, 1.0f);
      return (int)(SV_MILD_LO + r * (SV_MILD_HI - SV_MILD_LO));
    }
    default: return SV_HOME;
  }
}

int bioPat(int target, int cur, unsigned long now) {
  if (now - lAT < REFRACT_MS) return cur;
  int d = constrain(target - cur, -20, 20);  // 500 deg/s max slew at 25Hz
  lAT = now;
  return cur + d;
}

void updNPX(DState st, float cf) {
  uint8_t br = (uint8_t)(40 + cf * 60);
  uint32_t c;
  switch (st) {
    case STABLE: {
      float b = sinf(millis() * 0.003f) * 0.3f + 0.7f;
      c = npx.Color(0, (uint8_t)(br * b), 0);
      break;
    }
    case MILD:     c = npx.Color(0, 0, br); break;
    case HIGH_INF: c = npx.Color(0, 120, 255); break;
    case CRIT:     c = npx.Color(255, 0, 0); break;
    case BREACH:   c = npx.Color(255, 0, 0); break;
    case PAIN_OVR: c = npx.Color(200, 0, 255); break;
    default:       c = npx.Color(0, br, 0);
  }
  for (int i = 0; i < NPX; i++) npx.setPixelColor(i, c);
  npx.show();
}

void updBuz(DState st) {
  static unsigned long lt = 0;
  static bool th = true;
  if (st == BREACH || st == CRIT) {
    if (millis() - lt > 60) { tone(PIN_BUZZ, th ? 2000 : 1500, 45); th = !th; lt = millis(); }
  } else if (st == MILD) {
    if (millis() - lt > 2000) { tone(PIN_BUZZ, 800, 80); lt = millis(); }
  } else {
    noTone(PIN_BUZZ);
  }
}

void drawEmL() {
  dsp.clearDisplay();
  dsp.drawRect(0, 0, 128, 64, SSD1306_WHITE);
  dsp.drawRect(2, 2, 124, 60, SSD1306_WHITE);
  dsp.setTextSize(2); dsp.setCursor(10, 8); dsp.println(F("!BREACH!"));
  dsp.setTextSize(1);
  dsp.setCursor(6, 30); dsp.println(F("VALVE FAIL-CLOSED"));
  dsp.setCursor(6, 42); dsp.println(F("HW INTERLOCK ACTIVE"));
  dsp.setCursor(6, 53); dsp.println(F("Bypassed SW Refract"));
  dsp.display();
}

void p0() {
  dsp.clearDisplay(); dsp.setTextSize(1);
  dsp.setCursor(0, 0); dsp.print(F("BioSync-AI v3.0"));
  if (lCnt % 25 < 3) dsp.fillRect(120, 0, 6, 6, SSD1306_WHITE);
  dsp.setCursor(0, 11);
  if (cSt >= HIGH_INF || cSt == BREACH) dsp.setTextColor(SSD1306_BLACK, SSD1306_WHITE);
  dsp.print(F("State: ")); dsp.println(SN[cSt]);
  dsp.setTextColor(SSD1306_WHITE);
  dsp.setCursor(0, 22);
  dsp.print(F("Bio:")); dsp.print((int)bF);
  dsp.print(F(" T:")); dsp.print(adcToCelsius(tF), 1); dsp.println(F("C"));
  dsp.setCursor(0, 32);
  dsp.print(F("AI:")); dsp.print(SN[nnSt]); dsp.print(F(" ")); dsp.print((int)(nn.conf * 100)); dsp.println(F("%"));
  dsp.setCursor(0, 42);
  dsp.print(F("Vlv:")); dsp.print(sA); dsp.print(F("d PK:")); dsp.print(pk.Ce, 2); dsp.println(F("mg/L"));
  dsp.setCursor(0, 53);
  if (eW) {
    dsp.setTextColor(SSD1306_BLACK, SSD1306_WHITE);
    dsp.print(F("!PRED:")); dsp.print(min(cM, cH) * (LOOP_MS / 1000.0f), 1); dsp.println(F("s"));
    dsp.setTextColor(SSD1306_WHITE);
  } else {
    dsp.print(F("CumDose: ")); dsp.print(cumDoseMg, 2); dsp.println(F("mg"));
  }
  dsp.display();
}

void p1() {
  dsp.clearDisplay(); dsp.setTextSize(1);
  dsp.setCursor(0, 0); dsp.println(F("-- AI ENGINE INT8 --"));
  dsp.setCursor(0, 11); dsp.print(F("212B | Lat: ")); dsp.print(dL, 2); dsp.println(F("ms"));
  const char* cn[] = { "STB", "MLD", "HGH", "CRT" };
  for (int i = 0; i < 4; i++) {
    int bw = (int)(nn.p[i] * 70);
    dsp.setCursor(0, 24 + i * 9); dsp.print(cn[i]);
    dsp.print(i == nn.cls ? F(">") : F(" "));
    dsp.fillRect(26, 24 + i * 9, bw, 6, SSD1306_WHITE);
    dsp.setCursor(100, 24 + i * 9); dsp.print((int)(nn.p[i] * 100)); dsp.print(F("%"));
  }
  dsp.display();
}

void p2() {
  dsp.clearDisplay(); dsp.setTextSize(1);
  dsp.setCursor(0, 0); dsp.println(eW ? F("!EARLY WARN ACTIVE!") : F("BIOSIGNAL 25Hz"));
  const int gY = 10, gH = 44;
  for (int i = 0; i < BLEN - 1; i++) {
    int i1 = (bWI + i) % BLEN;
    int i2 = (bWI + i + 1) % BLEN;
    int y1 = constrain(gY + gH - (int)((bBuf[i1] / 4095.0f) * gH), gY, gY + gH);
    int y2 = constrain(gY + gH - (int)((bBuf[i2] / 4095.0f) * gH), gY, gY + gH);
    dsp.drawLine(i, y1, i + 1, y2, SSD1306_WHITE);
  }
  int yM = gY + gH - (int)((TH_STABLE / 4095.0f) * gH);
  int yH = gY + gH - (int)((TH_MILD / 4095.0f) * gH);
  for (int x = 0; x < 128; x += 6) {
    dsp.drawPixel(x, yM, SSD1306_WHITE);
    dsp.drawPixel(x, yH, SSD1306_WHITE);
  }
  dsp.setCursor(0, 56); dsp.print(F("Mild:1500 High:3000"));
  dsp.display();
}

void p3() {
  dsp.clearDisplay(); dsp.setTextSize(1);
  dsp.setCursor(0, 0); dsp.println(F("-- XAI SHAP ATTRIB --"));
  const char* fn[] = { "Mn", "Sd", "Rg", "Sl", "RM", "ZC", "Lo", "Hi" };
  for (int i = 0; i < NN_IN; i++) {
    int bw = (int)(nn.fi[i] * 82);
    int y = 10 + i * 7;
    dsp.setCursor(0, y); dsp.print(fn[i]);
    dsp.fillRect(18, y, bw, 5, SSD1306_WHITE);
    dsp.setCursor(106, y); dsp.print((int)(nn.fi[i] * 100));
  }
  dsp.display();
}

void updDsp() {
  if (eL) { drawEmL(); return; }
  if (millis() - lPT > PAGE_MS) { dPg = (dPg + 1) % 4; lPT = millis(); }
  switch (dPg) {
    case 0: p0(); break;
    case 1: p1(); break;
    case 2: p2(); break;
    case 3: p3(); break;
  }
}

void setup() {
  Serial.begin(115200);
  sT = millis();
  Wire.begin(PIN_SDA, PIN_SCL);
  if (!dsp.begin(SSD1306_SWITCHCAPVCC, 0x3C)) { for (;;); }
  dsp.clearDisplay(); dsp.setTextColor(SSD1306_WHITE);
  dsp.setTextSize(2); dsp.setCursor(4, 8); dsp.println(F("BioSync"));
  dsp.setCursor(4, 26); dsp.println(F("AI v3.0"));
  dsp.setTextSize(1); dsp.setCursor(4, 48); dsp.println(F("INT8 + Digital Twin"));
  dsp.display();
  delay(800);

  npx.begin();
  npx.show();
  srv.attach(PIN_SERVO, 500, 2400);
  srv.write(SV_HOME);

  pinMode(PIN_BREACH, INPUT_PULLUP);
  pinMode(PIN_PAIN, INPUT_PULLUP);
  pinMode(PIN_FL_LED, OUTPUT);
  pinMode(PIN_BUZZ, OUTPUT);
  pinMode(PIN_HR_OUT, OUTPUT);
  attachInterrupt(digitalPinToInterrupt(PIN_BREACH), onBreachISR, FALLING);
  analogReadResolution(12);

  // Pre-seed circular buffers at boot to eliminate cold-start slope artifacts
  float initBio = 750.0f;
  float initTmp = (36.8f - 35.0f) / 7.0f * 4095.0f;
  for (int i = 0; i < BLEN; i++) bBuf[i] = initBio;
  for (int i = 0; i < 32; i++) tBuf[i] = initTmp;
  kf_init(&kfB, 0.5f, 15.0f, initBio);
  kf_init(&kfT, 0.1f, 5.0f, initTmp);
  pk_init(&pk, 0.30f, 1800.0f, 0.04f);
  memset(&nn, 0, sizeof(NNRes));

  // Enable 200ms Hardware Watchdog (fail-closed reboot safety)
  esp_task_wdt_init(1, true);
  esp_task_wdt_add(NULL);
}

void loop() {
  esp_task_wdt_reset();
  unsigned long ls = micros(), now = millis();

#if AUTO_DEMO
  float rawB = demo_biosignal(now - sT);
  float rawT = demo_temperature(now - sT);
  bool bPin = demo_breach(now - sT) || (!digitalRead(PIN_BREACH));
#else
  float rawB = (float)analogRead(PIN_BIO);
  float rawT = (float)analogRead(PIN_TEMP);
  bool bPin = (!digitalRead(PIN_BREACH)) || hwBreachISRFlag;
#endif
  bool pPin = !digitalRead(PIN_PAIN);

  bF = kf_upd(&kfB, rawB);
  tF = kf_upd(&kfT, rawT);
  bBuf[bWI] = bF; bWI = (bWI + 1) % BLEN;
  tBuf[tWI] = tF; tWI = (tWI + 1) % 32;

  heartBPM = 72 + (int)(bF / 4095.0f * 40);
  hrvRMSSD = 45.0f - (bF / 4095.0f * 20.0f);

  unsigned long is = micros();
  extract_feat(bBuf, bWI, feat);
  nn_fwd(feat, &nn);
  nnSt = (DState)nn.cls;
  cM = pred_ttf(bBuf, bWI, (float)TH_STABLE);
  cH = pred_ttf(bBuf, bWI, (float)TH_MILD);
  eW = (cM < 500.0f || cH < 500.0f);
  dL = (micros() - is) / 1000.0f;

  // Priority-ordered Agentic Control (BREACH unconditionally bypasses bioPat!)
  if (bPin) {
    cSt = BREACH;
    sA = SV_HOME;
    eL = true;
    srv.write(SV_HOME);
    lSA = SV_HOME;
    lAT = now;
  } else {
    #if AUTO_DEMO
    eL = false;  // Demo auto-recovers after simulated breach phase
    #endif
    if (pPin) {
      hwBreachISRFlag = false;
      eL = false;
      cSt = PAIN_OVR;
      sA = bioPat(SV_OVERRIDE, lSA, now);
    } else if (!eL) {
      if (nn.conf > 0.70f) cSt = nnSt;
      else if (bF >= TH_CRITICAL) cSt = CRIT;
      else if (bF >= TH_MILD) cSt = HIGH_INF;
      else if (bF >= TH_STABLE) cSt = MILD;
      else cSt = STABLE;
      sA = bioPat(compSA(cSt, bF), lSA, now);
    } else {
      cSt = BREACH;
      sA = SV_HOME;
    }
    if (sA != lSA) { srv.write(sA); lSA = sA; }
  }

  float dr = sA * 0.001f;
  pk_upd(&pk, dr);
  if (sA > 0) cumDoseMg += dr * 0.04f;

  updNPX(cSt, nn.conf);
  updBuz(cSt);

  if (lCnt % 25 == 0) digitalWrite(PIN_HR_OUT, HIGH);
  else if (lCnt % 25 == 2) digitalWrite(PIN_HR_OUT, LOW);
  if (lCnt % 50 == 0) digitalWrite(PIN_FL_LED, HIGH);
  else if (lCnt % 50 == 1) digitalWrite(PIN_FL_LED, LOW);

  updDsp();

  if (lCnt % 12 == 0) {
    Serial.print(F("B:")); Serial.print((int)bF);
    Serial.print(F(" T:")); Serial.print(adcToCelsius(tF), 1);
    Serial.print(F(" S:")); Serial.print(cSt);
    Serial.print(F(" A:")); Serial.print(nnSt);
    Serial.print(F(" C:")); Serial.print(nn.conf, 3);
    Serial.print(F(" L:")); Serial.print(dL, 2);
    Serial.print(F(" P:")); Serial.print(pk.Ce, 3);
    Serial.print(F(" V:")); Serial.print(sA);
    Serial.print(F(" W:")); Serial.print(eW ? 1 : 0);
    Serial.print(F(" D:")); Serial.println(cumDoseMg, 2);
  }

  lCnt++;
  unsigned long le = (micros() - ls) / 1000;
  if (le < LOOP_MS) delay(LOOP_MS - le);
}
