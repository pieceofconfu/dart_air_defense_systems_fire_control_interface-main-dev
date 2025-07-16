#include <Wire.h>
#include <SPI.h>
#include <mcp2515.h>

#define AS5600_I2C_ADDR 0x36  // AS5600 I2C adresi
#define RAW_ANGLE_MSB 0x0C    // Açının üst 8 biti
#define RAW_ANGLE_LSB 0x0D    // Açının alt 4 biti

float k = 0.225;  // Adım başına açı çevirme katsayısı
int dirPin = 4;   // Dijital pin 3
int stepPin = 3;  // Dijital pin 4

float homee;
float targeted_angle;
bool auto_mode = false;
bool direction_up = true;
int current_angle = 0;

int min_degree = 0;
int max_degree = 360;

struct can_frame canMsg;
MCP2515 mcp2515(10);  //canbus alıcı kodu entegresi = CBS


void setup() {
  Serial.begin(115200);
  Serial.println("Arduino Uno hazır");

  pinMode(dirPin, OUTPUT);
  pinMode(stepPin, OUTPUT);

  mcp2515.reset();  //CBS
  mcp2515.setBitrate(CAN_125KBPS);
  mcp2515.setNormalMode();

  Serial.println("------- CAN Read ----------");
  Serial.println("ID  DLC   DATA");  // CBS

  Wire.begin();

  homee = readAS5600Angle();
  targeted_angle = homee;
  Serial.print("Başlangıç Açısı: ");
  Serial.println(homee);
}

void loop() {

  if (mcp2515.readMessage(&canMsg) == MCP2515::ERROR_OK) {
    if (canMsg.can_id == 0x123) {  // Bu cihaz için atanmış CAN ID kontrolü
      uint8_t ust = canMsg.data[0];
      uint8_t alt = canMsg.data[1];
      uint16_t gelen_aci = ((uint16_t)ust << 8) | alt;

      if (gelen_aci >= min_degree && gelen_aci <= max_degree) {
        targeted_angle = gelen_aci;
        Serial.print("Bu cihaza ait hedef açı: ");
        Serial.println(targeted_angle);
      } else {
        Serial.println("Geçersiz açı verisi!");
      }
    }
  }

  if (Serial.available() > 0) {
    int input = Serial.parseInt();
    if (input == 999) {
      auto_mode = true;
      Serial.println("Otomatik moda geçildi.");
      current_angle = min_degree;
      direction_up = true;
    } else if (input == 998) {
      auto_mode = false;
      Serial.println("Manuel moda geçildi.");
    } else if (!auto_mode && input >= min_degree && input <= max_degree) {
      targeted_angle = input;
      Serial.print("Yeni hedef açı: ");
      Serial.println(targeted_angle);
    } else {
      Serial.println("Geçersiz giriş!");
    }
  }

  if (auto_mode) {
    moveToAngle(current_angle);
    delay(500);

    if (direction_up) {
      if (current_angle < max_degree) {
        current_angle++;
      } else {
        direction_up = false;
        current_angle--;
      }
    } else {
      if (current_angle > min_degree) {
        current_angle--;
      } else {
        direction_up = true;
        current_angle++;
      }
    }
  } else {
    moveToTargetAngle();
  }
}

void moveToAngle(int angle) {
  targeted_angle = angle;
  moveToTargetAngle();
}

void moveToTargetAngle() {
  float converted_angle = readAS5600Angle();
  float angle_diff = targeted_angle - converted_angle;

  if (angle_diff > 180) {
    angle_diff -= 360;
  } else if (angle_diff < -180) {
    angle_diff += 360;
  }

  if (fabs(angle_diff) > 1) {
    int steps = ceil(fabs(angle_diff) * k);
    bool direction = (angle_diff > 0) ? LOW : HIGH;
    digitalWrite(dirPin, direction);

    for (int i = 0; i < steps; i++) {
      digitalWrite(stepPin, HIGH);
      delayMicroseconds(300);
      digitalWrite(stepPin, LOW);
      delayMicroseconds(300);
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
