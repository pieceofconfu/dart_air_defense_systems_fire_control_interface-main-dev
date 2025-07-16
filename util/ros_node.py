from sensor_msgs.msg import Range
import rospy
import threading

class ROSNode:
    def __init__(self):
        self.distance = 0.0

    def callback(self, msg):
        self.distance = msg.range
        rospy.loginfo(f"Distance: {self.distance}")

    def start(self):
        rospy.Subscriber('/tfmini_ros_node/TFmini', Range, self.callback)
        thread = threading.Thread(target=rospy.spin)
        thread.daemon = True
        thread.start()