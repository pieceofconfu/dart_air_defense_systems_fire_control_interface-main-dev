# managers/publisher_manager.py
import rospy
from std_msgs.msg import Int32
from services.publisher_service import IPublisherService

class PublisherManager(IPublisherService):
    def __init__(self):
        self.pub_x1 = rospy.Publisher('x_pos_topic', Int32, queue_size=10)
        self.pub_y1 = rospy.Publisher('y_pos_topic', Int32, queue_size=10)
        self.pub_shot = rospy.Publisher('shot_topic', Int32, queue_size=10)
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
