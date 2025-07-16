#include <ros.h>
#include <std_msgs/Int32.h>
#include <SPI.h>
#include <mcp2515.h>

// ROS NodeHandle ve mesajlar
ros::NodeHandle nh;
std_msgs::Int32 x_msg;
std_msgs::Int32 y_msg;
std_msgs::Int32 shot_msg;

// x, y ve shot değerlerini tutacak değişkenler
int received_x = 0;
int received_y = 0;
int received_shot = 0;

// Callback fonksiyonları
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
  Serial.print("Alınan SHOT: ");
  Serial.println(received_shot);

  // LED kontrolü
  if (received_shot == 1) {
    digitalWrite(8, HIGH);
    //delay(300);
  } else {
    digitalWrite(8, LOW);
  }
}

// Publisher ve Subscriber tanımlamaları
ros::Publisher pub_x("new_x_pos_topic", &x_msg);
ros::Publisher pub_y("new_y_pos_topic", &y_msg);
ros::Publisher pub_shot("new_shot_topic", &shot_msg);
ros::Subscriber<std_msgs::Int32> sub_x("x_pos_topic", &xCallback);
ros::Subscriber<std_msgs::Int32> sub_y("y_pos_topic", &yCallback);
ros::Subscriber<std_msgs::Int32> sub_shot("shot_topic", &shotCallback);

// CAN bus setup
struct can_frame canMsg1;
struct can_frame canMsg2;
MCP2515 mcp2515(10);

void sendCanMessages(int x, int y) {
  canMsg1.can_id  = 0x123;
  canMsg1.can_dlc = 2;
  canMsg1.data[0] = (x >> 8) & 0xFF;
  canMsg1.data[1] = x & 0xFF;

  canMsg2.can_id  = 0x122;
  canMsg2.can_dlc = 2;
  canMsg2.data[0] = (y >> 8) & 0xFF;
  canMsg2.data[1] = y & 0xFF;

  if (mcp2515.sendMessage(&canMsg1) == MCP2515::ERROR_OK) {
    Serial.print("1. Mesaj Gönderildi (ID: 0x123): ");
    Serial.println(x);
  } else {
    Serial.println("1. Mesaj Gönderilemedi!");
  }

  delay(10);

  if (mcp2515.sendMessage(&canMsg2) == MCP2515::ERROR_OK) {
    Serial.print("2. Mesaj Gönderildi (ID: 0x122): ");
    Serial.println(y);
  } else {
    Serial.println("2. Mesaj Gönderilemedi!");
  }
}

void setup() {
  Serial.begin(115200);
  while (!Serial);

  mcp2515.reset();
  mcp2515.setBitrate(CAN_125KBPS);
  mcp2515.setNormalMode();

  nh.initNode();
  nh.subscribe(sub_x);
  nh.subscribe(sub_y);
  nh.subscribe(sub_shot);
  nh.advertise(pub_x);
  nh.advertise(pub_y);
  nh.advertise(pub_shot);

  pinMode(8, OUTPUT); // LED pini

  Serial.println("CAN ve ROS haberleşmesi hazır.");
}

void loop() {
  nh.spinOnce();

  x_msg.data = received_x;
  y_msg.data = received_y;
  shot_msg.data = received_shot;

  sendCanMessages(received_x, received_y);

  pub_x.publish(&x_msg);
  pub_y.publish(&y_msg);
  pub_shot.publish(&shot_msg);

  delay(100);
}
