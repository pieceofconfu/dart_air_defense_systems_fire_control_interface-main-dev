from PyQt5 import QtCore, QtGui, QtWidgets, uic
from mod_system.mode_types import ModeTypes
from PyQt5.QtGui import QImage, QPixmap
import threading
from view.select_stage import SelectStage
from PyQt5.QtCore import QTimer
import cv2
from di.di_container import (
    ICameraService, ISystemService, IFindTargetService, 
    IModeService, ILoggerService, IStageFactory
)
from injector import inject
import rospy
from sensor_msgs.msg import Range
from services.movement_service import IMovementService
from services.fire_service import IFireService
from services.publisher_service import IPublisherService

class FireControl(QtWidgets.QMainWindow):
    @inject
    def __init__(
        self,
        camera_service: ICameraService,
        system_service: ISystemService,
        find_target_service: IFindTargetService,
        mode_service: IModeService,
        logger_service: ILoggerService,
        stage_factory: IStageFactory,
        movement_service: IMovementService,
        fire_service: IFireService,
        publisher_service: IPublisherService
    ):
        super(FireControl, self).__init__()
        uic.loadUi('ui/fire_control.ui', self)
        self.setWindowFlags(QtCore.Qt.WindowMinimizeButtonHint | QtCore.Qt.WindowCloseButtonHint)
        self.showMaximized()

        self.log_box = None

        # Injected dependencies
        self.camera_service = camera_service
        self.system_service = system_service
        self.find_target_service = find_target_service
        self.mode_service = mode_service
        self.logger_service = logger_service
        self.stage_factory = stage_factory
        self.movement_service = movement_service
        self.fire_service = fire_service
        self.publisher_service = publisher_service
        
        self.init_view()

        self.stage_name = "stage0"
        self.create_stage_object("stage0")

        if not rospy.core.is_initialized():
            rospy.init_node('fire_control_node', anonymous=True)

    def get_selected_device(self):
        label = self.select_camera_combo_box.currentText()
        device_path = self.camera_device_map.get(label)
        self.camera_service.set_device(device_path)

    def create_stage_object(self, stage_name):
        # create stage object
        self.stage_name = stage_name
        self.stage = self.stage_factory.create_stage(stage_name)
        print(str(self.stage) + " seçildi..")
        self.stage.ui_updater.update_ui(self)

    def show_popup(self):
        dialog = SelectStage()
        dialog.stringSent.connect(self.get_string_from_select_stage_view)
        self.window = dialog
        dialog.show()

    def change_color_the_button(self, button, status):
        if(status == False):
            button.setStyleSheet("background-color: gray;")
        else:
            button.setStyleSheet("background-color: #ff5733;")

    def get_string_from_select_stage_view(self, text):
        self.window = self
        print(f"selected stage: {text}")
        self.mode_service.set_mode(ModeTypes.AUTONOMOUS)
        
        if(self.mode_service.get_mode_status() == ModeTypes.AUTONOMOUS):
            self.create_stage_object(text)
            self.logger_service.add_log("Mod: " + self.mode_service.get_mode_status() + " (" + text + ") olarak ayarlandı.")

    def autonomous_button_clicked(self):
        self.show_popup()
    
    def manuel_button_clicked(self):
        self.mode_service.set_mode(ModeTypes.MANUAL)
        if(self.mode_service.get_mode_status() == ModeTypes.MANUAL):
            self.logger_service.add_log("Mod: " + self.mode_service.get_mode_status() + " olarak ayarlandı.")
            self.create_stage_object("stage0")

    def find_target_button_clicked(self):
        if(self.find_target_service.get_status() == False):
            self.find_target_service.turn_on()
            
        else:
            self.find_target_service.turn_off()
        
    def fire_button_clicked(self):
        if(self.system_service.get_status() == False):
            self.logger_service.add_log("Öncelikle sistemi başlatmalısınız.")
        else:
            self.stage.control_button_clicked()

    # sistem açma işlevi
    def system_off_button_clicked(self):
        self.get_selected_device()
        self.system_service.turn_on()
        
        # if self.camera is None:
        #     self.camera = Camera()
        self.set_enable_status_zone_plain_texts(False)
        self.camera_timer.start(10)
        
    # sistem kapama işlevi
    def system_on_button_clicked(self):
        self.camera_timer.stop()
        self.system_service.turn_off()
        self.set_enable_status_zone_plain_texts(True)
        
        pixmap = QPixmap('media/dart_logo.png')
        self.video_frame_label.setPixmap(pixmap)
            
    def closeEvent(self, event):
        #from select_stage import SelectStage
        self.system_service.turn_off()
        self.close()
        #self.window = SelectStage()
        #self.window.show()
        event.accept()

    def set_enable_status_zone_plain_texts(self, bool: str):
        self.horizantal_fire_zone_plain_edit_text.setEnabled(bool)
        self.vertical_fire_zone_plain_edit_text.setEnabled(bool)
        self.horizantal_turn_zone_plain_edit_text.setEnabled(bool)
        self.vertical_turn_zone_plain_edit_text.setEnabled(bool)

    def update_ui_parameters(self):
            if not self.fire_service.is_in_restricted_area():
                self.warning_fire_label.hide()
            else:
                self.warning_fire_label.show()

            self.system_x_label.setText("X: " + str(self.movement_service.current_x) + "°")
            self.system_y_label.setText("Y: " + str(self.movement_service.current_y) + "°")

            self.get_zones()
            distance = self.get_distance()

            self.distance_label.setText("Metre: " + str(round(distance, 2)) + " m")

    def update_frame(self):
        try:
            self.update_ui_parameters()

            if self.system_service.get_status() == True:
                frame = self.camera_service.get_frame()
                if frame is None:
                    return

                label_width = self.video_frame_label.width()
                label_height = self.video_frame_label.height()

                self.camera_service.set_width_and_height(label_width, label_height)

                frame = cv2.flip(frame, 1)
                frame_resized = cv2.resize(frame, (label_width, label_height))
                self.draw_crosshair(frame_resized)

                # algoritmanın çağırılması gereken yer bu satır
                self.stage.stage_algorithm(frame_resized)

                frame_resized = cv2.cvtColor(frame_resized, cv2.COLOR_BGR2RGB)
                h, w, ch = frame_resized.shape
                # print("h: " + str(h))
                # print("w: " + str(w))
                bytes_per_line = ch * w
                q_img = QImage(frame_resized.data, w, h, bytes_per_line, QImage.Format_RGB888)

                # Pixmap'ı güncelle
                self.video_frame_label.setPixmap(QPixmap.fromImage(q_img))                

        except Exception as e:
            print(e)
            self.system_service.turn_off()
            pixmap = QPixmap('media/dart_logo.png')
            self.video_frame_label.setPixmap(pixmap)
            self.target_sought_image.setPixmap(pixmap)
            self.find_target_service.turn_off()

            print("\nHATA: \n" + str(e))
            self.logger_service.add_log("Hata: " + str(e))

            self.set_enable_status_zone_plain_texts(True)

    def get_zones(self):
                        
            horizontal_fire_zone = self.horizantal_fire_zone_plain_edit_text.toPlainText()
            vertical_fire_zone = self.vertical_fire_zone_plain_edit_text.toPlainText()
            horizontal_turn_zone = self.horizantal_turn_zone_plain_edit_text.toPlainText()
            vertical_turn_zone = self.vertical_turn_zone_plain_edit_text.toPlainText()

            self.fire_service.set_vertical_zone(vertical_fire_zone)
            self.fire_service.set_horizontal_zone(horizontal_fire_zone)
            self.movement_service.set_vertical_zone(vertical_turn_zone)
            self.movement_service.set_horizontal_zone(horizontal_turn_zone)

    def reset_engagement_button_clicked(self):
        self.stage.reset_engagement_clicked()
        self.engagement_label.setText("ANGAJMAN:   BÖLGE:   ŞEKİL: ")
        self.logger_service.add_log("Angajman sıfırlandı.")

    def draw_crosshair(self, frame, size=20, color=(0, 0, 255), thickness=2):
        frame_height, frame_width = frame.shape[:2]
        center_x = frame_width // 2
        center_y = frame_height // 2

        cv2.line(frame, (center_x - size, center_y), (center_x + size, center_y), color, thickness)

        cv2.line(frame, (center_x, center_y - size), (center_x, center_y + size), color, thickness)

    def init_view(self):

        self.camera_device_map = {
            "Varsayılan": 0,
            #"/dev/video2": "/dev/video2"
            "Logitech": "/dev/video2"
        }

        # image view
        self.target_sought_image = self.findChild(QtWidgets.QLabel, 'target_sought_image')
        self.video_frame_label = self.findChild(QtWidgets.QLabel, 'video_frame_label')

        #labels
        self.distance_label = self.findChild(QtWidgets.QLabel, 'distance_label')
        
        #comboBoxes
        self.select_camera_combo_box = self.findChild(QtWidgets.QComboBox, 'select_camera_comboBox')

        # buttons
        self.find_target_on_off_button = self.findChild(QtWidgets.QCheckBox, 'find_target_on_off_button')
        self.fire_button = self.findChild(QtWidgets.QPushButton, 'fire_button')
        self.log_box = self.findChild(QtWidgets.QTextEdit, 'log_box')
        self.system_off_button = self.findChild(QtWidgets.QPushButton, 'system_off_button')
        self.system_on_button = self.findChild(QtWidgets.QPushButton, 'system_on_button')
        self.manuel_button = self.findChild(QtWidgets.QPushButton, 'manuel_button')
        self.autonomous_button = self.findChild(QtWidgets.QPushButton, 'autonomous_button')
        self.reset_engagement_button = self.findChild(QtWidgets.QPushButton,"reset_engagement_button")

        # group boxes
        self.system_control_group_box = self.findChild(QtWidgets.QGroupBox, 'system_control_group_box')
        self.find_target_group_box = self.findChild(QtWidgets.QGroupBox, 'find_target_group_box')
        self.define_the_boundaries_group_box = self.findChild(QtWidgets.QGroupBox, 'define_the_boundaries_group_box')
        self.sought_group_box = self.findChild(QtWidgets.QGroupBox, 'sought_group_box')
        self.reset_engagement_group_box = self.findChild(QtWidgets.QGroupBox,"reset_engagement_group_box")

        # plain texts
        self.horizantal_turn_zone_plain_edit_text = self.findChild(QtWidgets.QPlainTextEdit, 'horizantal_turn_zone_plain_edit_text')
        self.horizantal_fire_zone_plain_edit_text = self.findChild(QtWidgets.QPlainTextEdit, 'horizantal_fire_zone_plain_edit_text')
        self.vertical_fire_zone_plain_edit_text = self.findChild(QtWidgets.QPlainTextEdit, 'vertical_fire_zone_plain_edit_text')
        self.vertical_turn_zone_plain_edit_text = self.findChild(QtWidgets.QPlainTextEdit, 'vertical_turn_zone_plain_edit_text')

        #labels
        self.system_x_label = self.findChild(QtWidgets.QLabel, 'system_x_label')
        self.system_y_label = self.findChild(QtWidgets.QLabel, 'system_y_label')
        self.engagement_label = self.findChild(QtWidgets.QLabel, 'engagement_label')
        self.warning_fire_label = self.findChild(QtWidgets.QLabel, 'warning_fire_label')

        # listeners
        self.fire_button.clicked.connect(self.fire_button_clicked)
        self.system_off_button.clicked.connect(self.system_off_button_clicked)
        self.system_on_button.clicked.connect(self.system_on_button_clicked)
        self.find_target_on_off_button.stateChanged.connect(self.find_target_button_clicked)
        self.manuel_button.clicked.connect(self.manuel_button_clicked)
        self.autonomous_button.clicked.connect(self.autonomous_button_clicked)
        self.reset_engagement_button.clicked.connect(self.reset_engagement_button_clicked)

        self.logger_service.set_log_box(self.log_box)

        # hide
        self.logger_service.add_log("Manuel mod varsayılan olarak başlatıldı..")
        self.find_target_group_box.hide()
        self.sought_group_box.hide()
        self.define_the_boundaries_group_box.hide()

        pixmap = QPixmap('media/dart_logo.png')
        self.video_frame_label.setPixmap(pixmap)

        self.button_status_timer = QTimer(self)
        self.button_status_timer.timeout.connect(self.update_button_status)
        self.button_status_timer.start(500)

        self.camera_timer = QTimer()
        self.camera_timer.timeout.connect(self.update_frame)

    def update_button_status(self):
        
        self.find_target_on_off_button.blockSignals(True)
        self.find_target_on_off_button.setChecked(self.find_target_service.get_status())
        self.find_target_on_off_button.blockSignals(False)

        if(self.system_service.get_status()):
            self.system_off_button.setVisible(False)
            self.system_on_button.setVisible(True)
            self.autonomous_button.setEnabled(False)
            self.manuel_button.setEnabled(False)
            self.change_color_the_button(self.manuel_button, False)
            self.change_color_the_button(self.autonomous_button, False)
            return
        else:
            self.system_off_button.setVisible(True)
            self.system_on_button.setVisible(False)

        if(self.mode_service.current_mode == ModeTypes.AUTONOMOUS):
            self.manuel_button.setEnabled(True)
            self.autonomous_button.setEnabled(False)
            self.change_color_the_button(self.manuel_button, True)
            self.change_color_the_button(self.autonomous_button, False)
        else:
            self.manuel_button.setEnabled(False)
            self.autonomous_button.setEnabled(True)
            self.change_color_the_button(self.manuel_button, False)
            self.change_color_the_button(self.autonomous_button, True)

    def get_distance(self):
        topics = rospy.get_published_topics()
        topic_names = [topic[0] for topic in topics]

        if '/tfmini_ros_node/TFmini' in topic_names:
            msg = rospy.wait_for_message('/tfmini_ros_node/TFmini', Range)
            return msg.range
        else:
            return 0
