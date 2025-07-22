#include <Wire.h>
#include <SPI.h>
#include <mcp2515.h>

#define AS5600_I2C_ADDR 0x36
#define RAW_ANGLE_MSB 0x0C
#define RAW_ANGLE_LSB 0x0D

float k = 0.225;
int dirPin = 8;
int stepPin = 9;

float targeted_angle = 0.0;
int min_degree = 0;
int max_degree = 360;

struct can_frame canMsg;
MCP2515 mcp2515(10);

// Reset komutu alındığında zamanı tutacak değişken
unsigned long resetCommandTime = 0;
const unsigned long correctionDelay = 3000;  // 3000 ms = 3 saniye

void setup() {
  Serial.begin(115200);
  Serial.println("Arduino hazır");

  pinMode(dirPin, OUTPUT);
  pinMode(stepPin, OUTPUT);

  mcp2515.reset();
  mcp2515.setBitrate(CAN_125KBPS);
  mcp2515.setNormalMode();

  Wire.begin();

  targeted_angle = readAS5600Angle();  // Başlangıç açısını hedef yap
  Serial.print("Başlangıç hedef açı: ");
  Serial.println(targeted_angle);
}

void loop() {
  // CAN mesaj oku
  if (mcp2515.readMessage(&canMsg) == MCP2515::ERROR_OK) {
    if (canMsg.can_id == 0x122) {
      int16_t gelen_aci = ((uint16_t)canMsg.data[0] << 8) | canMsg.data[1];

      if (gelen_aci == 720) {
        resetCommandTime = millis();  // Reset komutu alındı, zamanı kaydet
        Serial.println("Reset komutu alındı, 3 saniye sonra 240 dereceye dönecek.");
      } else if (gelen_aci >= -360 && gelen_aci <= 360) {
        // Eğer reset komutu sonrası 3 saniye geçmemişse, manuel açı komutlarını dikkate alma
        if (millis() - resetCommandTime > correctionDelay) {
          targeted_angle = normalizeAngle(targeted_angle + gelen_aci);
          Serial.print("Yeni hedef açı (toplam): ");
          Serial.println(targeted_angle);
        } else {
          Serial.println("Reset sonrası düzeltme süresi, manuel açı dikkate alınmadı.");
        }
      } else {
        Serial.println("Geçersiz açı verisi!");
      }
    }
  }

  // Reset sonrası bekleme süresi dolduysa, hedef açı 240 dereceye set et
  if (resetCommandTime != 0 && (millis() - resetCommandTime) > correctionDelay) {
    targeted_angle = 240.0;
    resetCommandTime = 0;  // Sıfırla ki sürekli atanmasın
    Serial.println("Otomatik düzeltme: Hedef açı 240 dereceye ayarlandı.");
  }

  // Seri porttan manuel açı ayarı (sadece reset sonrası bekleme süresi dolduysa)
  if (Serial.available() > 0) {
    int input = Serial.parseInt();
    if (input >= min_degree && input <= max_degree) {
      if (resetCommandTime == 0) { // Reset sonrası bekleme sırasında engelle
        targeted_angle = input;
        Serial.print("Yeni hedef açı (manuel): ");
        Serial.println(targeted_angle);
      } else {
        Serial.println("Reset sonrası düzeltme süresi, manuel giriş engellendi.");
      }
    } else {
      Serial.println("Geçersiz giriş!");
    }
  }

  // Hedefe adım adım git
  moveStepToTarget();
  delay(50);
}

void moveStepToTarget() {
  float current_angle = readAS5600Angle();
  float angle_diff = normalizeAngle(targeted_angle - current_angle);

  if (angle_diff > 180) angle_diff -= 360;

  if (fabs(angle_diff) > 4) {  // Ölü bölge 4 derece
    bool direction = (angle_diff > 0) ? LOW : HIGH;
    digitalWrite(dirPin, direction);

    int steps = 1;  // Sadece 1 step at
    int delay_us = 1200;

    for (int i = 0; i < steps; i++) {
      digitalWrite(stepPin, HIGH);
      delayMicroseconds(delay_us);
      digitalWrite(stepPin, LOW);
      delayMicroseconds(delay_us);
    }
  }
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
  return -1;
}

float normalizeAngle(float angle) {
  while (angle >= 360.0) angle -= 360.0;
  while (angle < 0.0) angle += 360.0;
  return angle;
}
