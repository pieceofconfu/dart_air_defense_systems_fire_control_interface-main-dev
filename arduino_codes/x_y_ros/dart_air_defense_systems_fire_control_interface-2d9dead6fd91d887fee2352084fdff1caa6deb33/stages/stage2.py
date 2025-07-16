from stages.base_stage import BaseStage

class Stage2(BaseStage):

    def update_ui(self, ui_class):
        print("base stage 2 running..")

        ui_class.define_the_boundaries_group_box.hide()
        ui_class.sought_group_box.hide()
        ui_class.find_target_group_box.hide()

    def target_detection(self):
        pass

# ui
# kilit (system classı)
# atış
# kalman
