from .ui_updater import IUiUpdater
from PyQt5.QtGui import QImage, QPixmap

class Stage3UiUpdater(IUiUpdater):

    def __init__(self):
        super().__init__()
        self.ui_class = None

    def update_ui(self, ui_class):
        self.ui_class = ui_class

        ui_class.define_the_boundaries_group_box.hide()
        ui_class.fire_button.setText("İmha et")
        ui_class.fire_button.hide()
        ui_class.sought_group_box.show()
        ui_class.find_target_group_box.show()
        ui_class.reset_engagement_group_box.show()
        #ui_class.reset_engagement_button.clicked.connect(ui_class.reset_engagement_clicked) 

    def update_target_sought_image(self, str: str):
        self.ui_class.target_sought_image.setPixmap(QPixmap("media/" + str + ".png"))