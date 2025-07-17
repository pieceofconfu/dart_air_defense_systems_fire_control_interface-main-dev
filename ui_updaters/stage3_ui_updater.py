from .ui_updater import IUiUpdater
from PyQt5.QtGui import QImage, QPixmap
from model.engagement import Engagement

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
        ui_class.engagement_label.show()

        ui_class.horizantal_fire_zone_plain_edit_text.setPlainText("")
        ui_class.vertical_fire_zone_plain_edit_text.setPlainText("")
        ui_class.horizantal_turn_zone_plain_edit_text.setPlainText("")
        ui_class.vertical_turn_zone_plain_edit_text.setPlainText("")

    def update_target_sought_image(self, str: str):
        self.ui_class.target_sought_image.setPixmap(QPixmap("media/" + str + ".png"))

    def update_engagement_label(self, engagement: Engagement):
        self.ui_class.engagement_label.setText("ANGAJMAN:   BÖLGE: " + engagement.region + "   ŞEKİL: " + engagement.shape)