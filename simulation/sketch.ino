/*
 * Ялинка — світлодіодна ялинка на ESP32-C3
 * Проєктна робота, СКБ «СКАЙ»
 *
 * 6 ШІМ-каналів світлодіодів плавно засвічуються і згасають.
 * Датчик освітленості (фоторезистор) змінює яскравість і швидкість:
 *   світло в кімнаті -> яскравіше і швидше, темно -> м'якше і повільніше.
 * Кнопка BOOT (GPIO9) перемикає режими: «дихання», «хвиля», «мерехтіння».
 * Контроль акумулятора: при низькій напрузі яскравість обмежується.
 *
 * Плата: ESP32C3 Dev Module (Arduino-ESP32 2.x або 3.x).
 * Для виводу в Serial через USB-C увімкніть «USB CDC On Boot: Enabled».
 */
#include <Arduino.h>
#include <math.h>

// ---- Піни (відповідають схемі) ----
const uint8_t LED_PINS[] = {3, 4, 5, 6, 7, 10};   // LED1..LED6 (через ключі AO3400)
const uint8_t NUM_CH = sizeof(LED_PINS) / sizeof(LED_PINS[0]);
const uint8_t PIN_LDR  = 0;   // LDR_ADC: більше значення = темніше
const uint8_t PIN_VBAT = 1;   // VBAT_ADC = VBAT / 2
const uint8_t PIN_BTN  = 9;   // кнопка BOOT, активний рівень LOW

// ---- ШІМ ----
const uint32_t PWM_FREQ = 5000;
const uint8_t  PWM_BITS = 10;
const uint16_t PWM_MAX  = (1 << PWM_BITS) - 1;

// ---- Налаштування ----
const float VBAT_LOW   = 3.40f;  // В, нижче — економний режим
const float GAMMA      = 2.2f;   // гамма-корекція для рівномірного «на око» згасання

enum Mode { MODE_BREATHE, MODE_WAVE, MODE_TWINKLE, MODE_COUNT };
const char *MODE_NAMES[] = {"Дихання", "Хвиля", "Мерехтіння"};

Mode  mode = MODE_BREATHE;
float phase = 0.0f;                 // загальна фаза анімації, рад
float lightLevel = 0.5f;            // 0 = темно, 1 = яскраве світло (згладжене)
float vbat = 4.0f;                  // напруга акумулятора, В
float twCur[6], twTarget[6];        // стани для режиму «мерехтіння»

// ---------- ШІМ, сумісно з ядром 2.x та 3.x ----------
void pwmInit(uint8_t ch, uint8_t pin) {
#if defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 3
  (void)ch;
  ledcAttach(pin, PWM_FREQ, PWM_BITS);
#else
  ledcSetup(ch, PWM_FREQ, PWM_BITS);
  ledcAttachPin(pin, ch);
#endif
}

void pwmWrite(uint8_t ch, float value01) {
  value01 = constrain(value01, 0.0f, 1.0f);
  uint32_t duty = (uint32_t)(powf(value01, GAMMA) * PWM_MAX + 0.5f);
#if defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcWrite(LED_PINS[ch], duty);
#else
  ledcWrite(ch, duty);
#endif
}

// ---------- Датчики ----------
void readSensors() {
  // Освітленість: АЦП 12 біт; високе значення = темно (LDR на GND, 10k на 3V3)
  int raw = analogRead(PIN_LDR);
  float light = 1.0f - raw / 4095.0f;
  lightLevel += (light - lightLevel) * 0.05f;   // експоненційне згладжування

  // Акумулятор: дільник 100k/100k
  float v = analogReadMilliVolts(PIN_VBAT) * 2.0f / 1000.0f;
  vbat += (v - vbat) * 0.05f;
}

// ---------- Кнопка ----------
void handleButton() {
  static bool lastState = HIGH;
  static uint32_t lastChange = 0;
  bool s = digitalRead(PIN_BTN);
  if (s != lastState && millis() - lastChange > 30) {
    lastChange = millis();
    lastState = s;
    if (s == LOW) {
      mode = (Mode)((mode + 1) % MODE_COUNT);
      Serial.printf("Режим: %s\n", MODE_NAMES[mode]);
    }
  }
}

// ---------- Анімації ----------
float breathe(uint8_t ch) {
  // Усі канали «дихають» зі зсувом фази 60°
  float p = phase + ch * (2.0f * PI / NUM_CH);
  return 0.5f - 0.5f * cosf(p);
}

float wave(uint8_t ch) {
  // Хвиля знизу вгору: вузький гладкий імпульс біжить по каналах
  float pos = fmodf(phase / (2.0f * PI) * NUM_CH, NUM_CH);
  float d = fabsf(pos - ch);
  d = fminf(d, NUM_CH - d);
  return expf(-d * d * 1.2f);
}

float twinkle(uint8_t ch, float dt) {
  if (fabsf(twCur[ch] - twTarget[ch]) < 0.02f) twTarget[ch] = random(5, 101) / 100.0f;
  twCur[ch] += (twTarget[ch] - twCur[ch]) * fminf(1.0f, dt * 3.0f);
  return twCur[ch];
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_BTN, INPUT_PULLUP);
  analogReadResolution(12);
  analogSetAttenuation(ADC_11db);   // діапазон до ~3.1 В
  for (uint8_t i = 0; i < NUM_CH; i++) {
    pwmInit(i, LED_PINS[i]);
    twCur[i] = 0; twTarget[i] = 0.5f;
  }
  randomSeed(analogRead(PIN_LDR) ^ micros());
  Serial.println("Ялинка запущена. Кнопка BOOT — зміна режиму.");
}

void loop() {
  static uint32_t lastUs = micros();
  static uint32_t lastPrint = 0;
  uint32_t nowUs = micros();
  float dt = (nowUs - lastUs) / 1e6f;
  lastUs = nowUs;

  readSensors();
  handleButton();

  // Реакція на освітленість
  float maxBright = 0.20f + 0.80f * lightLevel;   // 20..100 %
  float speed     = 0.35f + 0.65f * lightLevel;   // період ~ 3..9 с
  if (vbat > 1.0f && vbat < VBAT_LOW) maxBright = fminf(maxBright, 0.15f);  // економія

  phase += dt * speed * 2.0f;
  if (phase > 2000.0f * PI) phase -= 2000.0f * PI;

  for (uint8_t ch = 0; ch < NUM_CH; ch++) {
    float v;
    switch (mode) {
      case MODE_WAVE:    v = wave(ch); break;
      case MODE_TWINKLE: v = twinkle(ch, dt); break;
      default:           v = breathe(ch); break;
    }
    pwmWrite(ch, v * maxBright);
  }

  if (millis() - lastPrint > 1000) {
    lastPrint = millis();
    Serial.printf("Режим: %-10s Світло: %3d%%  Яскравість max: %3d%%  VBAT: %.2f В%s\n",
                  MODE_NAMES[mode], (int)(lightLevel * 100), (int)(maxBright * 100), vbat,
                  (vbat > 1.0f && vbat < VBAT_LOW) ? "  [НИЗЬКИЙ ЗАРЯД]" : "");
  }
  delay(10);
}
