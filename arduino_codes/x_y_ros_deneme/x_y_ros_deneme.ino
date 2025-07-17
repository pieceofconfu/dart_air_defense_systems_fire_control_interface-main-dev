// #define USE_USBCON
#include <ros.h>
#include <std_msgs/Int32.h>
#include <SPI.h>
#include <mcp2515.h>

// === ROS NodeHandle ve mesajlar ===
ros::NodeHandle nh;
std_msgs::Int32 x_msg;
std_msgs::Int32 y_msg;
std_msgs::Int32 shot_msg;
std_msgs::Int32 button_msg;

// === x ve y değerlerini tutacak değişkenler ===
int received_x = 0;
int received_y = 0;
int received_shot = 0;

// === Buton tanımları ===
const int buttonPin = 3;
int buttonState = 1;  // INPUT_PULLUP kullanıyoruz, default HIGH
int lastButtonState = 1;

// === Callback fonksiyonları ===
void xCallback(const std_msgs::Int32& msg) {
  received_x = msg.data;
  Serial.print("Alınan X: ");
  Serial.println(received_x);
}

void yCallback(const std_msgs::Int32& msg) {
  received_y = msg.data;
  Serial.print("Alınan Y: ");
  Serial.println(received_y);
}

void shotCallback(const std_msgs::Int32& msg) {
  received_shot = msg.data;
  Serial.print("Alınan Shot: ");
  Serial.println(received_shot);
}

// === ROS Publisher ve Subscriber tanımlamaları ===
ros::Publisher pub_x("new_x_pos_topic", &x_msg);
ros::Publisher pub_y("new_y_pos_topic", &y_msg);
ros::Publisher pub_button("button_data", &button_msg);

ros::Subscriber<std_msgs::Int32> sub_x("x_pos_topic", &xCallback);
ros::Subscriber<std_msgs::Int32> sub_y("y_pos_topic", &yCallback);
ros::Subscriber<std_msgs::Int32> sub_shot("shot_topic", &shotCallback);

// === CAN bus setup ===
struct can_frame canMsg1;
struct can_frame canMsg2;
MCP2515 mcp2515(10);  // CS pini

void sendCanMessages(int x, int y) {
  // CAN Mesajı 1 (X - ID: 0x123)
  canMsg1.can_id  = 0x123;
  canMsg1.can_dlc = 2;
  canMsg1.data[0] = (x >> 8) & 0xFF;
  canMsg1.data[1] = x & 0xFF;

  // CAN Mesajı 2 (Y - ID: 0x122)
  canMsg2.can_id  = 0x122;
  canMsg2.can_dlc = 2;
  canMsg2.data[0] = (y >> 8) & 0xFF;
  canMsg2.data[1] = y & 0xFF;

  if (mcp2515.sendMessage(&canMsg1) == MCP2515::ERROR_OK) {
    Serial.print("CAN Gönderildi (ID: 0x123): ");
    Serial.println(x);
  } else {
    Serial.println("CAN Gönderilemedi (X)!");
  }

  delay(10);

  if (mcp2515.sendMessage(&canMsg2) == MCP2515::ERROR_OK) {
    Serial.print("CAN Gönderildi (ID: 0x122): ");
    Serial.println(y);
  } else {
    Serial.println("CAN Gönderilemedi (Y)!");
  }
}

void setup() {
  Serial.begin(115200);
  while (!Serial);

  // === CAN Başlat ===
  mcp2515.reset();
  mcp2515.setBitrate(CAN_1000KBPS);
  mcp2515.setNormalMode();

  // === Buton pin ayarı ===
  pinMode(buttonPin, INPUT_PULLUP);

  // === ROS ayarları ===
  nh.initNode();
  nh.subscribe(sub_x);
  nh.subscribe(sub_y);
  nh.subscribe(sub_shot);
  nh.advertise(pub_x);
  nh.advertise(pub_y);
  nh.advertise(pub_button);

  Serial.println("CAN ve ROS haberleşmesi hazır.");
}

void loop() {
  // === Buton kontrolü ===
  buttonState = digitalRead(buttonPin);
  if (buttonState == LOW && lastButtonState == HIGH) {
    button_msg.data = 3;
    pub_button.publish(&button_msg);
    Serial.println("Buton basıldı: 3 yayınlandı.");
  }
  lastButtonState = buttonState;

  // === ROS mesajlarını güncelle ===
  x_msg.data = received_x;
  y_msg.data = received_y;

  // === CAN mesajları gönder ===
  sendCanMessages(received_x, received_y);

  // === ROS mesajlarını yayınla ===
  pub_x.publish(&x_msg);
  pub_y.publish(&y_msg);

  nh.spinOnce();
  delay(100);
}
