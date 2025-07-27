# managers/publisher_manager.py
import rospy
from std_msgs.msg import Int32
from std_msgs.msg import Float32
from services.publisher_service import IPublisherService
from services.publisher_service import IPublisherService

class PublisherManager(IPublisherService):
    def __init__(self):
        self.pub_x1 = rospy.Publisher('x_pos_topic', Int32, queue_size=10)
        self.pub_y1 = rospy.Publisher('y_pos_topic', Int32, queue_size=10)
        self.pub_shot = rospy.Publisher('shot_topic', Int32, queue_size=10)
        self.sub_emergency = rospy.Subscriber('button_data', Int32, self.get_emergency_button_data, queue_size=10)
        self.sub_button1 = rospy.Subscriber('button1_data', Int32, self.get_button1_data, queue_size=10)
        self.sub_button2 = rospy.Subscriber('button2_data', Int32, self.get_button2_data, queue_size=10)
        self.sub_button3 = rospy.Subscriber('button3_data', Int32, self.get_button3_data, queue_size=10)
        self.sub_button4 = rospy.Subscriber('button3_data', Int32, self.get_button4_data, queue_size=10)

        rospy.init_node('sender_node_pos', anonymous=True)

    def send_data_poss(self, x, y):
        msg_x1 = Int32()
        msg_y1 = Int32()
        msg_x1.data = x
        msg_y1.data = y

        self.pub_x1.publish(msg_x1)
        self.pub_y1.publish(msg_y1)

        rospy.loginfo(f"X1 gönderildi: {msg_x1.data}")
        rospy.loginfo(f"Y1 gönderildi: {msg_y1.data}")

    def send_data_pos(self, baloon):
        msg_x1 = Int32()
        msg_y1 = Int32()
        msg_x1.data = baloon.get_degree_x()
        msg_y1.data = baloon.get_degree_y()
        # msg_x1.data = round((baloon.get_degree_x())*1000)
        # msg_y1.data = round((baloon.get_degree_y())*1000)

        self.pub_x1.publish(msg_x1)
        self.pub_y1.publish(msg_y1)

        rospy.loginfo(f"X1 gönderildi: {msg_x1.data}")
        rospy.loginfo(f"Y1 gönderildi: {msg_y1.data}")

    def send_data_shot(self, shot):
        msg_shot = Int32()
        msg_shot.data = int(shot)
        self.pub_shot.publish(msg_shot)
        rospy.loginfo(f"Atış Bilgisi: {msg_shot.data}")

    def send_engagement_direction(self, mod_rotation):
        direction_val = 90 if mod_rotation == "A" else 270
        msg_direction = Int32()
        msg_direction.data = direction_val
        self.pub_x1.publish(msg_direction)
        rospy.loginfo(f"Atış yönü: {msg_direction.data}")

    def get_emergency_button_data(self, button_data):
        if button_data.data == 3:
            #acil durum
            rospy.loginfo(f"Acil DURDURMA butonuna basıldı: {button_data.data}")
            rospy.signal_shutdown("Acil durum nedeniyle sistem kapatıldı.")
            
    def get_button1_data(self, button_data):
        if button_data.data == 10:
            #buton 1
            rospy.loginfo(f"Acil DURDURMA butonuna basıldı: {button_data.data}")
            rospy.signal_shutdown("Acil durum nedeniyle sistem kapatıldı.")
        
    def get_button2_data(self, button_data):
        if button_data.data == 20:
            #buton 2
            rospy.loginfo(f"Acil DURDURMA butonuna basıldı: {button_data.data}")
            rospy.signal_shutdown("Acil durum nedeniyle sistem kapatıldı.")

    def get_button3_data(self, button_data):
        if button_data.data == 30:
            #button 3
            rospy.loginfo(f"Acil DURDURMA butonuna basıldı: {button_data.data}")
            rospy.signal_shutdown("Acil durum nedeniyle sistem kapatıldı.")
            
    def get_button4_data(self, button_data):
        if button_data.data == 40:
            #anahtar açık
            rospy.loginfo(f"Acil DURDURMA butonuna basıldı: {button_data.data}")
            rospy.signal_shutdown("Acil durum nedeniyle sistem kapatıldı.")
            
    def get_button4_data(self, button_data):
        if button_data.data == 50:
            #anahtar kapalı
            rospy.loginfo(f"Acil DURDURMA butonuna basıldı: {button_data.data}")
            rospy.signal_shutdown("Acil durum nedeniyle sistem kapatıldı.")

