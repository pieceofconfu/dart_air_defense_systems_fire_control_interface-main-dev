from .ui_updater import IUiUpdater

class Stage1UiUpdater(IUiUpdater):
    def update_ui(self, ui_class):
        # Stage1'e özel UI güncellemeleri
        ui_class.define_the_boundaries_group_box.hide()
        ui_class.sought_group_box.hide()
        ui_class.find_target_group_box.show()
        ui_class.fire_button.setText("İmha Et")
        ui_class.fire_button.hide()
        ui_class.reset_engagement_group_box.hide() 
        ui_class.engagement_label.hide()
        
        ui_class.horizantal_fire_zone_plain_edit_text.setPlainText("")
        ui_class.vertical_fire_zone_plain_edit_text.setPlainText("")
        ui_class.horizantal_turn_zone_plain_edit_text.setPlainText("")
        ui_class.vertical_turn_zone_plain_edit_text.setPlainText("")