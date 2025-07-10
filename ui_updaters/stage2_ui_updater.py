from .ui_updater import IUiUpdater

class Stage2UiUpdater(IUiUpdater):

    def __init__(self):
        super().__init__()
        self.ui_class = None

    def update_ui(self, ui_class):
        self.ui_class = ui_class
        ui_class.define_the_boundaries_group_box.hide()
        ui_class.sought_group_box.hide()
        ui_class.find_target_group_box.hide()
        ui_class.fire_button.setText("Otonom imhayı Başlat")
        ui_class.fire_button.show()
        ui_class.reset_engagement_group_box.hide() 

    def fire_button_setText(self, str: str):
        if(self.ui_class is not None):
            self.ui_class.fire_button.setText(str)