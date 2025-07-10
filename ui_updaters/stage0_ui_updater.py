from .ui_updater import IUiUpdater

class Stage0UiUpdater(IUiUpdater):
    def update_ui(self, ui_class):
        # Stage0'a özel UI güncellemeleri
        ui_class.sought_group_box.hide()
        ui_class.find_target_group_box.hide()
        ui_class.fire_button.setText("İmha Et")
        ui_class.define_the_boundaries_group_box.show()
        ui_class.fire_button.show()
        ui_class.reset_engagement_group_box.hide() 