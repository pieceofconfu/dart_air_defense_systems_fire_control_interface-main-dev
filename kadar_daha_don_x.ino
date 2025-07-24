#include <Wire.h>
#include <SPI.h>
#include <mcp2515.h>

#define AS5600_I2C_ADDR 0x36
#define RAW_ANGLE_MSB 0x0C
#define RAW_ANGLE_LSB 0x0D
#define FILTER_SAMPLE_COUNT 3

const int dirPin = 8;
const int stepPin = 9;
float k = 0.225;  // 1 derece için gereken adım sayısı (motor+dişli oranına göre)

bool auto_mode = false;
bool direction_up = true;
int current_angle = 0;

float targeted_angle = 0;

MCP2515 mcp2515(10);
struct can_frame canMsg;

// Çok turlu açı takibi için
float prevAngle = 0;
int turnCount = 0;

// 720 bekleme kontrolü için
unsigned long veriZamani = 0;
bool beklemede = false;

void setup() {
  Serial.begin(115200);
  Serial.println(F("Arduino Uno hazır"));

  pinMode(dirPin, OUTPUT);
  pinMode(stepPin, OUTPUT);

  mcp2515.reset();
  mcp2515.setBitrate(CAN_125KBPS);
  mcp2515.setNormalMode();

  Wire.begin();

  targeted_angle = readAS5600AngleFiltered();
  prevAngle = targeted_angle;

  Serial.print(F("Başlangıç açısı: "));
  Serial.println(targeted_angle);
}

void loop() {
  // CAN verisi geldi mi?
  if (mcp2515.readMessage(&canMsg) == MCP2515::ERROR_OK) {
    if (canMsg.can_id == 0x123) {
      int16_t raw_aci_za = ((uint16_t)canMsg.data[0] << 8) | canMsg.data[1];
      float raw_aci = (raw_aci_za / 1000.0);

      if (raw_aci_za == 720) {
        Serial.println(F("720 geldi, 3 saniye boyunca yeni veri bekleniyor..."));
        veriZamani = millis();
        beklemede = true;
      } else if (raw_aci >= -1080 && raw_aci <= 1080) {
        Serial.print(F("Yeni açı geldi, göreceli hedef güncellendi: "));
        Serial.println(raw_aci);
        targeted_angle += raw_aci;
        beklemede = false;
      } else {
        Serial.println(F("Geçersiz açı verisi!"));
      }
    }
  }

  // 3 saniye geçti ve başka veri gelmediyse 35'e dön
  if (beklemede && millis() - veriZamani >= 3000) {
    Serial.println(F("3 saniye veri gelmedi, 35°'ye dönülüyor."));
    targeted_angle = 35;
    beklemede = false;
  }

  // Seri porttan manuel kontrol
  if (Serial.available() > 0) {
    int input = Serial.parseInt();
    if (input == 999) {
      auto_mode = true;
      Serial.println(F("Otomatik moda geçildi."));
      current_angle = 0;
      direction_up = true;
    } else if (input == 998) {
      auto_mode = false;
      Serial.println(F("Manuel moda geçildi."));
    } else if (!auto_mode && input >= 0 && input <= 1080) {
      Serial.print(F("Manuel açı hedefi: "));
      Serial.println(input);
      targeted_angle = input;
    } else {
      Serial.println(F("Geçersiz giriş!"));
    }
  }

  // Otomatik mod
  if (auto_mode) {
    moveToAngle(current_angle);
    delay(500);
    if (direction_up) {
      current_angle += 10;
      if (current_angle >= 1080) direction_up = false;
    } else {
      current_angle -= 10;
      if (current_angle <= 0) direction_up = true;
    }
  } else {
    moveToTargetAngle();
  }
}

void moveToTargetAngle() {
  float current = readAS5600AngleFiltered();
  float angle_diff = targeted_angle - current;

  Serial.print(F("Mevcut açı: "));
  Serial.println(current);
  Serial.print(F("Hedef açı: "));
  Serial.println(targeted_angle);
  Serial.print(F("Açı farkı: "));
  Serial.println(angle_diff);

  if (fabs(angle_diff) < 1) return;

  int steps = round(fabs(angle_diff) / k);  // k burada derece başına adım sayısı olmalı
  if (steps == 0) return;

  digitalWrite(dirPin, angle_diff > 0 ? HIGH : LOW);

  int minDelay = 1000;
  int maxDelay = 1500;
  int dynamicDelay = map(steps, 0, 100, maxDelay, minDelay);
  dynamicDelay = constrain(dynamicDelay, minDelay, maxDelay);

  for (int i = 0; i < steps; i++) {
    digitalWrite(stepPin, HIGH);
    delayMicroseconds(dynamicDelay);
    digitalWrite(stepPin, LOW);
    delayMicroseconds(dynamicDelay);
  }
}


float readAS5600AngleFiltered() {
  float sum = 0;
  for (int i = 0; i < FILTER_SAMPLE_COUNT; i++) {
    sum += readAS5600Angle();
    delay(1);
  }

  float raw = sum / FILTER_SAMPLE_COUNT;
  float delta = raw - prevAngle;

  if (delta > 180) turnCount--;
  else if (delta < -180) turnCount++;

  prevAngle = raw;
  float fullAngle = turnCount * 360.0 + raw;

  return fullAngle;
}

float readAS5600Angle() {
  Wire.beginTransmission(AS5600_I2C_ADDR);
  Wire.write(RAW_ANGLE_MSB);
  Wire.endTransmission();

  Wire.requestFrom(AS5600_I2C_ADDR, 2);
  if (Wire.available() >= 2) {
    uint8_t msb = Wire.read();
    uint8_t lsb = Wire.read();
    int raw_angle = ((msb << 8) | lsb) & 0x0FFF;
    return (raw_angle / 4095.0) * 360.0;
  }
  return -1.0;
}

void moveToAngle(int angle) {
  targeted_angle = angle;
  moveToTargetAngle();
}
