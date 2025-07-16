from PyQt5 import QtCore, QtGui, QtWidgets, uic
from util.camera import Camera
from util.system import System
from util.find_target import FindTarget
from mod_system.mode import Mode
from mod_system.mode_types import ModeTypes
from stages.stage_factory import StageFactory

class FireControl(QtWidgets.QMainWindow):
    def __init__(self, stage_name = None):
        super(FireControl, self).__init__()
        uic.loadUi('ui/fire_control.ui', self)
        self.setWindowFlags(QtCore.Qt.WindowMinimizeButtonHint | QtCore.Qt.WindowCloseButtonHint)
        self.showMaximized()

        # image view
        self.target_sought_image = self.findChild(QtWidgets.QLabel, 'target_sought_image')
        
        
        # buttons
        self.find_target_on_off_button = self.findChild(QtWidgets.QCheckBox, 'find_target_on_off_button')
        self.fire_button = self.findChild(QtWidgets.QPushButton, 'fire_button')
        self.log_box = self.findChild(QtWidgets.QTextEdit, 'log_box')
        self.system_off_button = self.findChild(QtWidgets.QPushButton, 'system_off_button')
        self.system_on_button = self.findChild(QtWidgets.QPushButton, 'system_on_button')

        # group boxes
        self.system_control_group_box = self.findChild(QtWidgets.QGroupBox, 'system_control_group_box')
        self.find_target_group_box = self.findChild(QtWidgets.QGroupBox, 'find_target_group_box')
        self.define_the_boundaries_group_box = self.findChild(QtWidgets.QGroupBox, 'define_the_boundaries_group_box')
        self.sought_group_box = self.findChild(QtWidgets.QGroupBox, 'sought_group_box')

#        self.find_target_on_off_button.stateChanged.connect(self.camera_on_off_button_clicked)
        self.fire_button.clicked.connect(self.fire_button_clicked)
        self.system_off_button.clicked.connect(self.system_off_button_clicked)
        self.system_on_button.clicked.connect(self.system_on_button_clicked)

        # operations
        self.system_on_button.setVisible(False)
        self.camera = Camera()
        self.system = System()
        self.mode = Mode()
        self.find_target = FindTarget()

        # create stage object
        self.stage_name = stage_name
        print("stage" + self.stage_name)

        self.stage = StageFactory.create_stage(self.stage_name)
        self.stage.update_ui(self)

        self.log_box.append(self.stage_name + " için sistem hazırlanıyor..")
        

    def add_log(self, text):
        self.log_box.append(text)

    def camera_on_off_button_clicked(self):
        if(self.camera.get_status() == "off"):
            self.camera.turn_on()
        else:
            self.camera.turn_off()

        self.add_log("Kamera " + self.camera.get_status() + " olarak ayarlandı")

    def autonomous_button_clicked(self):
        self.mode.set_mode(ModeTypes.AUTONOMOUS)
        if(self.mode.get_mode_status() == ModeTypes.AUTONOMOUS):
            self.add_log("Mod: " + self.mode.get_mode_status() + " olarak ayarlandı.")
            self.autonomous_button.setEnabled(False)
            self.manuel_button.setEnabled(True)

    def find_target_button_clicked(self):
        if(self.find_target.get_status() == False):
            self.add_log("Hedef bulunuyor")
            
        else:
            self.add_log("Hedef bulunma iptal")

    def fire_button_clicked(self):
        pass

    def manuel_button_clicked(self):
        self.mode.set_mode(ModeTypes.MANUAL)
        if(self.mode.get_mode_status() == ModeTypes.MANUAL):
            self.add_log("Mod: " + self.mode.get_mode_status() + " olarak ayarlandı.")
            self.manuel_button.setEnabled(False)
            self.autonomous_button.setEnabled(True)

    def system_off_button_clicked(self):
        self.system.turn_on()
        self.system_off_button.setVisible(False)
        self.system_on_button.setVisible(True)
        self.add_log("Sistem " + self.system.get_status() + " olarak ayarlandı")

    def system_on_button_clicked(self):
        self.system.turn_off()
        self.system_off_button.setVisible(True)
        self.system_on_button.setVisible(False)
        self.add_log("Sistem " + self.system.get_status() + " olarak ayarlandı")

    def closeEvent(self, event):
        from select_stage import SelectStage
        self.close()
        self.window = SelectStage()
        self.window.show()
        event.accept()
