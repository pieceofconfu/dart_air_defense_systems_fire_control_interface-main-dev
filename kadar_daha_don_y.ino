#include <Wire.h>
#include <SPI.h>
#include <mcp2515.h>

#define AS5600_I2C_ADDR 0x36  // AS5600 I2C adresi
#define RAW_ANGLE_MSB 0x0C    // Açının üst 8 biti
#define RAW_ANGLE_LSB 0x0D    // Açının alt 4 biti

float k = 0.225;  // Adım başına açı çevirme katsayısı
int dirPin = 8;
int stepPin = 9;

float homee;
float targeted_angle;
int current_angle = 0;

struct can_frame canMsg;
MCP2515 mcp2515(10);

void setup() {
  Serial.begin(115200);
  Serial.println("Arduino Uno hazır");

  pinMode(dirPin, OUTPUT);
  pinMode(stepPin, OUTPUT);

  mcp2515.reset();
  mcp2515.setBitrate(CAN_125KBPS);
  mcp2515.setNormalMode();

  Serial.println("------- CAN Read ----------");
  Serial.println("ID  DLC   DATA");

  Wire.begin();

  // Başlangıç açısı
  homee = readAS5600Angle();
  Serial.print("Başlangıç Açısı: ");
  Serial.println(homee);

  float hedef_aci = 60.0;
  float fark = hedef_aci - homee;

  if (fark > 180) fark -= 360;
  else if (fark < -180) fark += 360;

  targeted_angle = homee + fark;
  if (targeted_angle >= 360) targeted_angle -= 360;
  else if (targeted_angle < 0) targeted_angle += 360;

  Serial.print("Hedef açıya ulaşmak için gereken fark: ");
  Serial.println(fark);
  Serial.print("Gerçek hedef açı: ");
  Serial.println(targeted_angle);
}

void loop() {
  // CAN mesajı geldiğinde
  if (mcp2515.readMessage(&canMsg) == MCP2515::ERROR_OK) {
    if (canMsg.can_id == 0x122) {
      int16_t gelen_aci_int = ((uint16_t)canMsg.data[0] << 8) | canMsg.data[1];
      float gelen_aci = (gelen_aci_int / 1000.0);
      if (gelen_aci_int == 720) {
        float current_angle = readAS5600Angle();
        float hedef_aci = 60.0;
        float fark = hedef_aci - current_angle;

        if (fark > 180) fark -= 360;
        else if (fark < -180) fark += 360;

        targeted_angle = current_angle + fark;

        if (targeted_angle >= 360) targeted_angle -= 360;
        else if (targeted_angle < 0) targeted_angle += 360;

        Serial.println("CAN'den 0 geldi -> 187 dereceye yönleniliyor.");
        Serial.print("Mevcut açı: ");
        Serial.println(current_angle);
        Serial.print("Hedef açı: ");
        Serial.println(targeted_angle);
      }
      else if (gelen_aci >= -360 && gelen_aci <= 360) {
        targeted_angle += gelen_aci;
        if (targeted_angle >= 360) targeted_angle -= 360;
        else if (targeted_angle < 0) targeted_angle += 360;

        Serial.print("Yeni hedef açı (toplam): ");
        Serial.println(targeted_angle);
      } else {
        Serial.println("Geçersiz açı verisi!");
      }
    }
  }

  // Seri porttan manuel açı ayarlama
  if (Serial.available() > 0) {
    int input = Serial.parseInt();
    if (input >= 0 && input <= 360) {
      targeted_angle = input;
      Serial.print("Yeni hedef açı (manuel): ");
      Serial.println(targeted_angle);
    } else {
      Serial.println("Geçersiz giriş!");
    }
  }

  // Hedefe hareket
  moveToTargetAngle();
}

void moveToTargetAngle() {
  float converted_angle = readAS5600Angle();
  float angle_diff = targeted_angle - converted_angle;

  // Açı farkını -180..180 aralığına getir
  if (angle_diff > 180) angle_diff -= 360;
  else if (angle_diff < -180) angle_diff += 360;

  // Ölü bölge: 1 dereceden küçük farkta hareket etme
  if (fabs(angle_diff) <= 1.0) {
    return;
  }

  int steps = ceil(fabs(angle_diff) / k);
  if (steps < 3) steps = 3; // Minimum adım sayısı

  bool direction = (angle_diff > 0) ? HIGH : LOW; // Bu yönü test et, ters ise değiştir
  digitalWrite(dirPin, direction);

  int minDelay = 1500;
  int maxDelay = 2200;
  int dynamicDelay = map(steps, 0, 100, maxDelay, minDelay);
  dynamicDelay = constrain(dynamicDelay, minDelay, maxDelay);

  for (int i = 0; i < steps; i++) {
    digitalWrite(stepPin, HIGH);
    delayMicroseconds(dynamicDelay);
    digitalWrite(stepPin, LOW);
    delayMicroseconds(dynamicDelay);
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
